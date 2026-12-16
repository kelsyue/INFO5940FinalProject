from backend.domain.schedule import options


def revise(p, r, venues):
    i = r.day - 1
    if i >= len(p.days):
        raise ValueError()
    old = p.days[i]

    def ids(d):
        return {x.venue.id for x in d.visits}

    def tags(d):
        return {tag for x in d.visits for tag in x.venue.tags} & set(p.trip.interests)

    reserved = {x.venue.id for j, day in enumerate(p.days) if j != i for x in day.visits}
    venues = [v for v in venues if v.id not in reserved]
    protect = (set(p.trip.must) & ids(old)) | set(r.protected)
    if not protect <= ids(old):
        raise ValueError()
    if r.order is not None:
        wanted = set(r.order)
        if not wanted <= ids(old) or not protect <= wanted:
            return p, [], "Choose only existing stops and retain all protected stops."
        if wanted != ids(old) and not r.drop:
            return p, [], "Confirm optional removals first."
        if p.trip.fuller_day:
            from backend.domain.full_day import options as full_options
            choices = full_options(p.trip, i, venues, requested_order=r.order)
        else:
            choices = options(p.trip, i, venues)
        best = next((d for d in choices if [v.venue.id for v in d.visits] == r.order), None)
        if best is None:
            return p, [], "The requested order could not be validated within the available hours, window, pace and budget. Choose another order."
        out = p.model_copy(deep=True)
        out.days[i] = best
        return out, changes(p, out), ""
    if r.fill:
        from backend.domain.full_day import options as full_options, day_score
        selected = p.trip.model_copy(update={"fuller_day": True})
        required = ids(old) | protect
        choices = [d for d in full_options(selected, i, venues) if required <= ids(d)]
        if not choices:
            return p, [], "No fuller day could be found without changing your existing visits or constraints."
        best = min(choices, key=lambda d: day_score(selected, d))
        out = p.model_copy(deep=True)
        out.trip = selected
        out.days[i] = best
        return out, changes(p, out), ""
    if r.add:
        venue = next((v for v in venues if v.id == r.add), None)
        if not venue or r.add in p.trip.avoid:
            return p, [], "The requested place is unavailable or excluded. Select another place."
        if r.add in ids(old):
            return p, [], "That place is already scheduled on this day."
        if len(p.trip.must) >= 24 and r.add not in p.trip.must:
            return p, [], "Remove a must-see before adding another place."
        selected = p.trip.model_copy(update={"must": list(dict.fromkeys([*p.trip.must, r.add]))})
        required = ids(old) | protect | {r.add}
        choices = [d for d in options(selected, i, venues) if required <= ids(d)]
        if not choices:
            return p, [], "The requested place cannot fit without changing existing visits, hours, pace or budget. Adjust the constraints and try again."
        best = min(choices, key=lambda d: (len(d.visits), sum(x.travel for x in d.visits), d.known))
        out = p.model_copy(deep=True)
        out.trip = selected
        out.days[i] = best
        return out, changes(p, out), ""
    if r.count is not None:
        if r.count < len(old.visits) and not r.drop:
            return p, [], "Confirm optional removals first."
        choices = [
            d
            for d in options(p.trip, i, venues)
            if len(d.visits) == r.count
            and protect <= ids(d)
            and (not r.cheaper or (old.complete and d.complete and d.known < old.known))
            and (r.target is None or (d.complete and d.known <= r.target))
        ]
        if not choices:
            return (
                p,
                [],
                "Requested visit count cannot fit. Review protected stops, budget and pace.",
            )
        best = min(
            choices,
            key=lambda d: (
                -len(tags(d) & tags(old)),
                -len(ids(d) & ids(old)),
                d.known,
                sum(x.travel for x in d.visits),
            ),
        )
        out = p.model_copy(deep=True)
        out.days[i] = best
        return out, changes(p, out), ""
    if r.target is None and not r.cheaper:
        return p, [], "Choose a daily target or general savings."
    if not old.complete:
        return p, [], "Unknown fees prevent a savings comparison."
    choices = [
        d
        for d in options(p.trip, i, venues)
        if d.complete
        and d.known < old.known
        and protect <= ids(d)
        and tags(old) <= tags(d)
        and 0 < len(d.visits) <= len(old.visits)
        and (r.drop or len(d.visits) == len(old.visits))
    ]
    if not choices:
        return (
            p,
            [],
            "No qualifying swap. Review optional removals or start a separate trip with changed dates.",
        )
    best = min(
        choices,
        key=lambda d: (
            r.target is not None and d.known > r.target,
            -len(d.visits),
            d.known,
            sorted(ids(d)),
        ),
    )
    out = p.model_copy(deep=True)
    out.days[i] = best
    if r.target is not None and best.known > r.target:
        return (
            out,
            changes(p, out),
            f"Over target by ${(best.known - r.target) / 100:.2f}. Change target or allow an optional removal.",
        )
    return out, changes(p, out), ""


def changes(before, after):
    def card(d):
        return (
            ", ".join(
                f"{x.venue.name} {x.start // 60:02}:{x.start % 60:02}–{x.end // 60:02}:{x.end % 60:02} ({x.travel} min travel)"
                for x in d.visits
            )
            + f" · ${d.known / 100:.2f} known"
        )

    old = before.trip.model_dump()
    new = after.trip.model_dump()
    diff = [f"{k} · {v} → {new[k]}" for k, v in old.items() if new[k] != v]
    for a, b in zip(before.days, after.days):
        if a != b:
            diff.append(a.date + " · " + card(a) + " → " + card(b))
    return diff
