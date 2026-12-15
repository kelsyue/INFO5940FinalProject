import secrets


def csrf(p, value):
    if not value or not secrets.compare_digest(p.csrf.encode(), value.encode()):
        raise PermissionError()
