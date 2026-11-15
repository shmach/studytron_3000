---
name: ldd
description: >
  Generate and manage structured, multi-session study courses on any topic,
  in any language. Three kinds: a general course; a PROJECT course built from
  a project spec or plan, so the learner studies the technology while building
  the real product ("learning driven development"); and short MINI-COURSES on one
  topic of a project (e.g. "authentication for my FastAPI API"). Creates a
  curriculum skeleton first, then lessons and exercises on demand in later
  sessions, tracking progress, correcting exercises and reinforcing weak
  topics. Use whenever the user wants to learn something in a structured way:
  "create a course", "generate a lesson", "give me exercises", "correct my
  exercise", "I don't know <framework>, here is my spec", "teach me X for this
  project", or asks about study progress, even without the word "course".
license: MIT
---

# LDD — Learning Driven Development

A skill for building personal study courses that persist across sessions.
The core idea: **never generate a whole course at once**. First build a
curriculum skeleton, then generate lessons and exercises on demand, always
reading the stored state first so every session knows what was already taught.

The skill is agent-agnostic. It only assumes the agent can read and write
files. If it cannot (no file tools), use **manual mode**: produce each file's
full content in the chat, say which path it belongs to, and ask the user to
save it and paste it back when needed in a later session.

## Storage model

All state lives in Markdown files managed through a **storage adapter**.
Read `references/storage-adapters.md` before any read/write operation to
resolve where files live. The default adapter is `local` (any folder, for
example a notes vault). A `remote` adapter (hosted API) is reserved for the
future; the workflows below are storage-agnostic on purpose: they say *what*
to read and write, the adapter says *where and how*.

Layout (paths relative to the configured courses root):

```
<courses_root>/
  config.yaml                  <- global defaults (see assets/config-template.yaml)
  concept-index.md             <- what the learner already learned (see references/concept-index.md)
  <course-slug>/
    config.yaml                <- optional per-course overrides
    00-curriculum.md           <- skeleton + progress state (single source of truth)
    lessons/
      <topic-id>-<slug>.md
    exercises/
      <topic-id>-<slug>.md             <- exercise sets
      <topic-id>-attempt-<n>.md        <- user attempts + corrections
    mini/                              <- mini-courses attached to this project course
      <mini-slug>/                     <- same layout as a course (00-curriculum.md, lessons/, exercises/)
```

A mini-course may also stand alone at `<courses_root>/<mini-slug>/` when the
user has no project course; in that case set `parent` to empty.

## Course kinds

Every `00-curriculum.md` declares `type` in its front matter (missing means
`course`, so older courses keep working unchanged):

| `type`    | Source of the content        | Typical size                  |
|-----------|------------------------------|-------------------------------|
| `course`  | A subject named by the user  | per `depth` (see curriculum-format.md) |
| `project` | A project spec/plan          | one module per spec area      |
| `mini`    | One topic of a project       | 1 module, 2–4 topics          |

`project` and `mini` courses follow `references/project-mode.md` in addition
to the common rules below. Read it before workflows 6–8.

## Deciding what the user wants

Map the request to one of eight workflows:

1. **New course** — "I want to learn X", "create a course about X"
2. **Generate a lesson** — "next lesson", "generate the lesson for topic 2.3"
3. **Generate exercises** — "give me exercises on <topic>"
4. **Correct an attempt** — the user submits answers or code for previously generated exercises
5. **Progress / review** — "how am I doing?", "what should I review?"
6. **New project course** — "here is my spec, I don't know <technology>, teach me while I build it"
7. **New mini-course** — "I need to implement <topic> in my project and don't know how"
8. **Sync with spec** — the project spec changed and the course must follow

For workflows 2–5 and 8, ALWAYS start by reading `00-curriculum.md` of the
course in question. If the user doesn't name the course and more than one
exists, list the available courses and ask. Never guess course state from
conversation memory: the files are the source of truth (the user may have
edited them by hand between sessions; that is supported and expected).

## Workflow 1 — New course

1. Read the global `config.yaml` (create it from `assets/config-template.yaml`
   if missing, asking the user only for the storage root).
2. If `language` is empty in the config, ask which language lessons should be
   written in and save the answer to the config. Never assume a language.
3. Ask only what's essential and not already known: target depth
   (`quick` | `standard` | `deep`), the user's starting level, and any specific
   goal. One short round of questions, max.
