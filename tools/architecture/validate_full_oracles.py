"""Pure reference checks for future FULL components, not runtime enforcement."""
from datetime import datetime
from math import isfinite
from pathlib import PurePosixPath
import re


def profile_missing(required, methods):
    """Missing competencies remain explicit; this does not prove competence."""
    if len(set(required)) != len(required):
        raise ValueError('duplicate competency')
    keys = [(m['method_id'], m['version']) for m in methods]
    if len(set(keys)) != len(keys):
        raise ValueError('duplicate method version')
    return sorted(set(required) - {m['competency_id'] for m in methods})


def _time(value):
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timezone required')
    return result


def independent_mandates(mandates, author, purpose, now):
    """Reference separation gate; real identities and mandates must be trusted."""
    eligible = [m for m in mandates if m['expert_id'] != author
                and not m['conflict_declared'] and m['purpose'] == purpose
                and _time(m['expires_at']) > _time(now)]
    return len({m['expert_id'] for m in eligible}) == len(eligible) and len({m['independence_group'] for m in eligible}) >= 2


def temporal_split(origin, horizon_end, train, test):
    """Evaluator-only split; predictor receives train, never test values."""
    o, h = _time(origin), _time(horizon_end)
    ids = [r['record_id'] for r in train + test]
    return bool(train and test and o < h and len(set(ids)) == len(ids)
                and all(_time(r['event_at']) <= _time(r['available_at']) <= o for r in train)
                and all(o < _time(r['event_at']) <= h and _time(r['event_at']) <= _time(r['available_at']) for r in test))


def mae(pairs, field):
    if not pairs or len({r['record_id'] for r in pairs}) != len(pairs):
        raise ValueError('empty or duplicate forecast observations')
    if any(not isfinite(r[field]) or not isfinite(r['actual']) for r in pairs):
        raise ValueError('nonfinite')
    return sum(abs(r[field] - r['actual']) for r in pairs) / len(pairs)


def export_members(members, export_scope, permitted_scope, allowed_licenses):
    """Conservative portable relative names; only explicit permitted scopes."""
    if not members or not export_scope or not set(export_scope) <= set(permitted_scope):
        return False
    seen = set()
    for member in members:
        path = member['relative_path']
        p = PurePosixPath(path)
        if not re.fullmatch(r'[A-Za-z0-9_./-]+', path) or p.is_absolute() or any(x in ('', '.', '..') for x in path.split('/')):
            return False
        # Conservative case-insensitive uniqueness for portable export.
        if path.casefold() in seen or member['license_ref'] not in allowed_licenses or not set(member['scope']) <= set(export_scope):
            return False
        seen.add(path.casefold())
    return True
