BEGIN IMMEDIATE;
CREATE TABLE plans(id TEXT PRIMARY KEY,owner TEXT NOT NULL,epoch INTEGER NOT NULL,version INTEGER NOT NULL,updated INTEGER NOT NULL,document TEXT NOT NULL CHECK(json_valid(document)));
CREATE INDEX recent ON plans(owner,epoch,updated DESC,id);
CREATE TABLE receipts(owner TEXT,job TEXT,payload TEXT,id TEXT REFERENCES plans ON DELETE CASCADE,version INTEGER,PRIMARY KEY(owner,job));
CREATE TABLE status(owner TEXT PRIMARY KEY,pending INTEGER NOT NULL);
PRAGMA user_version=1;
COMMIT;