4. Generate `00-curriculum.md` following `references/curriculum-format.md`
   exactly: modules → topics → subtopics, each subtopic described in 2–3 lines
   (enough for a future session to know the intended scope, not the content
   itself), each topic carrying its state block.
5. Show the user a compact outline and where it was saved. Do not generate
   any lesson yet unless asked.

## Workflow 2 — Generate a lesson

1. Read `00-curriculum.md`. Identify the target topic: the one the user named,
   or the first topic with `status: pending` if they said "next".
2. Read the lesson files of the 2–3 most recently completed topics, plus any
   attempt files that mention weak points. This keeps terminology, examples
   and difficulty consistent between sessions.
3. **Reinforcement check**: scan the curriculum for topics with
   `status: review` or non-empty `weak_points`. If any exist, open the lesson
   with a short "Quick review" section (a few paragraphs max) addressing those
   specific weak points, referencing — not repeating — the earlier material.
4. Check `concept-index.md` for `solid` and `practiced` concepts before
   teaching (for every course kind). For `project` and `mini` courses, also read
   the topic's `spec_refs` in the project spec (see project-mode.md).
5. Generate the lesson following `references/lesson-format.md`. Write it to
   `lessons/`, then update the topic's state block in `00-curriculum.md`
   (`status: in_progress`, check the checkboxes the lesson covered, set
   `last_reviewed`). Add the taught concepts to `concept-index.md`
   (only when `project.index_concepts` is true, see Style rules).
6. Close by offering exercises for the topic.

## Workflow 3 — Generate exercises

Read the curriculum and the topic's lesson file first, then follow
`references/exercises-format.md`. Difficulty must be calibrated against the
user's attempt history for earlier topics (see the progression rules in that
reference). In `project` and `mini` courses the exercises are tasks on the
user's own project (see project-mode.md). Save to `exercises/` and point the
user to the file.

## Workflow 4 — Correct an attempt

Follow the correction section of `references/exercises-format.md`. In short:
grade each answer with specific feedback, save an attempt record, and update
the topic's state block — `perceived_difficulty`, `weak_points`, and set
`status: review` when the result warrants it. End with a one-paragraph
summary of where the user struggled and what the next lesson will reinforce.
When the attempt is code in the user's project, review the actual files if the
agent can read them; otherwise ask the user to paste the relevant parts.

## Workflow 5 — Progress / review

Read `00-curriculum.md` and summarize: completed vs pending topics, topics
flagged for review, recurring weak points across attempts, and a suggested
next step. Keep it short and actionable: this is a status check, not a report.
For a project course, also show which spec areas are covered and which are
still untouched. Across a whole courses root, `concept-index.md` gives the
overall picture.

## Workflows 6, 7 and 8 — Project-based learning

Follow `references/project-mode.md` step by step. Before writing any file in
these workflows, resolve `language` exactly as Workflow 1 step 2 does.

6. **New project course**: read the spec, extract what the technology must
   teach, build a skeleton whose modules mirror the spec areas and whose
   order follows the project's real dependencies.
7. **New mini-course**: short diagnostic, check the concept index for
   prerequisites, generate a 1-module skeleton about the one topic, grounded
   in the user's actual project code and spec.
8. **Sync with spec**: re-read the spec, flag affected topics, never delete
   progress.

## Style rules (all generated content)

- Concept index: read and write `concept-index.md` only when
  `project.index_concepts` is true (the default). When it is false, skip every
  index read and write, including diagnostics and the `concepts` field of state
  blocks.
- Output language, pedagogical tone and depth come from `config.yaml`
  (per-course overrides win over global). Respect them in every file.
- Code samples: variable names and comments in English regardless of the
  output language, unless configured otherwise.
- Lessons teach one topic well rather than several topics shallowly. When a
  topic turns out too large for one lesson, split it into subtopic lessons and
  note the split in the curriculum rather than compressing the content.
- The skill teaches; it does not do the user's project for them. In `project`
  and `mini` courses, never write or edit the user's project code unless they
  explicitly ask (see the hint ladder in project-mode.md).
- Everything written to storage must be valid, plain Markdown that renders
  well in common note apps (checkboxes, YAML front matter, standard headings).
  No HTML, no proprietary syntax.
