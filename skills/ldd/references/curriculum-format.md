# Curriculum format (`00-curriculum.md`)

The curriculum is the single source of truth for course structure AND progress.
It must stay readable as a plain note (the user will open and edit it by hand,
for example in Obsidian) while carrying enough structured state for tooling to
parse it.

## File structure

```markdown
---
course: "Java for Backend Development"
slug: "java-backend"
type: course             # course | project | mini  (missing = course)
created: 2026-08-29
depth: standard          # quick | standard | deep
level: beginner          # user's starting level
goal: "Learn Java to build backend services"
language: en             # output language for lessons/exercises
---

# Java for Backend Development

> One-paragraph course overview: what the user will be able to do at the end.

## Module 1 — <Module name>

Short paragraph (1–2 lines) on what this module covers and why it comes first.

### 1.1 <Topic name>

```topic-meta
id: "1.1"
status: pending          # pending | in_progress | completed | review
perceived_difficulty:    # empty | easy | ok | hard (set after attempts)
weak_points: []          # short strings, e.g. ["checked exceptions"]
last_reviewed:           # ISO date, set when lesson generated or reviewed
```

- [ ] **1.1.1 <Subtopic name>** — 2–3 lines describing the intended scope:
  what will be explained, which examples/skills the learner should get out
  of it. Scope description only, never the content itself.
- [ ] **1.1.2 <Subtopic name>** — ...

### 1.2 <Topic name>
...
```

## Project and mini-course additions

Courses with `type: project` or `type: mini` add the optional fields below.
Their meaning and workflows are in `project-mode.md`.

Front matter:

```yaml
type: project            # project | mini
parent: ""               # mini only: slug of the project course (empty if standalone)
project:
  name: "Orders API"
  stack: ["nestjs", "typescript"]
  learner_knows: []
  learner_unknown: []
  versions: {nestjs: "10.x"}   # technology versions lessons must target
  root: ""               # optional path of the project repository
  spec_paths: ["docs/spec.md"]
  spec_synced: 2026-11-15
```

Extra optional fields inside a topic's `topic-meta` block:

```yaml
spec_refs: ["3.2"]       # spec sections this topic serves ([] if removed from the spec)
concepts: ["dependency-injection", "providers"]   # names as in concept-index.md
checkpoint: "POST /orders returns 201 and persists the order"
spec_stale: false        # true when the spec changed and the scope needs review
guidance: guided         # guided | scaffolded | independent; set when the lesson is generated
```

Project courses may end with an unchecked, state-less appendix
`## Beyond the spec` for concepts the spec does not use. A module that is only
outlined carries the line `> Outline only: expand before generating lessons.`

## Rules

- **Three levels, always**: module → topic → subtopic. Lessons are generated
  per *topic* (covering its subtopics); checkboxes live at *subtopic* level so
  partial progress is visible.
- Subtopic descriptions: 2–3 lines. Less than that gives future sessions too
  little guidance; more starts to become the lesson itself.
- Number of modules/topics scales with `depth` (for `type: course`):
  - `quick`: 3–4 modules, 2–3 topics each
  - `standard`: 5–7 modules, 3–4 topics each
  - `deep`: 8+ modules, 4–5 topics each, including advanced/ecosystem modules
- `type: project` modules mirror the spec's areas and follow its build order;
  `type: mini` is always one module with 2–4 topics.
- Order topics by prerequisite chains, not by theme. When a topic depends on
  something unusual, note it in the topic paragraph ("builds on 2.3").
- The `topic-meta` fenced block must be valid YAML. Tooling (and the future
  remote adapter) parses these blocks, so keep the field names exactly as
  shown. The optional project fields may be omitted in plain courses, and
  unknown fields must be preserved when editing.
- When updating state, edit ONLY the relevant `topic-meta` block and checkbox —
  never regenerate the whole file, which would destroy the user's manual edits.

## Status semantics

Status tracks the **learner's** progress, not what has been generated.

- `pending`: not started (default, including "no lesson generated yet").
  Never `in_progress` without an existing lesson file.
- `in_progress`: the lesson was generated and the learner is studying it. Set
  when the lesson is written.
- `completed`: the learner finished the topic. Set only after the learner
  confirms (or edits the file by hand); at that moment also tick the topic's
  subtopic checkboxes.
- `review`: the learner wants to revisit it, or attempts revealed gaps; the
  next lesson opens with a reinforcement section.
