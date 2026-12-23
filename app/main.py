import time, uuid, json, logging, statistics, platform, sqlite3
from collections import Counter, deque, defaultdict
from typing import Literal, Annotated
import jwt, psutil
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ConfigDict, ValidationError
from argon2.exceptions import VerifyMismatchError

load_dotenv()
from . import store, nlp

key = store.init()
app = FastAPI(title="LinguaBridge AI", version="1.0.0", contact={"name": "Aya Qabil"})
v = "/api/v1/"
counts = Counter()
limits = defaultdict(deque)


def error(code, msg):
    return JSONResponse({"detail": msg}, status_code=code)


@app.middleware("http")
async def monitor(req: Request, call_next):
    start = time.monotonic()
    uid = uuid.uuid4().hex
    login = req.url.path == v + "auth/login"
    q = limits[req.client.host, login]
    while q and q[0] < start - 60:
        q.popleft()
    if len(q) >= (12 if login else 240):
        res = error(429, "Réessayez dans une minute")
    elif (
        not req.headers.get("content-length", "0").isdigit()
        or len(req.headers.get("content-length", "0")) > 12
    ):
        res = error(400, "Longueur invalide")
    elif int(req.headers.get("content-length", "0")) > 150000:
        res = error(413, "Requête trop grande")
    else:
        q.append(start)
        try:
            # Count streamed bodies too, including chunked requests.
            body = bytearray()
            async for chunk in req.stream():
                if len(body) + len(chunk) > 150000:
                    res = error(413, "Requête trop grande")
                    break
                body.extend(chunk)
            else:
                req._body = bytes(body)
                res = await call_next(req)
        except Exception:
            res = error(500, "Incident interne")
    ms = round((time.monotonic() - start) * 1000, 2)
    counts["total"] += 1
    counts["errors"] += int(res.status_code >= 400)
    res.headers.update(
        {"X-Request-ID": uid, "X-Latency-ms": str(ms), "Cache-Control": "no-store"}
    )
    logging.getLogger("uvicorn.error").info(
        json.dumps(dict(id=uid, status=res.status_code, ms=ms, method=req.method))
    )
    return res


@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return error(422, "Champs invalides ou longueur dépassée")


class Credentials(BaseModel):
    username: str = Field(pattern="^[a-z0-9_]{3,32}$")
    password: str = Field(min_length=10, max_length=128)


class Account(Credentials):
    role: Literal["agent", "responsable", "admin"]


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=4, max_length=1200, pattern=r"\S")
    target: Literal["fr", "en", "ar", "es", "it", "de"] | None = None
    save: bool = False


class Batch(BaseModel):
    items: list[dict] = Field(min_length=1, max_length=50)


@app.post(v + "auth/login")
def login(data: Credentials):
    with store.db() as c:
        row = c.execute(
            "select pw,revision from users where active=1 and name=?", (data.username,)
        ).fetchone()
    try:
        if row and store.hasher.verify(row[0], data.password):
            return dict(
                access_token=jwt.encode(
                    dict(
                        sub=data.username, revision=row[1], exp=int(time.time()) + 3600
                    ),
                    key,
                    algorithm="HS256",
                ),
                token_type="bearer",
            )
    except VerifyMismatchError:
        pass
    raise HTTPException(401, "Identifiants invalides")


