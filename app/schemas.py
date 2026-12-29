from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

def to_utc(value: datetime) -> datetime:
    return value.astimezone(timezone.utc).replace(tzinfo=None) if value.tzinfo else value


NO_NUL = r"^[^\x00]*$"
UTCTime = Annotated[datetime, AfterValidator(to_utc)]


class EarthquakeIn(BaseModel):
    place: str = Field(min_length=1, max_length=255, pattern=NO_NUL)
    magnitude: float = Field(ge=-2, le=10)
    depth: float = Field(ge=-10, le=1000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    time: UTCTime


class EarthquakePatch(BaseModel):
    place: str | None = Field(None, min_length=1, max_length=255, pattern=NO_NUL)
    magnitude: float | None = Field(None, ge=-2, le=10)
    depth: float | None = Field(None, ge=-10, le=1000)
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)
    time: UTCTime | None = None


class EarthquakeOut(EarthquakeIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class Page(BaseModel):
    page: int
    limit: int
    total: int
    pages: int
    items: list[EarthquakeOut]


class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=NO_NUL)
    password: str = Field(min_length=8, max_length=128)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"