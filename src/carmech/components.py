"""Turn NHTSA component strings into a small set of systems we can predict and score.

NHTSA component descriptions look like "SERVICE BRAKES, HYDRAULIC:FOUNDATION COMPONENTS".
The part before ":" is the system. Some system names contain a comma themselves
("SERVICE BRAKES, HYDRAULIC"), so we can't just split on commas.
"""

# Words that continue a system name after a comma, e.g. "SERVICE BRAKES, HYDRAULIC".
_CONTINUATIONS = {"HYDRAULIC", "AIR", "ELECTRIC", "GASOLINE", "DIESEL", "OTHER"}

# Map raw system names to the labels we score against.
_SYSTEM_MAP = {
    "SERVICE BRAKES": "SERVICE BRAKES",
    "SERVICE BRAKES, HYDRAULIC": "SERVICE BRAKES",
    "SERVICE BRAKES, AIR": "SERVICE BRAKES",
    "SERVICE BRAKES, ELECTRIC": "SERVICE BRAKES",
    "PARKING BRAKE": "PARKING BRAKE",
    "ENGINE": "ENGINE",
    "ENGINE AND ENGINE COOLING": "ENGINE",
    "POWER TRAIN": "POWER TRAIN",
    "STEERING": "STEERING",
    "SUSPENSION": "SUSPENSION",
    "WHEELS": "WHEELS",
    "TIRES": "TIRES",
    "ELECTRICAL SYSTEM": "ELECTRICAL SYSTEM",
    "EXTERIOR LIGHTING": "LIGHTING",
    "INTERIOR LIGHTING": "LIGHTING",
    "FUEL SYSTEM": "FUEL SYSTEM",
    "FUEL SYSTEM, GASOLINE": "FUEL SYSTEM",
    "FUEL SYSTEM, DIESEL": "FUEL SYSTEM",
    "FUEL SYSTEM, OTHER": "FUEL SYSTEM",
    "FUEL/PROPULSION SYSTEM": "FUEL SYSTEM",
    "HYBRID PROPULSION SYSTEM": "HYBRID/EV PROPULSION",
    "ELECTRIC PROPULSION SYSTEM": "HYBRID/EV PROPULSION",
    "AIR BAGS": "AIR BAGS",
    "SEAT BELTS": "SEAT BELTS",
    "SEATS": "SEATS",
    "STRUCTURE": "STRUCTURE",
    "VISIBILITY": "VISIBILITY",
    "LATCHES/LOCKS/LINKAGES": "LATCHES/LOCKS",
    "VEHICLE SPEED CONTROL": "SPEED CONTROL",
    "EXHAUST SYSTEM": "EXHAUST",
}

# Systems where the assistant must tell the user to stop driving and get help.
SAFETY_CRITICAL = {"SERVICE BRAKES", "STEERING", "AIR BAGS", "FUEL SYSTEM", "TIRES", "WHEELS", "SUSPENSION"}

LABELS = sorted(set(_SYSTEM_MAP.values()))


def system_of(component: str) -> str | None:
    """'SERVICE BRAKES, HYDRAULIC:ABS' -> 'SERVICE BRAKES'. Returns None if not a scored system."""
    raw = component.split(":", 1)[0].strip().upper()
    return _SYSTEM_MAP.get(raw)


def split_components(components: str) -> list[str]:
    """Split the API's comma-joined 'components' field without breaking names like
    'SERVICE BRAKES, HYDRAULIC'."""
    parts: list[str] = []
    for token in (t.strip() for t in components.split(",")):
        if not token:
            continue
        head = token.split(":", 1)[0]
        if parts and head in _CONTINUATIONS:
            parts[-1] = f"{parts[-1]}, {token}"
        else:
            parts.append(token)
    return parts


def systems_from_api(components: str) -> list[str]:
    """Unique scored systems from an API complaint, in order."""
    out: list[str] = []
    for part in split_components(components):
        s = system_of(part)
        if s and s not in out:
            out.append(s)
    return out
