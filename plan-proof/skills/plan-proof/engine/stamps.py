"""Version stamps for routine checks. The script, not the agent, says which version of a page a check ran on.
A version is one distinct content of the data file (its fingerprint). Check results live beside the data in <data>.checks.json."""
import hashlib, json, os, datetime
SKIP = ('routine_run', 'plan_checks_run')   # what the agent once typed about checks; not page content

def fp(d):
    body = {k: v for k, v in d.items() if k not in SKIP}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]

def side(path): return os.path.splitext(path)[0] + '.checks.json'

def load(path):
    p = side(path) if path else None
    return json.load(open(p)) if p and os.path.exists(p) else {'versions': [], 'checks': {}}

def current(st, d):
    """The version number this content has, or would get when recorded."""
    f = fp(d)
    return st['versions'].index(f) + 1 if f in st['versions'] else len(st['versions']) + 1

def record(path, d):
    """Remember this content as a version (render and check.py call this). Returns its number."""
    st = load(path); f = fp(d)
    if f not in st['versions']: st['versions'].append(f); json.dump(st, open(side(path), 'w'), indent=1)
    return st['versions'].index(f) + 1

def status(path, d, names):
    """For each check: version it ran on, how far behind, and the agent's reason when a stale one still holds."""
    st = load(path); cur = current(st, d); out = {}
    for n in names:
        c = st['checks'].get(n)
        if not c: out[n] = {'state': 'not run', 'cur': cur}; continue
        carried = c.get('carried', {}).get(str(cur))
        state = 'current' if c['v'] == cur else 'carried' if carried else 'behind'
        out[n] = {'state': state, 'v': c['v'], 'cur': cur, 'behind': cur - c['v'], 'why': carried}
    return out
