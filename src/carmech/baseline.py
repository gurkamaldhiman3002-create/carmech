"""Keyword baseline. The agent has to beat this to be worth anything."""

from __future__ import annotations

import re

KEYWORDS: dict[str, list[str]] = {
    "SERVICE BRAKES": ["brake", "brakes", "braking", "abs", "rotor", "caliper", "pedal went", "stopping"],
    "PARKING BRAKE": ["parking brake", "emergency brake", "e-brake"],
    "ENGINE": ["engine", "stall", "stalled", "misfire", "oil", "coolant", "overheat", "check engine", "knock"],
    "POWER TRAIN": ["transmission", "shift", "shifting", "gear", "cvt", "clutch", "drivetrain", "axle"],
    "STEERING": ["steering", "steer", "power steering", "wheel locked", "pulls to"],
    "SUSPENSION": ["suspension", "strut", "shock", "control arm", "clunk", "sway bar", "ball joint"],
    "WHEELS": ["wheel bearing", "lug", "rim", "hub"],
    "TIRES": ["tire", "tyre", "blowout", "tread", "flat"],
    "ELECTRICAL SYSTEM": ["battery", "electrical", "dashboard", "screen", "alternator", "fuse", "infotainment"],
    "LIGHTING": ["headlight", "tail light", "taillight", "bulb", "turn signal"],
    "FUEL SYSTEM": ["fuel", "gas smell", "fuel pump", "leak gas", "gasoline"],
    "HYBRID/EV PROPULSION": ["hybrid", "ev ", "charging", "high voltage", "range"],
    "AIR BAGS": ["airbag", "air bag", "srs"],
    "SEAT BELTS": ["seat belt", "seatbelt", "buckle"],
    "SEATS": ["seat"],
    "STRUCTURE": ["frame", "rust", "body", "hood"],
    "VISIBILITY": ["windshield", "wiper", "mirror", "defrost", "sun visor"],
    "LATCHES/LOCKS": ["door lock", "latch", "trunk", "door handle"],
    "SPEED CONTROL": ["cruise control", "accelerat", "throttle", "unintended"],
    "EXHAUST": ["exhaust", "muffler", "catalytic"],
}


def predict(text: str) -> list[str]:
    t = " " + re.sub(r"\s+", " ", text.lower()) + " "
    scores = {sys: sum(t.count(k) for k in kws) for sys, kws in KEYWORDS.items()}
    ranked = sorted(scores, key=lambda s: scores[s], reverse=True)
    return [s for s in ranked if scores[s] > 0][:3] or ["ENGINE"]
