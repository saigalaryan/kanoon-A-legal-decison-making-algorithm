from __future__ import annotations

from typing import List

from geopy.distance import geodesic

from config import POLICE_STATIONS_PATH
from data_loader import DataLoader


class LocationEngine:
    def find_nearest_stations(self, lat: float, lng: float, limit: int = 5) -> List[dict]:
        df = DataLoader().load_police_stations(POLICE_STATIONS_PATH)
        origin = (lat, lng)
        df = df.copy()
        df["distance_km"] = df.apply(lambda row: round(geodesic(origin, (row["latitude"], row["longitude"])).km, 2), axis=1)
        return df.sort_values("distance_km").head(limit).to_dict("records")
