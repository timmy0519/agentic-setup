---
name: plan-proof
description: Show a task as a Plan & Proof page. The plan goes up for Go before work starts; the same page carries proof for Accept when work is done. Use when a non-trivial task needs the person's sign-off: "show me the plan", "plan this first", "make a plan page", "prove it's done", "ready for review". Not for a one-line answer, a quick fix the person already specified, or a design system or slide deck.
---

## Plan & Proof

Read `references/design.md` first. It holds the 9 points this SOP serves, plus 1 suggested extension. Below, `ENGINE` stands for this skill's `engine/` folder; write its real path. Group names on the page map to data keys: What must work = `must_work`, Beyond the ticket = `beyond`, Out of scope = `out_of_scope`. A `view` is a folded slot of HTML on a note or proof.

### 1. Plan

1. Pick the kind: a file in `ENGINE/kinds/`, or in `$PLAN_PROOF_KINDS` when set (it replaces `kinds/`). No kind fits → copy the closest and adapt it, or use `base`.
2. Write the data file (one per task, kept with the work, not in the plugin), following `schema.json`:
   - `goal`: what the person gets, in their terms.
   - `must_work`: 3–5 lines. Each has `quote` (their words) or `why`, and a `proof_plan`.
   - `notes`: only questions that pass the bar in design.md §4. Anchor each one, give it a `reason`, 1–3 options, agent's pick first.
   - `assumed`: everything settled without asking.
   - `packs` / `packs_not_needed`: every pack the kind suggests, attached or with a why.
   - A recurring decision from the kind (`decisions`) that this task leaves open and that passes §4 → a note with `decision: <id>`, worded for this task. Otherwise use its `fallback` and add it to `assumed`.
3. `python3 ENGINE/lint.py data.json` until the only error left is "plan without its checks" (step 4 clears it).
4. Plan checks: `python3 ENGINE/render.py --draft data.json`, then run each check the kind lists in `plan_routine` (base: these two).
   - **Cold read:** give the draft page, and nothing else, to the `cold-reader` agent.
   - **Fact check:** a separate agent checks every claim on the page against its source (code, docs, the person's words) and reports what is wrong.
   - Fix what they find. Then stamp: `python3 ENGINE/check.py data.json "Cold read" "Fact check"`.
5. `python3 ENGINE/render.py data.json` writes `data.html` beside the data file. Publish it on your HTML host and give the person the link. The page ends with the gate "Start the work?". Stop until the person says they are done reviewing; then read their comments and note picks (design.md, Left to you). Go on the gate starts the work; any other answer or comment is applied to the plan and the plan is shown again.

### 2. Work

- Apply the kind's triage rules, with no questions mid-work (design.md §1, §6).
- Something this change made worse, easy to fix, direction holds → fix it, add to `beyond` with a why.
- Anything else found → `out_of_scope` with a why.

### 3. Proof

1. Fill `proof` on every `must_work` line (and on each `beyond` line). Proof shows it working: output, a diff, or a screenshot in a `view` (embed images as `src="data:image/png;base64,..."`). Saying so is not proof.
2. Run each `routine` check plus each attached pack, then stamp them: `python3 ENGINE/check.py data.json "<check>" ...`. Any later edit to the data makes a new version: `python3 ENGINE/check.py data.json` lists each check as current or behind. Re-run a check that is behind, or carry its older result with a why: `--carry mechanical "why"` when only wording or layout changed, `--carry unrelated "why"` when the change is outside what the check covers.
3. Render and republish. The page now reads Review and ends with "Accept?". Stop until the person answers, as in step 1.5.

### Rules

- Lint errors block the render. Bypass only with `--bypass "why"`; the why is logged beside the data and shown on the page.
- Page-specific content goes in a `view` slot. Do not change the engine for one page.
- Reading the person's answers: from the host's comments and wherever your host stores note picks (design.md, Left to you).
- A new kind: add `kinds/<name>.json`, run `python3 ENGINE/kindpage.py <name>` (writes `kind-<name>.json` in the current folder), then `python3 ENGINE/render.py kind-<name>.json` and show the person that page.
- Self-test after changing `page.html`: `python3 ENGINE/test.py data.draft.html` (needs Chrome; set `CHROME` to its path).
