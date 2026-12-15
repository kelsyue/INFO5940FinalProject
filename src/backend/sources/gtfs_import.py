import csv, sqlite3, zipfile, hashlib, os, tempfile, stat
from pathlib import Path
from datetime import datetime
from .service_time import seconds


def read(path):
    if path.stat().st_size > 64 * 1024**2:
        raise ValueError("Archive size")
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        names = {x.filename for x in infos}
        if (
            len(names) != len(infos)
            or len(names) > 64
            or sum(x.file_size for x in infos) > 256 * 1024**2
        ):
            raise ValueError("Archive limits")
        if (
            not {"agency.txt", "routes.txt", "stops.txt", "trips.txt", "stop_times.txt"} <= names
            or not {"calendar_dates.txt", "calendar.txt"} & names
        ):
            raise ValueError("Missing tables")
        total = 0
        rows = 0
        for info in infos:
            name = info.filename
            if (
                not name.endswith(".txt")
                or "/" in name
                or chr(92) in name
                or ".." in name
                or stat.S_ISLNK(info.external_attr >> 16)
            ):
                raise ValueError("Invalid entry")
            with z.open(info) as fp:

                def lines():
                    nonlocal total
                    while line := fp.readline(65537):
                        total += len(line)
                        if len(line) > 65536 or total > 256 * 1024**2:
                            raise ValueError("Row or expansion limit")
                        yield line.decode("utf-8-sig")

                reader = csv.DictReader(lines(), strict=True)
                if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
                    raise ValueError("Header")
                for r in reader:
                    rows += 1
                    if (
                        rows > 2000000
                        or None in r
                        or None in r.values()
                        or sum(len(v.encode()) for v in r.values()) > 65536
                    ):
                        raise ValueError("Invalid row")
                    yield name[:-4], r


def inspect(path):
    counts = {}
    for name, row in read(path):
        counts[name] = counts.get(name, 0) + 1
    return counts


def build(path, root):
    root.mkdir(exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=root)
    os.close(fd)
    db = sqlite3.connect(tmp)
    try:
        db.executescript("""
  create table stops(id text primary key);
  create table routes(id text primary key);
  create table trips(id text primary key,route text,service text);
  create table times(trip text,stop text,seq integer,arr integer,dep integer,pick text,dropoff text,primary key(trip,seq));
  create index departures on times(stop,dep);
  create table calendar(id text primary key,mask text,start text,end text);
  create table exceptions(id text,day text,op text,primary key(day,id));
  create table bounds(start text,end text);
  create table meta(hash text);
  """)
        agency = False
        for name, r in read(path):
            if name == "agency":
                if r["agency_timezone"] != "America/New_York":
                    raise ValueError("Unsupported zone")
                agency = True
            if name == "routes":
                db.execute("insert into routes values(?)", (r["route_id"],))
            if name == "stops":
                db.execute("insert into stops values(?)", (r["stop_id"],))
            if name == "trips":
                db.execute(
                    "insert into trips values(?,?,?)",
                    (r["trip_id"], r["route_id"], r["service_id"]),
                )
            if name == "stop_times":
                if not r["arrival_time"] or not r["departure_time"]:
                    raise ValueError("Untimed stop")
                db.execute(
                    "insert into times values(?,?,?,?,?,?,?)",
                    (
                        r["trip_id"],
                        r["stop_id"],
                        int(r["stop_sequence"]),
                        seconds(r["arrival_time"]),
                        seconds(r["departure_time"]),
                        r.get("pickup_type") or "0",
                        r.get("drop_off_type") or "0",
                    ),
                )
            if name == "calendar":
                mask = "".join(
                    r[x] for x in "monday tuesday wednesday thursday friday saturday sunday".split()
                )
                if len(mask) != 7 or set(mask) - set("01") or r["start_date"] > r["end_date"]:
                    raise ValueError()
                for k in ["start_date", "end_date"]:
                    datetime.strptime(r[k], "%Y%m%d")
                db.execute(
                    "insert into calendar values(?,?,?,?)",
                    (r["service_id"], mask, r["start_date"], r["end_date"]),
                )
            if name == "calendar_dates":
                datetime.strptime(r["date"], "%Y%m%d")
                if r["exception_type"] not in ("1", "2"):
                    raise ValueError()
                db.execute(
                    "insert into exceptions values(?,?,?)",
                    (r["service_id"], r["date"], r["exception_type"]),
                )
            if name == "feed_info" and r.get("feed_start_date") and r.get("feed_end_date"):
                db.execute(
                    "insert into bounds values(?,?)", (r["feed_start_date"], r["feed_end_date"])
                )
        if not agency or not db.execute("select 1 from times").fetchone():
            raise ValueError()
        for sql in [
            "select 1 from times where stop not in (select id from stops) or trip not in (select id from trips) or arr>dep",
            "select 1 from trips where route not in (select id from routes) or service not in (select id from calendar union select id from exceptions)",
            "select 1 from (select arr,lag(dep) over(partition by trip order by seq) prev from times) where prev>arr",
        ]:
            if db.execute(sql).fetchone():
                raise ValueError("Inconsistent feed")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        db.execute("insert into meta values(?)", (digest,))
        db.commit()
        db.close()
        os.replace(tmp, root / "feed.sqlite")
        return digest
    finally:
        db.close()
        Path(tmp).unlink(missing_ok=True)
