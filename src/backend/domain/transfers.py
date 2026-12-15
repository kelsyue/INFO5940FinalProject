from datetime import timedelta


def select(paths, board, access, margin=15):
    if board is None:
        return None
    if board.utcoffset() is None:
        raise ValueError("Timezone required")
    if access is None or access < 0 or margin < 15:
        return None
    eligible = []
    for p in paths:
        ready = p[-1][3] + timedelta(seconds=access)
        if ready + timedelta(minutes=margin) <= board:
            eligible.append(
                (
                    (ready - p[0][2]).total_seconds(),
                    len(p) - 1,
                    ready,
                    tuple((e[4], e[0], e[1]) for e in p),
                    p,
                )
            )
    if eligible:
        limit = min(r[0] for r in eligible) + 600
        return min((r for r in eligible if r[0] <= limit), key=lambda r: (r[1], r[0], r[2], r[3]))[
            -1
        ]
