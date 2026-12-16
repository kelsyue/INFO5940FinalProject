from fastapi.responses import JSONResponse


def error(status, message):
    return JSONResponse({"code": "HTTP_" + str(status), "detail": message}, status_code=status)


class Conflict(Exception):
    pass


class IncompletePlan(Conflict):
    pass


class Missing(Exception):
    pass


class Busy(Exception):
    pass
