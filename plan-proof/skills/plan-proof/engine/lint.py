#!/usr/bin/env python3
"""Lint a Plan & Proof data file. Errors block rendering; warnings do not.
usage: lint.py data.json"""
import json, re, sys, os
import tpl, stamps
HERE = os.path.dirname(os.path.abspath(__file__))
REASONS = json.load(open(os.path.join(HERE, 'schema.json')))['$defs']['note']['properties']['reason']['enum']
ALLOWED = {'div','span','b','i','em','strong','br','p','ul','ol','li','table','thead','tbody','tr','th','td','svg','g','path','rect','circle','line','text','polyline','code','small','pre','img'}

BUILT = re.compile(r'\b(schema|lint|json|script|html|css|api|endpoint|database|function|class|refactor|field|renderer|regex)\b', re.I)
def lint(d, path=None):
    E, W = [], []
    ref = bool(d.get('sections'))   # a page for a kind of task: lists to read, no requirements
    for k in ('id', 'title', 'goal', 'kind') + (() if ref else ('must_work',)):
        if not d.get(k): E.append(f'{k}: missing')
    for i, s in enumerate(d.get('sections', [])):
        if not s.get('head') or not s.get('items'): E.append(f'sections.{i}: needs a head and at least one item')
    T = {} if ref else tpl.load(d.get('kind'))
    if d.get('kind') and not ref and not T:
        W.append(f"kind: no template named {d['kind']}; the page will show no routine and no usual lines")
    ch = d.get('kind_changes', {})
    has = [c['text'] for c in T.get('comes_with', [])] + T.get('routine', [])
    for x in ch.get('without', []):
        if x not in has: W.append(f'kind_changes.without: "{x}" is not something this kind of task comes with; nothing is left out')
    known = [x for x in T.get('routine', []) if x not in ch.get('without', [])] + ch.get('also_checks', [])
    att, _, perr, pwarn = tpl.packs(d, T) if not ref else ([], [], [], [])
    E += perr; W += pwarn
    known += [x['name'] for x in att]
    fallback = {x['id']: x for x in T.get('decisions', [])}
    for x in d.get('routine_run', []):
        if x not in known: W.append(f'routine_run: "{x}" is not a routine check for this kind of task; the page will not count it')
    items = d.get('must_work', [])
    if items and all(it.get('proof') for it in items):   # the page claims the work is done
        S = stamps.status(path, d, known)   # a stamp from the script wins over a name the agent typed in routine_run
        owed = [x if S[x]['state'] == 'not run' else f"{x} (ran on v{S[x]['v']}, page is v{S[x]['cur']})" for x in known
                if S[x]['state'] == 'behind' or (S[x]['state'] == 'not run' and (x not in d.get('routine_run', []) or os.path.exists(stamps.side(path or ''))))]   # once a plan uses stamps, a typed name no longer counts
        if owed: E.append('done without its routine checks: ' + '; '.join(owed) + '. Run each and stamp it with check.py (or carry an older result with a why), or remove it for this task in kind_changes.without and say why')
    if items and not any(it.get('proof') for it in items):   # still a plan: the page itself is shown for review, so its own checks are owed
        S = stamps.status(path, d, T.get('plan_routine', []))
        owed = [f"{n} (not run)" if s['state'] == 'not run' else f"{n} (ran on v{s['v']}, page is v{s['cur']}, {s['behind']} behind)" for n, s in S.items() if s['state'] in ('not run', 'behind')]
        if owed: E.append('plan without its checks: ' + '; '.join(owed) + '. Run each (render --draft for a reader) and stamp it with check.py, or carry an older result: check.py data.json "<check>" --carry mechanical|unrelated "why"')
    for i, it in enumerate(items):
        p = f'must_work.{i}'
        if not it.get('text'): E.append(f'{p}: no text')
        if not it.get('quote') and not it.get('why'): E.append(f"{p}: needs quote (the user's words) or why (your reason for adding it)")
        if it.get('quote') and it.get('why'): W.append(f'{p}: has both quote and why; the page shows it as requested by the user')
        if not it.get('proof') and not it.get('proof_plan'): E.append(f'{p}: needs proof_plan before work, or proof after')
        if len(it.get('text', '')) > 80: W.append(f'{p}: headline is long ({len(it["text"])} characters, 80 reads well); move the rest to detail')
        if len(it.get('detail', '')) > 240: W.append(f'{p}: detail is long ({len(it["detail"])} characters, 240 reads well)')
        built = BUILT.findall(it.get('text', '') + ' ' + it.get('detail', ''))
        if built: W.append(f"{p}: reads like how it is built ({', '.join(sorted(set(w.lower() for w in built)))}); say what the user sees or can do")
        view(it.get('proof', {}).get('view'), p + '.proof.view', E, W)
    done = [bool(it.get('proof')) for it in items]
    for sec in ('beyond', 'out_of_scope'):
        for i, x in enumerate(d.get(sec, [])):
            if not x.get('why'): E.append(f'{sec}.{i}: no why')
            if sec == 'beyond' and all(done) and done and not x.get('proof'): E.append(f'beyond.{i}: done, but no proof')
            view(x.get('proof', {}).get('view'), f'{sec}.{i}.proof.view', E, W)
    valid = {'plan'} | {f'sections.{i}' for i in range(len(d.get('sections', [])))} | {f'{s}.{i}' for s in ('must_work', 'beyond', 'out_of_scope') for i in range(len(d.get(s, [])))}
    seen = set()
    for i, n in enumerate(d.get('notes', [])):
        p = f"notes.{i}"
        if not n.get('id'): E.append(f'{p}: no id')
        elif n['id'] in seen or n['id'] == 'gate': E.append(f"{p}: id {n['id']} is taken")
        seen.add(n.get('id'))
        for a in n.get('anchor') or ['']:
            if a not in valid: E.append(f"{p}: anchor {a or '(none)'} is not on the page")
        if n.get('reason') not in REASONS: E.append(f"{p}: reason must be one of {', '.join(REASONS)}")
        o = n.get('options', [])
        if not o: E.append(f'{p}: no options')
        if not n.get('detail'): E.append(f'{p}: no detail; a question needs the context to decide it')
        dc = n.get('decision')
        if dc:
            if dc not in fallback: E.append(f"{p}: decision {dc} is not one this kind of task lists")
            else:
                if n.get('ask', '').rstrip('?').strip().lower() == fallback[dc]['decision'].lower(): W.append(f'{p}: the question is the template line word for word; ask it about this task')
                if o and o[0] != fallback[dc]['fallback'] and not n.get('pick_why'): W.append(f"{p}: the suggestion differs from the usual answer ({fallback[dc]['fallback']}); say why in pick_why")
        if len(o) > 3: W.append(f'{p}: {len(o)} options; two or three read well')
        if len(n.get('ask', '')) > 110: W.append(f"{p}: the question is long ({len(n['ask'])} characters, 110 reads well)")
        if not n.get('ask', '').rstrip().endswith('?'): W.append(f'{p}: ask should be a question')
        if any(len(x) > 40 for x in o): W.append(f'{p}: an option is longer than 40 characters; it becomes a button')
        view(n.get('view'), p + '.view', E, W)
    return E, W

