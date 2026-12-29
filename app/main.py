from contextlib import asynccontextmanager
from math import ceil
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Response
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import cache
from .auth import create_token, current_user, hash_password, verify_password
from .db import Base, engine, get_db
from .graphql_api import router as graphql_router
from .models import Earthquake, User
from .schemas import EarthquakeIn, EarthquakeOut, EarthquakePatch, Page, Token, UserIn


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="My API - Earthquakes", version="1.0.0", lifespan=lifespan)
app.include_router(graphql_router, prefix="/graphql")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


@app.get("/health")
def health():
    return {"status": "ok", "cache": cache.backend()}


@app.post("/auth/register", status_code=201, tags=["auth"])
def register(data: UserIn, db: Session = Depends(get_db)):
    db.add(User(username=data.username, password_hash=hash_password(data.password)))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Username already exists")
    return {"username": data.username}


@app.post("/auth/token", response_model=Token, tags=["auth"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password", {"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_token(user.username))


ItemId = Annotated[int, Path(ge=1, le=2147483647)]


def find(db: Session, item_id: int) -> Earthquake:
    item = db.get(Earthquake, item_id)
    if not item:
        raise HTTPException(404, "Earthquake not found")
    return item


@app.get("/earthquakes", response_model=Page, tags=["earthquakes"])
def list_items(
    response: Response,
    page: int = Query(1, ge=1, le=100000),
    limit: int = Query(20, ge=1, le=20),
    min_magnitude: float | None = None,
    db: Session = Depends(get_db),
):
    key = cache.make_key(f"list:{page}:{limit}:{min_magnitude}")
    if (data := cache.get(key)) is not None:
        response.headers["X-Cache"] = "HIT"
        return data
    where = [] if min_magnitude is None else [Earthquake.magnitude >= min_magnitude]
    total = db.scalar(select(func.count()).select_from(Earthquake).where(*where))
    rows = db.scalars(
        select(Earthquake).where(*where)
        .order_by(Earthquake.time.desc(), Earthquake.id.desc())
        .offset((page - 1) * limit).limit(limit)
    ).all()
    data = Page(
        page=page, limit=limit, total=total, pages=ceil(total / limit),
        items=[EarthquakeOut.model_validate(r) for r in rows],
    ).model_dump(mode="json")
    cache.put(key, data)
    response.headers["X-Cache"] = "MISS"
    return data


@app.get("/earthquakes/{item_id}", response_model=EarthquakeOut, tags=["earthquakes"])
def get_item(item_id: ItemId, response: Response, db: Session = Depends(get_db)):
    key = cache.make_key(f"item:{item_id}")
    if (data := cache.get(key)) is not None:
        response.headers["X-Cache"] = "HIT"
        return data
    data = EarthquakeOut.model_validate(find(db, item_id)).model_dump(mode="json")
    cache.put(key, data)
    response.headers["X-Cache"] = "MISS"
    return data


def save(db: Session, item: Earthquake, values: dict) -> Earthquake:
    for name, value in values.items():
        setattr(item, name, value)
    db.add(item)
    db.commit()
    cache.invalidate()
    return item


logged_in = [Depends(current_user)]


@app.post("/earthquakes", response_model=EarthquakeOut, status_code=201, dependencies=logged_in, tags=["earthquakes"])
def create_item(data: EarthquakeIn, db: Session = Depends(get_db)):
    return save(db, Earthquake(), data.model_dump())


@app.put("/earthquakes/{item_id}", response_model=EarthquakeOut, dependencies=logged_in, tags=["earthquakes"])
def replace_item(item_id: ItemId, data: EarthquakeIn, db: Session = Depends(get_db)):
    return save(db, find(db, item_id), data.model_dump())


@app.patch("/earthquakes/{item_id}", response_model=EarthquakeOut, dependencies=logged_in, tags=["earthquakes"])
def update_item(item_id: ItemId, data: EarthquakePatch, db: Session = Depends(get_db)):
    values = data.model_dump(exclude_unset=True)
    if None in values.values():
        raise HTTPException(422, "Fields cannot be null")
    return save(db, find(db, item_id), values)


@app.delete("/earthquakes/{item_id}", status_code=204, dependencies=logged_in, tags=["earthquakes"])
def delete_item(item_id: ItemId, db: Session = Depends(get_db)):
    db.delete(find(db, item_id))
    db.commit()
    cache.invalidate()