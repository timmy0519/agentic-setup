"""What a kind of task comes with: the base (every task) plus the kind's own file, merged."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = os.environ.get('PLAN_PROOF_KINDS') or os.path.join(HERE, 'kinds')   # point at your own kinds folder to keep them outside the plugin

def read(name):
    p = os.path.join(KINDS, str(name) + '.json')
    return json.load(open(p)) if os.path.exists(p) else None

def load(kind):
    """The merged template for a kind, or {} when the kind has no file. Each comes_with line says where it is from."""
    k = read(kind)
    if k is None: return {}
    b = {} if kind == 'base' else (read('base') or {})   # base alone is not merged with itself
    drop = set(k.get('drop', []))
    keep = lambda xs: [x for x in xs if x not in drop]
    return {
        'name': k.get('name', kind),
        'page_url': k.get('page_url', ''),
        'comes_with': [{'text': x, 'from': 'base'} for x in keep(b.get('comes_with', []))] + [{'text': x, 'from': 'kind'} for x in k.get('comes_with', [])],
        'decisions': b.get('decisions', []) + k.get('decisions', []),
        'plan_routine': k.get('plan_routine', b.get('plan_routine', [])),   # checks on the plan page itself, before it is shown
        'routine': k.get('routine', []) + [x for x in keep(b.get('routine', [])) if x not in k.get('routine', [])],
        'beyond': [r for r in b.get('beyond', []) if r['when'] not in drop] + k.get('beyond', []),
        'out_of_scope': [r for r in b.get('out_of_scope', []) if r['when'] not in drop] + k.get('out_of_scope', []),
        'packs': b.get('packs', []) + [x for x in k.get('packs', []) if x['id'] not in [y['id'] for y in b.get('packs', [])]],
    }

def resolves(where):
    """A pack points at a skill (skill:<name>) or at a file. A file must exist."""
    if where.startswith('skill:'): return len(where) > 6   # the name is looked up by skill_found(), which only warns
    p = os.path.expanduser(where)
    return os.path.exists(p if os.path.isabs(p) else os.path.join(HERE, p))

SKILL_DIRS = ['~/.claude/skills', '~/.claude/plugins', '.claude/skills'] + [x for x in os.environ.get('PLAN_PROOF_SKILL_DIRS', '').split(os.pathsep) if x]
def skill_found(where):
    """True when a folder named like the skill, holding SKILL.md, is under one of the skill folders. Built-in skills are not on disk."""
    name = where[6:].split(':')[-1]
    for root in SKILL_DIRS:
        for dp, dn, fn in os.walk(os.path.expanduser(root)):
            if os.path.basename(dp) == name and 'SKILL.md' in fn: return True
            if dp.count(os.sep) - os.path.expanduser(root).count(os.sep) > 7: dn[:] = []
    return False

def packs(d, T):
    """The rule packs on one plan: (attached, not_needed, errors, warnings). A pack is a named set of checks kept elsewhere;
    the template only suggests it and says where it lives. Attached packs count as routine checks, by name."""
    sug = {x['id']: x for x in T.get('packs', [])}
    att, errs, warns, seen = [], [], [], set()
    for i, x in enumerate(d.get('packs', [])):
        if isinstance(x, str):
            if x not in sug: errs.append(f'packs.{i}: "{x}" is not a rule pack this kind of task suggests ({", ".join(sug) or "it suggests none"}). To attach one from elsewhere give id, name and where'); continue
            x = sug[x]
        elif not all(x.get(k) for k in ('id', 'name', 'where')): errs.append(f'packs.{i}: a pack from elsewhere needs id, name and where (skill:<name> or a file path)'); continue
        if not resolves(x['where']): errs.append(f'packs.{i}: "{x["name"]}" points at {x["where"]}, which is not there')
        if any(k in x['where'] for k in ('CLAUDE.md', 'AGENTS.md', '.claude/rules/', 'MEMORY.md')): warns.append(f'packs.{i}: "{x["name"]}" is kept in a file that loads into every session ({x["where"]}). Keep a pack where it loads on demand: a skill, or a file opened only when the pack is attached')
        elif x['where'].startswith('skill:') and not skill_found(x['where']): warns.append(f'packs.{i}: no skill folder named "{x["where"][6:]}" was found; check the name (a built-in skill is not on disk)')
        att.append(x); seen.add(x['id'])
    nn = []
    for i, x in enumerate(d.get('packs_not_needed', [])):
        if not x.get('id') or not x.get('why'): errs.append(f'packs_not_needed.{i}: needs id and why'); continue
        if len(x['why']) < 20: errs.append(f'packs_not_needed.{i}: "{x["why"]}" does not say why. Name what about this task makes the pack not apply; the user reads this line'); continue
        if x['id'] in seen: errs.append(f'packs_not_needed.{i}: "{x["id"]}" is also attached; it cannot be both'); continue
        nn.append({'name': sug.get(x['id'], {}).get('name', x['id']), 'when': sug.get(x['id'], {}).get('when', ''), 'why': x['why']}); seen.add(x['id'])
    for k, x in sug.items():
        if not resolves(x['where']): errs.append(f'template: rule pack "{x["name"]}" points at {x["where"]}, which is not there')
        if k not in seen: errs.append(f'packs: this kind of task suggests "{x["name"]}" when: {x["when"]}. Attach it (packs: ["{k}"]) or say why not (packs_not_needed: [{{"id": "{k}", "why": "..."}}])')
    return att, nn, errs, warns