def identity(auth=Depends(HTTPBearer())):
    try:
        claims = jwt.decode(
            auth.credentials,
            key,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
        name = claims["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Session invalide ou expirée")
    with store.db() as c:
        row = c.execute(
            "select role from users where active=1 and name=? and revision=?",
            (name, claims.get("revision", -1)),
        ).fetchone()
    if not row:
        raise HTTPException(401)
    return name, row[0]


User = Annotated[tuple, Depends(identity)]


@app.get(v + "auth/me")
def me(user: User):
    return dict(name=user[0], role=user[1])


@app.post(v + "users", status_code=201)
def create(data: Account, user: User):
    if user[1] != "admin":
        raise HTTPException(403)
    try:
        with store.db() as c:
            c.execute(
                "insert into users(name,role,pw) values(?,?,?)",
                (data.username, data.role, store.hasher.hash(data.password)),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Compte existant")
    return {"name": data.username}


class Update(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    role: Literal["agent", "responsable", "admin"]
    active: bool
    password: str | None = Field(default=None, min_length=10, max_length=128)


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    retention: bool
    batch_max: int = Field(ge=1, le=50)


def admin(user: User):
    if user[1] != "admin":
        raise HTTPException(403, "Accès administrateur requis")
    return user[0]


@app.get(v + "users")
def users(actor=Depends(admin)):
    with store.db() as c:
        return [
            dict(username=n, role=r, active=bool(a))
            for n, r, a in c.execute("select name,role,active from users order by name")
        ]


@app.patch(v + "users/{name}")
def update(name: str, data: Update, actor=Depends(admin)):
    if name == actor and (not data.active or data.role != "admin"):
        raise HTTPException(409, "Impossible de retirer son propre accès")
    hashed = store.hasher.hash(data.password) if data.password else None
    with store.db() as c:
        if not c.execute(
            "update users set role=?,active=?,pw=coalesce(?,pw),revision=revision+1 where name=?",
            (data.role, data.active, hashed, name),
        ).rowcount:
            raise HTTPException(404)
    return dict(username=name, role=data.role, active=data.active)


@app.put(v + "parametres")
def configure(data: Settings, actor=Depends(admin)):
    with store.db() as c:
        c.execute(
            "update settings set retention=?,batch_max=? where id=1",
            (data.retention, data.batch_max),
        )
    return store.settings()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    return {"status": "ready"} if nlp.ready() else error(503, "Modèles absents")


@app.get(v + "modeles")
def models(user: User):
    return dict(
        parametres=store.settings(),
        langues=nlp.LANG,
        version=app.version,
        CPU=platform.machine(),
        RAM_Go=round(psutil.virtual_memory().total / 2**30, 1),
        RSS_Mo=round(psutil.Process().memory_info().rss / 2**20),
        charges={
            name: bool(f.cache_info().currsize)
            for name, f in zip(
                ["Lingua", "M2M100 INT8", "Twitter XLM-R ONNX"],
                [nlp.detector, nlp.mt, nlp.sa],
            )
        },
    )


def process(m, user, mode="analyse-complete"):
    if mode == "traduction" and not m.target:
        raise HTTPException(422, "Cible obligatoire")
    try:
        r = nlp.analyze(m.text, m.target, mode)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception:
        raise HTTPException(503, "Modèle indisponible")
    if m.save and mode == "analyse-complete":
        r["id"] = store.save(user[0], r)
        if r["id"] is None:
            r["avertissement"] = "Conservation désactivée par administration"
    return r


def register(mode):
    def endpoint(m: Message, user: User):
        return process(m, user, mode)

    app.add_api_route(v + mode, endpoint, methods=["POST"], name=mode)


for mode in [
    "langue/detecter",
    "traduction",
    "sentiment",
    "priorite",
    "analyse-complete",
]:
    register(mode)


@app.post(v + "analyse-lot")
def batch(data: Batch, user: User):
    if len(data.items) > store.settings()["batch_max"]:
        raise HTTPException(422, "Limite de lot dépassée")
    rows = []
    for item in data.items:
        try:
            rows.append(process(Message(**item), user))
        except ValidationError:
            rows.append({"erreur": "Ligne invalide"})
        except HTTPException as e:
            rows.append({"erreur": e.detail})
    return rows


@app.get(v + "historique")
def history(user: User):
    return store.history(user)


@app.get(v + "historique/{id}")
def detail(id: int, user: User):
    rows = store.history(user, id)
    if not rows:
        raise HTTPException(404)
    return rows[0]


@app.delete(v + "historique/{id}")
def delete(id: int, user: User):
    if not store.history(user, id, True):
        raise HTTPException(404)
    return {"deleted": id}


@app.get(v + "statistiques")
def stats(user: User):
    rows = store.history(user)
    ms = [x["ms"] for x in rows] or [0]
    div = [
        x["divergence"] for x in rows if "divergence" in x and x["code"] != x["cible"]
    ]

    def dist(k):
        return Counter(x[k] for x in rows)

    return dict(
        total=len(rows),
        langues=dist("langue"),
        sentiments=Counter(x["sentiment"]["classe"] for x in rows),
        priorites=dist("priorite"),
        jours=Counter(x["date"][:10] for x in rows),
        urgents=sum(x["priorite"] in ("Critique", "Élevée") for x in rows),
        moyenne=statistics.mean(ms),
        mediane=statistics.median(ms),
        divergence=statistics.mean(div) if div else None,
        erreurs_http=counts["errors"] / max(1, counts["total"]),
    )
