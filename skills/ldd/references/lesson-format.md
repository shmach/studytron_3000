# Lesson format (`lessons/<topic-id>-<slug>.md`)

A lesson covers ONE topic from the curriculum, working through its subtopics in
order. Target length: enough to teach the topic at the configured depth,
typically 800–2000 words for `standard` (code excluded); mini-courses
(`depth: quick`) can be shorter. Never pad; never compress because of length
(split the topic instead, see `SKILL.md`). Teaching rules are in
`teaching-principles.md`; run `lesson-checklist.md` before saving.

Section headings and the bold labels below are fixed structure keys (tools
parse them) and stay in English. Everything else is written in the course
language.

## Structure

```markdown
---
course: "java-backend"
topic: "2.3"
title: "Exception handling"        # in the course output language
generated: 2026-08-29
covers: ["2.3.1", "2.3.2"]
guidance: guided                   # project/mini only: guided | scaffolded | independent
spec_refs: ["3.2"]                 # project/mini only
concepts: ["checked-exceptions"]   # same names as concept-index.md
---

# 2.3 — <Topic title>

## Quick review            <- ONLY when the reinforcement check found weak points
A few paragraphs on the specific weak_points flagged earlier, referencing the
earlier lesson file by name without re-teaching it.

## Where we are
2–3 sentences linking the previous topic to this one and to the course goal.
Assume the reader may be coming back after days away.

## In your project         <- ONLY project/mini courses
Which spec section this serves, then the table of files this lesson touches:

| # | File | Action | Step |
|---|------|--------|------|
| 1 | `src/app/orders.py` | create | 2 |
| 2 | `src/app/main.py` | add after `app = FastAPI()` | 3 |

Plus one line on the build checkpoint the learner will reach.

## <Subtopic 1 title>
The concept: why, then how. Illustrations are labelled `Read only`.

## <Subtopic 2 title>
...

## Project steps           <- project/mini courses; required for guided/scaffolded
### Step 1 — <short goal>
One to three lines: what this step achieves and why it comes now.

**File:** `path/from/project/root` · **Action:** create
(code block)

**Verify:** the command to run, in which directory, and what should appear.

### Step 2 — ...

## Build checkpoint        <- ONLY project/mini courses
The observable outcome that proves the topic is done in the project (an
endpoint that responds, a test that passes, a screen that renders).

## Verify before you apply <- ONLY when something could not be confirmed
Each unconfirmed item: what it is, the doc page/section that settles it, and
what to change if it differs.

## Key takeaways
3–6 concrete, testable bullets.

## What's next
One line: the next topic and why it follows.
```

## By guidance level

- `guided`: "Project steps" contains the full code of every file in "Files
  touched". The subtopic sections explain; the steps apply.
- `scaffolded`: steps give structure with `TODO` markers and the exact file
  and action; the explanation above them supplies what is needed to fill the
  blanks. Provide the solution only if `full_solutions` allows and the learner
  asks.
- `independent`: replace "Project steps" with a short goal-and-criteria
  description; no code to apply (illustrations stay `Read only`).
- General courses (`type: course`) have no "In your project", "Project steps"
  or "Build checkpoint". Their code blocks still carry labels (practice
  snippets use `Run in` / `File` inside a practice folder named in the lesson).

## Language-learning and non-code courses

"Code blocks" become example dialogues and vocabulary tables, "Verify"
becomes a self-test the learner can do, and takeaways become phrases to
retain.
