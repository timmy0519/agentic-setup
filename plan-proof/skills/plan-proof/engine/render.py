#!/usr/bin/env python3
"""Turn a Plan & Proof data file into the page. Refuses data with lint errors.
usage: render.py data.json [out.html]          writes <data>.html beside the data
       render.py --draft data.json            writes <data>.draft.html even when routine checks are owed,
                                              so the checks that read the page (cold read) can run
       render.py data.json --bypass "why"     renders despite lint errors. Soft gate: the errors and the why
                                              are logged beside the data and shown on the page under Assumed"""
import json, os, sys, datetime
from lint import lint
import stamps
from tpl import load as load_tpl, packs as pack_state
HERE = os.path.dirname(os.path.abspath(__file__))

def render(path, out=None, draft=False, bypass=None):
    d = json.load(open(path)); raw = json.load(open(path))   # raw: what the agent wrote; versions and stamps come from it, not from lines the page adds
    E, W = lint(d, path)
    if draft:
        owed = [e for e in E if e.startswith(('done without its routine checks', 'plan without its checks'))]
        E = [e for e in E if e not in owed]; W += ['draft: ' + e for e in owed]
    for e in E: print('error  ', e)
    for w in W: print('warning', w)
    if E and bypass is not None:
        if len(bypass) < 20: sys.exit('--bypass needs a why of 20 characters or more; the user reads it on the page')
        st = stamps.load(path); st.setdefault('bypass', []).append({'at': datetime.datetime.now().isoformat(timespec='minutes'), 'errors': E, 'why': bypass})
        json.dump(st, open(stamps.side(path), 'w'), indent=1)
        d['assumed'] = d.get('assumed', []) + [f"Shown with {len(E)} lint error{'s' if len(E) > 1 else ''} bypassed: {bypass}"]
        E = []
    if E: sys.exit(f'{len(E)} errors: not rendered (fix them, or --bypass "why" to show it anyway, logged)')
    tpl = {} if d.get('sections') else load_tpl(d['kind'])
    ch = d.get('kind_changes', {})   # this task only: the template is a starting point, the plan decides
    if tpl and ch:
        gone = set(ch.get('without', []))
        tpl['without'] = [x for x in ch.get('without', []) if x in [c['text'] for c in tpl['comes_with']] + tpl['routine']]
        tpl['comes_with'] = [c for c in tpl['comes_with'] if c['text'] not in gone] + [{'text': x, 'from': 'task'} for x in ch.get('also', [])]
        tpl['routine'] = [x for x in tpl['routine'] if x not in gone] + ch.get('also_checks', [])
    if tpl:
        att, nn, _, _ = pack_state(d, tpl)
        tpl['routine'] = tpl['routine'] + [x['name'] for x in att]
        tpl['pack_where'] = {x['name']: (x.get('why') or x.get('when', '')).rstrip('.') + ' · kept at ' + x['where'] for x in att}
        if nn: d['assumed'] = d.get('assumed', []) + [f"Rule pack “{x['name']}” left out ({('usual when: ' + x['when'][0].lower() + x['when'][1:].rstrip('.')) if x['when'] else 'suggested for this kind of task'}). Here: {x['why']}" for x in nn]   # the user gates this: it sits with what the agent settled itself
    if tpl:   # the script stamps the version; the page shows each check against it
        tpl['version'] = stamps.record(path, raw)
        tpl['stamps'] = stamps.status(path, raw, tpl.get('plan_routine', []) + tpl.get('routine', []))
    js = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c')
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
    html = open(os.path.join(HERE, 'page.html')).read().replace('__TITLE__', esc(d['title'])).replace('__DATA__', js(d)).replace('__TPL__', js(tpl))
    out = out or os.path.splitext(path)[0] + ('.draft.html' if draft else '.html')
    open(out, 'w').write(html)
    print(f'{out}  ({len(html)//1024} KB, {len(W)} warnings)')
    return out

if __name__ == '__main__':
    a, by = sys.argv[1:], None
    if '--bypass' in a: i = a.index('--bypass'); by = a[i + 1] if i + 1 < len(a) else ''; a = a[:i] + a[i + 2:]
    a = [x for x in a if x != '--draft']
    render(*a[:2], draft='--draft' in sys.argv, bypass=by)
