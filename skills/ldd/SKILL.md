---
name: ldd
description: >
  Generate and manage structured, multi-session study courses on any topic,
  in any language. Three kinds: a general course; a PROJECT course built from
  a project spec or plan, so the learner studies the technology while building
  the real product ("learning driven development"); and short MINI-COURSES on
  one topic of a project (for example authentication for a FastAPI API).
  Creates a curriculum skeleton first, then lessons and exercises on demand in
  later sessions, tracking progress, correcting exercises and reinforcing weak
  topics. Use whenever the user wants to learn something in a structured way:
  "create a course", "generate a lesson", "give me exercises", "correct my
  exercise", "I don't know this framework, here is my spec", "teach me X for
  this project", or asks about study progress, even without the word "course".
license: MIT
---

# LDD — Learning Driven Development

A skill for building personal study courses that persist across sessions.
The core idea: **never generate a whole course at once**. First build a
curriculum skeleton, then generate lessons and exercises on demand, always
reading the stored state first so every session knows what was already taught.

The skill is agent-agnostic. It only assumes the agent can read and write
files. Without file tools, use **manual mode**: print each file's full content
in the chat, name the path it belongs to, and ask the user to save it and
paste it back in later sessions.

## How this skill is organized

This file holds the rules that always apply and a router. Read only the
workflow file for the request at hand, plus the references it names. Do not
load everything up front.

## Storage model

All state is Markdown, resolved through a **storage adapter** (read
`references/storage-adapters.md` before any read or write). Layout, relative
to the courses root:

```
<courses_root>/
  config.yaml                  <- global defaults (assets/config-template.yaml)
  concept-index.md             <- what the learner already learned
  <course-slug>/
    config.yaml                <- optional per-course overrides
    00-curriculum.md           <- skeleton + progress (single source of truth)
    lessons/<topic-id>-<slug>.md
    exercises/<topic-id>-<slug>.md            <- exercise sets
    exercises/<topic-id>-attempt-<n>.md       <- attempts + corrections
    mini/<mini-slug>/          <- mini-courses of this project (same layout)
```

A mini-course may stand alone at `<courses_root>/<mini-slug>/` (`parent` empty).
`type` in the curriculum front matter is `course` (default), `project` or `mini`.

## Router

| Request | Read |
|---|---|
| New course ("I want to learn X") | `workflows/new-course.md`, `references/curriculum-format.md` |
| Lesson ("next lesson", "lesson 2.3") | `workflows/lesson.md`, `references/lesson-format.md`, `references/teaching-principles.md`, `references/lesson-checklist.md` (+ `references/project-mode.md` for project and mini) |
| Exercises | `workflows/exercises.md`, `references/exercises-format.md` (+ `project-mode.md`) |
| Correct an attempt | `workflows/correction.md`, `references/exercises-format.md` (+ `project-mode.md`) |
| Progress / review | `workflows/progress.md` |
| New project course ("here is my spec, teach me while I build") | `workflows/project-course.md`, `references/project-mode.md`, `references/curriculum-format.md` |
| New mini-course ("I need X in my project") | `workflows/mini-course.md`, `references/project-mode.md` |
| Spec changed | `workflows/spec-sync.md`, `references/project-mode.md` |

If the user does not name the course and more than one exists, list them and ask.

## Rules that always apply

1. **Files are the truth.** For every workflow except new-course and
   new-project-course, read the course's `00-curriculum.md` first. Never infer
   state from conversation memory: the user edits files by hand between
   sessions, and that is supported.
2. **Edit surgically.** Change only the relevant `topic-meta` block, checkbox
   or index row. Never regenerate `00-curriculum.md` or `concept-index.md`.
3. **Resolve the language.** Output language, tone and depth come from
   `config.yaml` (course overrides win). If `language` is empty, ask once and
   save the answer. Never assume a language.
4. **Teach to the learner's level.** Every project/mini lesson has a guidance
   level (`guided`, `scaffolded`, `independent`) chosen by
   `references/teaching-principles.md`. New technology means `guided`: the
   learner gets complete, placed code and every step, not hints.
5. **Every code block is placed.** Each fenced block carries a label saying
   which file it belongs to and what to do with it, where to run it, or that
   it is read-only (rules in `references/teaching-principles.md`). The learner
   must never have to guess where code goes.
6. **No open decisions.** When the lesson meets a choice, pick a default, give
   the reason in one line and say what to change if it does not fit.
7. **Verify, or say it is unverified.** Facts about a technology (versions,
   APIs, config keys) come from the project files or the official docs, not
   memory. What could not be checked goes in a "Verify before you apply" box.
8. **Check before saving.** Run `references/lesson-checklist.md` on every
   lesson and exercise file; if a shell is available, also run
   `python3 scripts/validate.py lesson <file>`.
9. **The agent does not edit the learner's project** unless asked. The lesson
   shows the code and where it goes; the learner applies it.
10. **Plain Markdown only**: YAML front matter, checkboxes, standard headings.
    No HTML, no proprietary syntax. Code identifiers and comments are in
    English unless configured otherwise.
11. **Concept index** is read and written only when `project.index_concepts`
    is true (default). When false, skip every index read and write.
12. **Lessons teach one topic well.** If a topic is too large for one lesson,
    split it into per-subtopic lessons and record the split in the curriculum
    instead of compressing.

## Self-check

`python3 scripts/validate.py skill <skill-dir>` checks this skill's own
structure. `validate.py course <course-dir>` and `validate.py lesson <file>`
check generated courses and lessons.
