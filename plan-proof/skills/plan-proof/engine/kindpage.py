#!/usr/bin/env python3
"""Write the page for one kind of task from its template file, so the user can read, check and correct it.
usage: kindpage.py <kind>   (kindpage.py base for what every task comes with)"""
import json, os, sys
import tpl
HERE = os.path.dirname(os.path.abspath(__file__))

def page(kind):
    b = tpl.read('base') or {}
    k = tpl.read(kind) or {}
    is_base = kind == 'base'
    name = 'every task' if is_base else 'a ' + k.get('name', kind)
    rows = lambda xs: [{'text': r['when'], 'sub': r['then']} for r in xs]
    dec = lambda xs: [{'text': d['decision'], 'sub': 'Otherwise: ' + d['fallback']} for d in xs]
    S = []
    def add(head, sub, items):
        if items: S.append({'head': head, 'sub': sub, 'items': items})
    drop = set(k.get('drop', []))
    if not is_base:
        add('Comes with · this kind only', 'Not repeated by you on any task of this kind.', k.get('comes_with', []))
        add('Yours to decide', 'The agent asks when the task leaves it open and a wrong guess would cost you. Otherwise it goes with the answer shown, and says so on the plan.', dec(k.get('decisions', [])))
        add('When something turns up · this kind only', 'Handled this way without stopping to ask.', rows(k.get('beyond', []) + k.get('out_of_scope', [])))
        add('Routine checks · this kind only', 'Shown on each plan as one line you can open.', k.get('routine', []))
    pk = lambda xs: [{'text': x['name'], 'sub': 'When: ' + x['when'] + ' · Kept at: ' + x['where']} for x in xs]
    add('Rule packs it may add' + ('' if is_base else ' · this kind only'), 'Sets of checks kept elsewhere. The agent attaches each one that applies, or says on the plan why not, where you can object.', pk(k.get('packs', []) if not is_base else b.get('packs', [])))
    tag = '' if is_base else ' · from every task'
    add('Comes with' + tag, 'Not repeated by you on any task.', [x for x in b.get('comes_with', []) if x not in drop])
    add('Questions' + tag, 'None by default.', b.get('questions', []))
    add('When something turns up' + tag, 'Handled this way without stopping to ask.', rows([r for r in b.get('beyond', []) + b.get('out_of_scope', []) if r['when'] not in drop]))
    add('Routine checks' + tag, 'Shown on each plan as one line you can open.', [x for x in b.get('routine', []) if x not in drop])
    if drop: add('Dropped from every task for this kind', 'Every other task has these; this kind does not use them.', sorted(drop))
    d = {'id': 'kind-' + kind,
         'title': 'What ' + name + ' comes with',
         'goal': 'Every plan' + ('' if is_base else ' of this kind') + ' starts from this page, so none of it needs saying again. To change a line, comment on it here or tell the agent; the change applies to every later task' + ('' if is_base else ' of this kind') + '.',
         'kind': 'kind-page', 'sections': S}
    out = os.path.join(os.getcwd(), 'kind-' + kind + '.json')
    json.dump(d, open(out, 'w'), ensure_ascii=False, indent=1)
    return out

if __name__ == '__main__':
    print(page(sys.argv[1]))