def view(v, p, E, W):
    if not v: return
    if not v.get('label'): E.append(f'{p}: no label')
    h = v.get('html', '')
    if re.search(r'<\s*(script|iframe|style|link|object|embed)\b', h, re.I) or re.search(r'\son\w+\s*=', h, re.I) or 'javascript:' in h.lower():
        E.append(f'{p}: scripts, frames, style tags and event handlers are not allowed in a view')
    if any(not s.startswith('data:image/') for s in re.findall(r'<img[^>]*\ssrc="([^"]*)"', h)) or (h.count('<img') != len(re.findall(r'<img[^>]*\ssrc="', h))):
        E.append(f'{p}: an image must be embedded (src="data:image/..."); the page cannot load files from elsewhere')
    if len(h) > 400_000: W.append(f'{p}: the view is {len(h)//1024} KB; a smaller image loads faster')
    odd = sorted({t.lower() for t in re.findall(r'<\s*([a-zA-Z][\w-]*)', h)} - ALLOWED)
    if odd: W.append(f"{p}: uses {', '.join(odd)}; the page may not style it")
    if 'height' not in v: W.append(f'{p}: no height; say how much space it needs')
    if re.search(r'#[0-9a-fA-F]{3,6}\b|rgb\(', h): W.append(f'{p}: fixed colours will not follow dark mode; use var(--fill), var(--tint), var(--line), var(--sec)')

if __name__ == '__main__':
    E, W = lint(json.load(open(sys.argv[1])), sys.argv[1])
    for e in E: print('error  ', e)
    for w in W: print('warning', w)
    print(f'{len(E)} errors, {len(W)} warnings')
    sys.exit(1 if E else 0)
