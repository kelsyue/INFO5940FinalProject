def totals(t, visits):
    known = t.food + sum(v.venue.fee or 0 for v in visits)
    return known, known * t.adults, all(v.venue.fee is not None for v in visits)
