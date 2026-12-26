"""Validate optional claim-level evidence without changing legacy tree grades."""
import re

PARENTS = ('father', 'mother')
RANK = {'lead': 1, 'strong': 2, 'ok': 3}


def independent_records(keys, sources):
    """Group copies by explicit origin, otherwise by URL or key; review real independence."""
    records = set()
    for key in keys:
        source = sources.get(key)
        if not source or str(source.get('kind', '')).strip().lower().startswith('compiled tree'):
            continue
        records.add(source.get('origin') or source.get('url') or key)
    return records


def validate_claims(pid, person, sources, errors):
    """Return cited source keys. Narrative citations do not substantiate a claim."""
    used = set()
    claims = person.get('claims', {})
    if not isinstance(claims, dict):
        errors.append(f'{pid}: claims must be an object keyed by claim ID')
        return used
    if person.get('living') and claims:
        errors.append(f'{pid}: keep claims about living people in private research notes')
    roles = set()
    for key, claim in claims.items():
        label = f'{pid}.claims.{key}'
        if not re.fullmatch(r'[A-Za-z0-9_-]+', key) or not isinstance(claim, dict):
            errors.append(f'{label}: invalid claim ID or object')
            continue
        kind, status = claim.get('type'), claim.get('status')
        for field in ('type', 'text'):
            if not isinstance(claim.get(field), str) or not claim[field].strip():
                errors.append(f'{label}: missing {field}')
        if 'locator' in claim and not isinstance(claim['locator'], str):
            errors.append(f'{label}: locator must be text')
        if 'family' in claim and not isinstance(claim['family'], bool):
            errors.append(f'{label}: family must be a boolean')
        if kind in PARENTS:
            if not person.get(kind) or claim.get('parent') != person[kind]:
                errors.append(f'{label}: parent must match {kind} ID')
            if kind in roles:
                errors.append(f'{label}: duplicate {kind} assessment')
            roles.add(kind)
        elif 'parent' in claim:
            errors.append(f'{label}: parent requires type father or mother')
        if not isinstance(status, str) or status not in RANK:
            errors.append(f'{label}: invalid claim status')
            continue
        keys = claim.get('sources', [])
        if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
            errors.append(f'{label}: sources must be a list of source keys')
            continue
        used.update(keys)
        for k in keys:
            if k not in sources:
                errors.append(f'{label}: unknown source {k}')
        if not keys and not (status == 'lead' and claim.get('family') is True):
            errors.append(f'{label}: cite a record or label a family lead')
        records = independent_records(keys, sources)
        if status == 'strong' and len(records) < 2:
            errors.append(f'{label}: Strong needs two independent records')
        if status == 'ok' and not records:
            errors.append(f'{label}: Confirmed needs a non-compiled record')
    return used


def edge_claim(person, role):
    return next((c for c in person.get('claims', {}).values() if c['type'] == role), None)


def edge_grade(person, role):
    claim = edge_claim(person, role)
    return claim['status'] if claim else ('strong' if person.get('link') == 'uncertain' else 'ok')


def confirmed_identity(person, sources):
    """An identity claim may support a Confirmed profile; a birth/death claim alone may not."""
    return any(c['type'] == 'identity' and c['status'] == 'ok'
               and independent_records(c.get('sources', []), sources)
               for c in person.get('claims', {}).values())
