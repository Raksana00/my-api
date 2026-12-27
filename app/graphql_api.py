from datetime import datetime

import strawberry
from sqlalchemy import select
from strawberry.fastapi import GraphQLRouter

from .db import SessionLocal
from .models import Earthquake


@strawberry.type
class EarthquakeType:
    id: int
    place: str
    magnitude: float
    depth: float
    latitude: float
    longitude: float
    time: datetime


def convert(row: Earthquake) -> EarthquakeType:
    return EarthquakeType(**{f: getattr(row, f) for f in EarthquakeType.__annotations__})


@strawberry.type
class Query:
    @strawberry.field
    def earthquakes(self, page: int = 1, limit: int = 20) -> list[EarthquakeType]:
        if not 1 <= page <= 100000 or not 1 <= limit <= 20:
            raise ValueError("page must be 1-100000 and limit 1-20")
        query = select(Earthquake).order_by(Earthquake.time.desc(), Earthquake.id.desc())
        with SessionLocal() as db:
            return [convert(r) for r in db.scalars(query.offset((page - 1) * limit).limit(limit))]

    @strawberry.field
    def earthquake(self, id: int) -> EarthquakeType | None:
        with SessionLocal() as db:
            row = db.get(Earthquake, id)
            return convert(row) if row else None


# Limit aliases so that one request cannot bypass the 20-item page limit many times over.
from strawberry.extensions import MaxAliasesLimiter, QueryDepthLimiter

schema = strawberry.Schema(Query, extensions=[lambda: MaxAliasesLimiter(max_alias_count=3), lambda: QueryDepthLimiter(max_depth=5)])
router = GraphQLRouter(schema)
