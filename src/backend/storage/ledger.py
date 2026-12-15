from .migrate import connect


class Ledger:
    def __init__(self, path, owner, create=False):
        self.path = path
        self.owner = owner
        if create and not path.exists():
            with connect(path, True) as db:
                db.executescript(
                    "create table state(owner text primary key,epoch integer,serial integer,phase text);create table dead(id text primary key);"
                )
                db.execute('insert into state values(?,0,0,"")', (owner,))
        self.state()

    def state(self):
        with connect(self.path) as db:
            if db.execute("pragma integrity_check").fetchone() != ("ok",):
                raise ValueError()
            row = db.execute(
                "select epoch,serial,phase from state where owner=?", (self.owner,)
            ).fetchone()
            if not row:
                raise PermissionError()
            return (*row, {r[0] for r in db.execute("select id from dead")})

    def fence(self, id=None):
        with connect(self.path) as db:
            if id:
                db.execute("insert or ignore into dead values(?)", (id,))
            db.execute(
                "update state set epoch=epoch+?,serial=serial+1,phase='purge'", (int(id is None),)
            )

    def phase(self, value):
        with connect(self.path) as db:
            db.execute("update state set phase=?", (value,))
