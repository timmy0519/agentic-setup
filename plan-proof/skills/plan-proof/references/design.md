## Plan & Proof: design

A page the agent shows twice: once as a plan before work starts, once with proof when it says the work is done. The person reviews it on any HTML host that lets them leave comments on the page. This file covers what must hold when you adapt it: 9 points to keep and 1 suggested extension. The rest is yours to change. Paths are relative to `skills/plan-proof/engine/`.

Each point gives the user story it serves, what to keep, and what you may change. "Why" says what agents did before the point existed. Those failures are why each point is here and not left to the agent's own judgement.

### 1. Two human gates; triage rules instead of mid-work questions

- **Story:** As the person who asked, I decide twice: Go on the plan, Accept on the result. Nobody interrupts me in between.
- **Keep:** Only two gates, one decider at each. The page draws the gate itself ("Start the work?" → Go; "Accept?" → Accept). Going ahead on the plan also agrees to the kind's triage rules. Fix what this change made worse when the fix is easy and the direction holds; list the rest with a why. Whatever turns up during the work goes into those groups, not into a question.
- **May change:** The wording of the triage rules for each kind of task (a write-up might say "a claim this draft got wrong" instead of "something this change made worse").
- **Why:** Agents carried a "stop and ask" rule for anything they found mid-work.

### 2. Data in, layout ours

- **Story:** As the reviewer, every plan looks the same, so I know where to look.
- **Keep:** The agent fills a small data file that follows `schema.json`. The page draws every label, count and status itself. The agent never writes the page.
- **May change:** The look (`page.html`) and the host. Free-form content goes in a `view` slot on a note or proof (HTML, folded by default; lint rejects scripts, frames and event handlers in it). It is not a reason to widen the schema.
- **Why:** Left alone, agents write a whole new page each time, and drift in what it shows.

### 3. Comments for the person, notes for the agent

- **Story:** I talk the way the host already lets me (comments). The agent asks in a note placed where the question applies, and I answer with one tap plus an optional note.
- **Keep:** The host's comments are the person's channel. Each agent question is its own note, anchored to the item it is about, with 1 to 3 options and the agent's pick first. Answering needs no submit step.
- **May change:** Where answers are stored and how the agent collects them. That depends on your host (see Left to you).
- **Why:** Agents proposed buttons and read marks, then flattened their questions into plain comments that nobody could find again.

### 4. Every question says why it needs you

- **Story:** When I am asked something, I know why only I can answer it.
- **Keep:** Ask only when the agent cannot find the answer, the answer changes the work, and a wrong guess is costly. Otherwise assume, and list the assumption under "Assumed, not asked". Each question carries a reason from a fixed list (`schema.json` → `reason`).
- **May change:** The reason list.
- **Why:** Agents asked things they could have looked up, and the gates gave no reason.

### 5. Three to five requirements, each with its proof

- **Story:** I read a handful of lines that decide whether I get what I asked for, and each says how I will see it working.
- **Keep:** A line is there only if the person asked for it, or getting it wrong changes what they get and no test or review would catch it. Each line carries the person's words (`quote`) or the agent's reason (`why`), and a `proof_plan` before work or a `proof` after.
- **May change:** The 3–5 count is a guide; the lint does not count lines.
- **Why:** Agents listed 10 to 13 lines at equal weight, written from the build side.

### 6. Three groups, with fixed triage

- **Story:** At acceptance I see what I asked for, what else was touched, and what was left alone, each with why.
- **Keep:** What must work, Beyond the ticket, and Out of scope. Something the task made worse is fixed if that is easy and the direction holds. Anything it did not make worse is listed with a why. A fix repeated in many places is one line that says how many places.
- **May change:** The group headings shown on the page, to your team's terms (in `page.html`). Keep the data keys (`must_work`, `beyond`, `out_of_scope`), which the schema and lint check.
- **Why:** Agents tiered requirements and treated "out of scope" as a blanket default.

### 7. A template per kind of task

