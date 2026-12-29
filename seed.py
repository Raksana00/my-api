import csv
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import func, select

from app import cache
from app.db import Base, SessionLocal, engine
from app.models import Earthquake

CSV_PATH = Path(__file__).parent / "data" / "earthquakes.csv"
URL = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv"
       "&starttime=2015-01-01&minmagnitude=5&limit=2000&orderby=time")


def load_rows():
    if not CSV_PATH.exists():
        print("Downloading data from USGS...")
        with urllib.request.urlopen(URL, timeout=60) as response:
            CSV_PATH.parent.mkdir(exist_ok=True)
            CSV_PATH.write_bytes(response.read())
    with CSV_PATH.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        known = set(db.scalars(select(Earthquake.source_id)))
        for row in load_rows():
            if row["id"] in known or not row["mag"] or not row["depth"]:
                continue
            moment = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
            db.add(Earthquake(
                source_id=row["id"], place=(row["place"] or "Unknown")[:255],
                magnitude=float(row["mag"]), depth=float(row["depth"]),
                latitude=float(row["latitude"]), longitude=float(row["longitude"]),
                time=moment.astimezone(timezone.utc).replace(tzinfo=None),
            ))
        db.commit()
        cache.invalidate()
        print("Rows in database:", db.scalar(select(func.count()).select_from(Earthquake)))


if __name__ == "__main__":
    main()