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
    root.mkdir(parents=True, exist_ok=True)
    with db() as c:
        c.execute(
            "create table if not exists users(name text primary key,role text,pw text)"
        )
        c.execute(
            "create table if not exists history(id integer primary key autoincrement,owner text,dt text default current_timestamp,payload text)"
        )
        if not c.execute("select 1 from users").fetchone():
            with (root / "demo.txt").open("x") as f:
                for role in ("agent", "responsable", "admin"):
                    pwd = secrets.token_urlsafe(14)
                    c.execute(
                        "insert into users values(?,?,?)",
                        (role, role, hasher.hash(pwd)),
                    )
                    print(role, pwd, file=f)
    key = root / "key"
    if not key.exists():
        key.write_text(secrets.token_hex(32))
    return os.getenv("LB_SECRET") or key.read_text()


def save(name, r):
    with db() as c:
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
