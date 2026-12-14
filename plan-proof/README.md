# plan-proof

An agent shows its work twice on one page: as a **plan**, for Go before work starts, and with **proof**, for Accept when done. Nothing is asked in between; each kind of task carries triage rules for what turns up.

- **Start here:** [`skills/plan-proof/references/design.md`](skills/plan-proof/references/design.md). It covers the 9 points to keep when you adapt this (plus 1 suggested extension), each with the user story it serves and what you may change.
- **SOP:** [`skills/plan-proof/SKILL.md`](skills/plan-proof/SKILL.md).

## Install

```
/plugin marketplace add timmy0519/agentic-setup
/plugin install plan-proof@agentic-setup
```

On Claude Code 2.1.275 or later, one step also works: `/plugin install plan-proof --marketplace timmy0519/agentic-setup`.

On an internal git host: copy this `plan-proof/` folder into your own plugin repo or `.claude/` folder; nothing in it points outside itself.

## What's inside

| Path (under `skills/plan-proof/`) | Job |
|------|-----|
| `engine/schema.json` | What the agent fills in |
| `engine/lint.py` | Errors block the page, warnings don't; `--bypass "why"` on render is logged |
| `engine/render.py` | Data file → `<data>.html`, one self-contained page drawn from `engine/page.html`; works on any HTML host |
| `engine/check.py`, `stamps.py` | Stamp routine checks with the content version they ran on |
| `engine/kinds/` | `base.json` plus one file per kind of task (sample: `code-change.json`) |
| `engine/packs/` | Example rule pack, loaded only when a plan attaches it |
| `engine/kindpage.py` | Writes `kind-<id>.json` for one kind; render it for a readable page to review |
| `engine/test.py` | Drives a rendered page in headless Chrome (phone and desktop width) |
| `../../agents/cold-reader.md` | The fresh reader for the Cold read check |

## Try it

```
cd skills/plan-proof/engine
python3 render.py --draft examples/sample-plan.json   # --draft: the sample's plan checks have not run
open examples/sample-plan.draft.html
```

Python 3, standard library only. Words used here: a **kind** is a type of task with its own template; a **rule pack** is a named set of checks a plan can attach; the **cold read** is a check by a reader who has not seen the task.

Answers: the page keeps the person's picks in the browser, and on claude.ai also in the page's database. On any other host, wire `save()` in `page.html` to your host's store (design.md, Left to you).
