import time
from backend.contracts.plan import Draft
from backend.api.errors import Missing, Conflict
from backend.identity.sessions import token
from .migrate import connect, migrate, verify_db
from .ledger import Ledger


class Store:
    def __init__(self, root, owner, init=False):
        self.root = root
        self.owner = owner
        self.path = root / "live/plans.sqlite"
        self.copy = root / "recovery/latest.sqlite"
        self.ledger = Ledger(
            root / "control/ledger.sqlite",
            owner,
            init and not self.path.exists() and not self.copy.exists(),
        )
        (migrate if init else verify_db)(self.path)

    def rows(self):
        epoch, _, phase, dead = self.ledger.state()
        if phase:
            raise OSError()
        with connect(self.path) as db:
            for id, v, u, s in db.execute(
                "select id,version,updated,document from plans where owner=? and epoch=? order by updated desc,id",
                (self.owner, epoch),
            ):
                if id not in dead:
                    yield id, v, u, Draft.model_validate_json(s)

    def page(self, cursor=None):
        data = []
        skip = bool(cursor)
        for id, v, u, p in self.rows():
            if skip:
                skip = cursor != id
                continue
            if len(data) == 20:
                return dict(items=data, next=data[-1]["id"])
            data.append(
                dict(
                    id=id,
                    version=v,
                    updated=u,
                    city=p.trip.destination_name or p.trip.city,
                    start=p.trip.start,
                    days=p.trip.days,
                )
            )
        if skip:
            raise Conflict()
        return dict(items=data, next=None)

    def get(self, id):
        for key, v, u, p in self.rows():
            if key == id:
                return dict(id=id, version=v, plan=p)
        raise Missing()

    def pending(self):
        with connect(self.path) as db:
            return bool(
                db.execute(
                    "select 1 from status where owner=? and pending=1", (self.owner,)
                ).fetchone()
            )

    def retry(self, job, payload):
        with connect(self.path) as db:
            r = db.execute(
                "select id,version,payload from receipts where owner=? and job=?", (self.owner, job)
            ).fetchone()
        if r:
            if r[2] != payload or self.get(r[0])["version"] != r[1]:
                raise Conflict()
            return dict(id=r[0], version=r[1], pending=self.pending())

    def put(self, p, job, payload, id=None, expected=0):
        epoch, _, phase, dead = self.ledger.state()
        if phase or id in dead:
            raise Conflict()
        key = id or token()
        v = expected + 1
        now = time.time_ns() // 1000000
        with connect(self.path) as db:
            if id:
                if (
                    db.execute(
                        "update plans set document=?,version=?,updated=? where owner=? and epoch=? and id=? and version=?",
                        (p.model_dump_json(), v, now, self.owner, epoch, key, expected),
                    ).rowcount
                    != 1
                ):
                    raise Conflict()
            else:
                db.execute(
                    "insert into plans values(?,?,?,?,?,?)",
                    (key, self.owner, epoch, v, now, p.model_dump_json()),
                )
            db.execute("insert into receipts values(?,?,?,?,?)", (self.owner, job, payload, key, v))
            db.execute("insert or replace into status values(?,1)", (self.owner,))
        return dict(id=key, version=v)
