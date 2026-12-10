"""Small, typed client for NHTSA's free public APIs (no key needed).

- VIN decode:  vpic.nhtsa.dot.gov
- Recalls and complaints: api.nhtsa.gov
"""

from __future__ import annotations

import time

import httpx
from pydantic import BaseModel

from .components import systems_from_api

VPIC_URL = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/{vin}"
RECALLS_URL = "https://api.nhtsa.gov/recalls/recallsByVehicle"
COMPLAINTS_URL = "https://api.nhtsa.gov/complaints/complaintsByVehicle"


class NHTSAError(RuntimeError):
    pass


class Vehicle(BaseModel):
    vin: str | None = None
    make: str
    model: str
    year: int
    engine: str | None = None
    drive_type: str | None = None


class Recall(BaseModel):
    campaign_number: str
    component: str
    summary: str
    consequence: str | None = None
    remedy: str | None = None
    park_it: bool = False  # NHTSA says do not drive


class Complaint(BaseModel):
    odi_number: int
    components: str
    systems: list[str]
    summary: str
    crash: bool = False
    fire: bool = False


class NHTSAClient:
    def __init__(self, client: httpx.Client | None = None, retries: int = 2):
        self._http = client or httpx.Client(timeout=15.0)
        self._retries = retries

    def _get(self, url: str, params: dict | None = None) -> dict:
        last: Exception | None = None
        for attempt in range(self._retries + 1):
            try:
                r = self._http.get(url, params=params)
                if r.status_code >= 500:
                    raise NHTSAError(f"NHTSA server error {r.status_code}")
                if r.status_code == 400:  # NHTSA returns 400 when it has no data for a vehicle
                    return {}
                r.raise_for_status()
                return r.json()
            except (httpx.TransportError, NHTSAError) as e:
                last = e
                time.sleep(0.5 * (2**attempt))
        raise NHTSAError(f"request failed after retries: {last}")

    def decode_vin(self, vin: str) -> Vehicle:
        vin = vin.strip().upper()
        if len(vin) != 17:
            raise ValueError("A VIN must be 17 characters")
        data = self._get(VPIC_URL.format(vin=vin), {"format": "json"})
        row = (data.get("Results") or [{}])[0]
        if not row.get("Make") or not row.get("ModelYear"):
            raise NHTSAError(f"Could not decode VIN {vin}: {row.get('ErrorText', 'no result')}")
        engine = " ".join(x for x in [row.get("DisplacementL") and f"{row['DisplacementL']}L",
                                       row.get("EngineCylinders") and f"{row['EngineCylinders']} cyl"] if x)
        return Vehicle(vin=vin, make=row["Make"], model=row.get("Model", ""), year=int(row["ModelYear"]),
                       engine=engine or None, drive_type=row.get("DriveType") or None)

    def recalls(self, make: str, model: str, year: int) -> list[Recall]:
        data = self._get(RECALLS_URL, {"make": make, "model": model, "modelYear": year})
        return [
            Recall(campaign_number=r.get("NHTSACampaignNumber", ""), component=r.get("Component", ""),
                   summary=r.get("Summary", ""), consequence=r.get("Consequence"), remedy=r.get("Remedy"),
                   park_it=bool(r.get("parkIt")))
            for r in data.get("results", [])
        ]

    def complaints(self, make: str, model: str, year: int) -> list[Complaint]:
        data = self._get(COMPLAINTS_URL, {"make": make, "model": model, "modelYear": year})
        return [
            Complaint(odi_number=c["odiNumber"], components=c.get("components", ""),
                      systems=systems_from_api(c.get("components", "")), summary=c.get("summary", ""),
                      crash=bool(c.get("crash")), fire=bool(c.get("fire")))
            for c in data.get("results", [])
        ]
