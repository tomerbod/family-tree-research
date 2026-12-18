"""Evidence rules shared by the standalone skill and the Eden validator."""
import re

RANK = {"lead": 1, "strong": 2, "ok": 3}
PARENTS = ("father", "mother")


def independent_records(keys, sources):
    """Two copies of the same record count once. Independence still needs review."""
    records = set()
    for key in keys:
        source = sources.get(key)
        if not source or str(source.get("kind", "")).lower().startswith("compiled tree"):
            continue
        origin = source.get("origin") or source.get("url") or key
        if isinstance(origin, str):
            records.add(origin)
    return records


def validate_claims(pid, person, sources, errors):
    """Return referenced keys. Narrative citations never prove a structured claim."""
    used = set()
    claims = person.get("claims", {})
    if not isinstance(claims, dict):
        errors.append(f"{pid}: claims must be an object keyed by claim ID")
        return used
    if person.get("link") not in (None, "uncertain"):
        errors.append(f"{pid}: invalid link")
    roles = set()
    for key, claim in claims.items():
        label = f"{pid}.claims.{key}"
        if not re.fullmatch(r"[\w-]+", key) or not isinstance(claim, dict):
            errors.append(f"{label}: invalid claim")
            continue
        kind, status = claim.get("type"), claim.get("status")
        for field in ("type", "text"):
            if not isinstance(claim.get(field), str) or not claim[field].strip():
                errors.append(f"{label}: missing {field}")
        if "locator" in claim and not isinstance(claim["locator"], str):
            errors.append(f"{label}: locator must be text")
        if "family" in claim and not isinstance(claim["family"], bool):
            errors.append(f"{label}: family must be a boolean")
        if kind in PARENTS:
            if not person.get(kind) or claim.get("parent") != person[kind]:
                errors.append(f"{label}: parent must match {kind} ID")
            if kind in roles:
                errors.append(f"{label}: duplicate {kind} assessment")
            roles.add(kind)
        elif "parent" in claim:
            errors.append(f"{label}: parent requires type father or mother")
        if not isinstance(status, str) or status not in RANK:
            errors.append(f"{label}: invalid claim status")
            continue
        keys = claim.get("sources", [])
        if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
            errors.append(f"{label}: sources must be a list of source keys")
            continue
        used.update(keys)
        for k in keys:
            if k not in sources:
                errors.append(f"{label}: unknown source {k}")
        if not keys and not (status == "lead" and claim.get("family") is True):
            errors.append(f"{label}: cite a record or label a family lead")
        if status == "strong" and len(independent_records(keys, sources)) < 2:
            errors.append(f"{label}: Strong needs two independent records")
        if status == "ok" and not independent_records(keys, sources):
            errors.append(f"{label}: Confirmed needs a non-compiled record")
    return used


def profile_records(person, keys, sources):
    """An assessed identity can support the profile; a birth date alone cannot."""
    keys = set(keys)
    claims = person.get("claims")
    if isinstance(claims, dict):
        for claim in claims.values():
            if (isinstance(claim, dict) and claim.get("type") == "identity"
                    and RANK.get(str(claim.get("status")), 0) >= RANK[person["status"]]
                    and isinstance(claim.get("sources"), list)):
                keys.update(k for k in claim["sources"] if isinstance(k, str))
    return independent_records(keys, sources) | {k for k in keys if k.startswith(("https://", "http://"))}


def edge_grade(person, role):
    for claim in person.get("claims", {}).values():
        if claim["type"] == role:
            return claim["status"]
    return "strong" if person.get("link") == "uncertain" else "ok"
