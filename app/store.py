import sqlite3, json, secrets, os
from pathlib import Path
from contextlib import contextmanager, closing
from argon2 import PasswordHasher

root = Path(os.getenv("LB_DATA", Path.home() / "AppData/Local/LinguaBridgeAI"))
hasher = PasswordHasher()


@contextmanager
def db():
    with closing(sqlite3.connect(root / "local.db", timeout=10)) as c:
        with c:
            yield c


def init():
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    with db() as c:
        c.execute(
            "create table if not exists users(name text primary key,role text,pw text)"
        )
        c.execute(
            "create table if not exists history(id integer primary key autoincrement,owner text,dt text default current_timestamp,payload text)"
        )
        columns = {r[1] for r in c.execute("pragma table_info(users)")}
        for field, default in [("active", 1), ("revision", 0)]:
            if field not in columns:
                c.execute(
                    f"alter table users add column {field} integer not null default {default}"
                )
        c.execute(
            "create table if not exists settings(id integer primary key, retention integer not null, batch_max integer not null)"
        )
        c.execute("insert or ignore into settings values(1,1,50)")
        if not c.execute("select 1 from users").fetchone():
            with (root / "demo.txt").open("x") as f:
                for role in ("agent", "responsable", "admin"):
                    pwd = secrets.token_urlsafe(14)
                    c.execute(
                        "insert into users(name,role,pw) values(?,?,?)",
                        (role, role, hasher.hash(pwd)),
                    )
                    print(role, pwd, file=f)
    key = root / "key"
    if not key.exists():
        key.write_text(secrets.token_hex(32))
    for f in (key, root / "demo.txt", root / "local.db"):
        if f.exists() and os.name != "nt":
            f.chmod(0o600)
    secret = os.getenv("LB_SECRET") or key.read_text()
    if len(secret.encode()) < 32:
        raise RuntimeError("LB_SECRET trop court")
    return secret


def settings():
    with db() as c:
        retention, limit = c.execute(
            "select retention,batch_max from settings where id=1"
        ).fetchone()
        return dict(retention=bool(retention), batch_max=limit)


def save(name, r):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        if not c.execute("select retention from settings where id=1").fetchone()[0]:
            return None
        return c.execute(
            "insert into history(owner,payload) values(?,?)", (name, json.dumps(r))
        ).lastrowid


def history(user, id=None, delete=False):
    name, role = user
    with db() as c:
        args = (name, role != "agent" and (not delete or role == "admin"), id, id)
        where = " where (owner=? or ?) and (? is null or id=?)"
        rows = c.execute(
            "select * from history" + where + " order by id desc", args
        ).fetchall()
        if delete and id:
            c.execute("delete from history" + where, args)
        return [dict(id=i, owner=o, date=d, **json.loads(r)) for i, o, d, r in rows]
