# Teaching principles

Rules for how lessons teach. They exist because a lesson that is correct but
leaves the learner guessing ("where does this code go?", "is this mine to
type?", "which option should I pick?") has failed.

## 1. Guidance level

Every lesson in a `project` or `mini` course has one level, written in the
lesson front matter (`guidance:`) and in the topic's `topic-meta`.

| Level | The lesson gives | Use when |
|---|---|---|
| `guided` | Complete code for every file it touches, in the order to apply it, with a check after each step. The learner types or pastes it and learns by reading and running it. | The topic's technology or concepts are new to the learner |
| `scaffolded` | Structure and signatures with the key parts left as `TODO`, plus the concept needed to fill them in. | The learner has seen the concepts but not applied them |
| `independent` | The goal and acceptance criteria only; help follows the hint ladder (`project-mode.md`). | The learner already knows the technology |

**Choosing the level (`project.guidance: auto`, the default).** For each
concept of the topic:

- listed in `learner_unknown`, or missing from `concept-index.md` and not in
  `learner_knows` → `guided`;
- level `taught` or `shaky` in the index → `scaffolded`;
- level `practiced` or `solid`, or listed in `learner_knows` → `independent`.

Use the lowest level among the topic's main concepts. If `project.guidance` is
set to a fixed level in the config, use that instead. In a `guided` lesson the
learner still builds the project: the agent supplies the instructions, the
learner applies them. The exercises that follow are where the hint ladder
applies.

## 2. Every code block is placed

Put one label line directly above every fenced block. The four forms:

```
**File:** `path/from/project/root` · **Action:** create
**File:** `path/from/project/root` · **Action:** replace whole file
**File:** `path/from/project/root` · **Action:** add after `anchor text`
**File:** `path/from/project/root` · **Action:** replace `old text` with this
**Run in:** `directory`            <- for shell commands (say which directory)
**Expected output:**               <- for output the learner should see
**Read only:**                     <- illustration, not to be typed or saved
```

- `File` paths are relative to the project root (or the practice project,
  below). `anchor text` and `old text` must be quoted from the real file, so
  read it first. Never describe a position as "somewhere in the file".
- **Practice code** (a throwaway program that teaches a concept without
  touching the product) lives in its own project. The lesson's first step
  creates it (`**Run in:** ...` with the exact command) and says in one line:
  "practice project, it does not go into <project name>". Practice files use
  `File` labels with the practice project's paths.
- Commands that need a project (`cargo add`, `npm install`) always say in which
  directory to run. A snippet that cannot run where the learner is at that
  point is `Read only`, with a sentence saying why it is not runnable yet.
- Show each piece of code **once**. If code is explained piece by piece, the
  pieces are `Read only` and the full file appears once, labelled, at the
  end of the step. Never present the same function twice in different forms.

## 3. Examples serve the concept

- Each example demonstrates the concept named in the sentence right before it,
  and uses only concepts already taught or taught in the same lesson. If it
  needs something unexplained, say so in one line or change the example.
- In project and mini courses use the project's real entities, routes, models
  and file names. An invented toy (`CourseSummary`, `Foo`, `User`) is a last
  resort; if you use one, say what real thing it stands for.
- Prefer one running example across the lesson over several unrelated ones.

## 4. No open decisions

When a choice appears (library, file layout, option A or B), pick a default,
give the reason in one line, and say what to change if it turns out wrong.
Phrases like "up to you", "check the docs before writing this" or "depending
on your setup" are forbidden unless followed by the concrete default. The
exception is a decision that belongs to the learner by definition (naming
their own product); say so explicitly.

## 5. Facts are verified

Anything version-dependent (API names, config keys, CLI flags, defaults) is
checked against the project files or the official docs for the pinned version
(`project.versions`). Cite docs by name and section; include a URL only if you
are sure it is right. What you could not check goes in the lesson's "Verify
before you apply" box, listing the exact item and where to confirm it, instead
of being stated as fact.

## 6. Pace and order

- Explain the *why* before the *how*; analogies are fine when the config allows.
- Teach a concept before the step that uses it, never after.
- Steps are small: each ends with a check the learner can run, so an error is
  caught one step after it happens, not at the end of the lesson.
- Reuse vocabulary and examples from earlier lessons of the course.
- A lesson must stand alone as reading material: no follow-up questions inside
  the file (those belong in chat).

## 7. The clarity test

Before saving, read the lesson as the learner on a day when nothing is fresh.
For every step ask: do I know which file, which action, in which directory,
what I should see afterwards, and why? If any answer needs a guess, fix the
lesson.