- **Story:** I never repeat what every task of this kind needs. The plan starts from it, and I can change it for one task.
- **Keep:** `kinds/base.json` plus one file per kind, merged. A kind holds its standing lines, its recurring decisions with a default answer (the agent words each one for the task at hand), its triage rules and its routine checks. Rule packs (named sets of checks kept elsewhere) are suggested by the kind and load only when attached. A plan attaches each suggested pack or says why not.
- **May change:** Everything in the kind files. Add kinds freely. A new kind needs only a new file; set `PLAN_PROOF_KINDS` to a folder of your own to keep them outside the plugin (it replaces `kinds/`, so copy `base.json` there too).
- **Kind file** (`kinds/<id>.json`, the file name is the id the plan names in `kind`; example: `kinds/code-change.json`):
  - `name`: shown on the page.
  - `comes_with`: standing lines (plain strings) every task of this kind meets. Not requirements, and not counted in the 3–5.
  - `decisions`: `[{id, decision, fallback}]`. The agent asks only when the task leaves it open and a wrong guess costs; otherwise it uses `fallback` and lists it under Assumed.
  - `beyond`, `out_of_scope`: triage rules, `[{when, then}]`.
  - `routine`, `plan_routine`: check names (plain strings) for each stage. Any name works: the agent runs the check (by hand, a script, a helper agent) and stamps it under that name with `check.py`.
  - `packs`: `[{id, name, when, where}]`. `where` is `skill:<name>` or a file path; a relative path is read from `engine/`, so packs kept beside your own kinds need an absolute or `~/` path.
  - `page_url` (optional): link to the published kind page, shown on each plan of this kind.
  - `drop`: exact text of base lines this kind does not use: a `comes_with` or `routine` string, or a triage rule's `when`. To replace base's triage rules, drop their `when` and add your own. `drop` does not reach `decisions`, `packs` or `plan_routine`.
  - Merge with base: lists add to base (on a pack id both define, base wins). `plan_routine` replaces base's when the kind sets it. `drop` removes matching base lines. No separate check for kind files: `kindpage.py <id>` writes the merged result (`kind-<id>.json`, in the current folder; it reads `PLAN_PROOF_KINDS` when set), and `render.py` on that file, or `lint.py` on a sample plan of this kind, reports what is wrong.
- **Why:** Agents stored fixed questions with fixed answers, and loaded every rule up front.

### 8. Checks per stage, stamped by a script

- **Story:** When a stage is called ready, I can see at a glance which of its checks ran, and on which version.
- **Keep:** The plan and done stages each have routine checks (`plan_routine`, `routine`; each is a check name, run by the agent or a helper agent). A stage is ready only when each check is current or its skip is named with a why. `check.py` stamps each check with the version it ran on (a fingerprint of the data file, so this works for any output the data describes), and the page shows how far behind each one is. The agent only says which checks ran, or why an older result still holds (`--carry mechanical "why"` for a wording or layout change; `--carry unrelated "why"` for a change outside what the check covers). A check the person asked for is a requirement, not a routine check.
- **May change:** Which checks each stage carries.
- **Why:** Agents reported done after 3 of 6 checks, and showed a plan before running its own checks.

### 9. Soft gate; nothing on the page without a job

- **Story:** Mistakes are caught before I see the page, and nothing on it is there just to be read.
- **Keep:** Lint errors block the page by default. The agent may bypass with a stated why, which is logged and shown on the page (`render.py --bypass "why"`). A fresh agent cold-reads the page before it is shown (`agents/cold-reader.md`). Information-only items stay out of the questions.
- **May change:** The lint rules and the cold-read list.
- **Why:** The script once refused everything, and agents queued information-only items as questions.

### 10. Suggested: a private index of plans

- **Story:** I find any plan quickly, and my team sees only the ones I choose.
- **Build if useful (not shipped):** One index page, grouped by feature or ticket and by stage (Plan, Working, Review, Accepted), with filter and search. Older or accepted plans are hidden by default. The index is private; the person picks which plans the team sees.
- **Why:** A team defaults to one shared list of everything, which buries active work and adds noise for everyone.

### Left to you

- **Visual style.** The page keeps it plain: few text styles, at most one label per card.
- **Answer storage.** `page.html` keeps picks in the browser (`localStorage`). On claude.ai, when the page is published with the `db` capability, it also writes them to the page's database (`window.claude.use('db')`, collection `answers`), where the agent reads them; without that capability the write fails silently. Other hosts are not detected, so the picks stay in the person's browser until you wire them: replace `save()` in `page.html` with your host's store, or have the person say they are done and read the host's comments.
