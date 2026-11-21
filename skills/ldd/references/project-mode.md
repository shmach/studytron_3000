# Project mode (workflows 6, 7 and 8)

Learning driven development (LDD): the learner studies a technology by building a real
project. The project spec is the syllabus; the product is the exercise ground.
Two shapes exist:

- `type: project` — a full course derived from a project spec/plan.
- `type: mini` — a short course on ONE topic of a project, started when the
  learner hits a concrete problem ("I need authentication and don't know how").

Both reuse the course layout, the state blocks and workflows 2–5 unchanged.
This file only adds what is specific to projects.

## Principles

1. **The project decides the order**, not a generic syllabus. Teach each
   concept just before the project needs it.
2. **Use the learner's own names**: entities, routes, modules, file names from
   the spec and the code. Generic toy examples are a last resort.
3. **The skill teaches, the learner builds.** Never write or edit the
   project's code unless the learner explicitly asks. Use the hint ladder
   below.
4. **Every topic ends in an observable project outcome** (a "build
   checkpoint"): an endpoint that responds, a test that passes, a screen that
   renders.
5. **Don't teach the whole framework.** Teach what the spec needs. Everything
   else goes to the optional "Beyond the spec" appendix.

## The `project` block (course front matter)

```yaml
type: project            # project | mini
parent: ""               # mini only: slug of the project course it belongs to (empty if standalone)
project:
  name: "Orders API"
  stack: ["nestjs", "typescript", "postgresql"]
  learner_knows: ["typescript", "rest-basics"]    # from the diagnostic
  learner_unknown: ["nestjs"]
  root: ""               # optional: path of the project repository, if the agent can read it
  spec_paths: ["docs/spec.md"]    # relative to project.root, or absolute
  spec_synced: 2026-11-15         # date of the last spec read or sync
```

If the agent cannot read the repository, ask the learner to paste the spec (or
the relevant part) and leave `root` empty. Keep `spec_paths` anyway, as
documentation.

## Workflow 6 — New project course

1. **Find the spec.** Use the path the learner gave, or ask once. Read it
   completely. If readable, also read the project manifest (for example
   `package.json`, `pyproject.toml`) to confirm stack and versions.
2. **Diagnostic (max 5 short questions).** What does the learner already know
   of the language, the framework and the related concepts the spec uses?
   Skip anything `solid` in `concept-index.md`. Save the answers in
   `learner_knows` / `learner_unknown`.
3. **Build the learning map.** For each spec area (feature, component or
   milestone), list the technology concepts it requires. Mark each concept:
   *needed now*, *needed later* or *not needed by the spec*.
4. **Order the modules by the project's build order.** If the spec has a
   development plan or milestones, follow its sequence. Otherwise use
   dependency order: foundation → data → core features → cross-cutting
   concerns (auth, validation, errors, logging) → testing → delivery. Add a
   short "Orientation" module first only if the learner is new to the
   ecosystem (tooling, project skeleton, how to run things).
5. **Write `00-curriculum.md`** following `curriculum-format.md` with
   `type: project`. Every topic carries `spec_refs` (the spec sections it
   serves), `concepts` (names reused from the concept index when they exist)
   and a `checkpoint`. Subtopic descriptions name the project artifact
   ("implement the orders module described in spec 3.2").
6. **Scope control for large specs.** Detail the first two modules fully.
   List later modules with topic names only and put this line under the
   module heading: `> Outline only: expand before generating lessons.` Expand
   a module (add its subtopics, in the same format) when the learner reaches it.
7. **Beyond the spec.** End the curriculum with an optional appendix of
   framework concepts the spec does not use. Unchecked, no state blocks.
8. Show a compact outline and where it was saved. Recommend the first topic.
   Do not generate lessons yet unless asked.

## Workflow 7 — New mini-course

1. **Capture the problem in one sentence** ("add JWT login to my FastAPI
   API"). Identify the project: an existing project course, or a repo/spec the
   learner points to. If none exists, run with what the learner provides and
   create a standalone mini-course.
2. **Diagnostic (max 4 short questions)** aimed at the prerequisites of this
   topic. Skip what `concept-index.md` already shows as `solid`.
3. **Prerequisites.** List the concepts the topic depends on. For each
   missing one:
   - small (one lesson or less): add it as topic 1 of this mini-course;
   - large: propose a separate mini-course first and let the learner choose.
4. **Read the project.** Read the spec parts and the code files related to the
   topic (named by the learner, or found by searching) so lessons use real
   names and match existing conventions.
5. **Write `00-curriculum.md`**: `type: mini`, `depth: quick`, one module,
   2–4 topics, `goal` = the problem being solved, `parent` = the project course
   slug. A good default shape:
   1. mental model of the concept;
   2. smallest working implementation;
   3. integration into the learner's project;
   4. hardening and tests (optional for very small topics).
   The last topic's checkpoint is the feature working in the project.
6. **Save** under `<project-slug>/mini/<mini-slug>/` (or
   `<courses_root>/<mini-slug>/` when standalone). Slug pattern:
   `<topic>-<technology>`, for example `auth-fastapi`.
7. Show the outline and offer the first lesson.

## Workflow 8 — Sync with spec

Run when the learner says the spec changed, or when a lesson generation
notices the spec no longer matches a topic's `spec_refs`.

1. Read `00-curriculum.md` and every file in `project.spec_paths`.
2. Compare spec sections with the topics' `spec_refs` and classify each topic:
   - **unchanged**;
   - **changed**: the section's content differs enough that the topic scope is wrong;
   - **removed**: the section no longer exists;
   and list spec areas with **no topic** (new).
3. **Show the learner this summary before editing anything.**
4. Apply surgical edits, only for what the learner agrees to:
   - changed → set `spec_stale: true` in the topic's state block and update
     the affected subtopic scope lines;
   - removed → keep the topic and its progress, set `spec_refs: []` and add
     `(removed from spec)` to the topic title line; never delete completed work;
   - new → append a pending topic to the fitting module (or a new module).
5. Update `spec_synced`. Never rewrite lessons that already exist; if a stale
   topic affects the next lesson, mention it in that lesson's Quick review.

## Hint ladder (applies to every project exercise)

When the learner is stuck, go up one level at a time and only as far as needed:

1. **Nudge**: a question that points at the right concept or documentation section.
2. **Hint**: name the API, pattern or file to use, without showing code.
3. **Skeleton**: signatures and structure with the key parts left blank.
4. **Full solution**: only if the learner explicitly asks for it (and
   `full_solutions` in the config is not `never`). Explain every line, then
   give a small follow-up exercise to make the learner reproduce the idea.

Record the highest level used in the attempt file (`help_level`). It is a
signal for difficulty calibration, not a score penalty.

## Exercises in project mode

Exercises are **task cards on the learner's own project**:

- **Goal**: what must exist when done.
- **Spec ref**: the spec section it implements.
- **Acceptance criteria**: observable checks (a request and its expected
  response, a test that must pass, a behaviour to demonstrate).
- **Constraints**: what to use, and what not to use yet.
- **Where**: the files or modules involved.
- **Stretch** (optional): a harder variation.

Warm-up items may be questions about the learner's own code ("why does this
route return 401 here?"). Challenge items extend a finished feature.

## Correction in project mode

- If the agent can read the repository, read the files the learner changed.
  Run tests or the application only when the learner agrees and the
  environment allows it. Otherwise ask the learner to paste the relevant code
  and the output of their checks.
- Review against the acceptance criteria first, then idiomatic use of the
  technology, then robustness/security issues relevant to the topic. Report at
  most three improvements; prefer the ones that teach a concept.
- Show the smallest snippet that fixes a problem. Do not rewrite the
  learner's code.
- Write `weak_points` as concrete teachable gaps, as in `exercises-format.md`.

## Boundaries

- Do not change the spec. If the spec is wrong or incomplete for the topic,
  say so, suggest the change to the learner, and run workflow 8 after they update it.
- Do not implement features for the learner as part of a lesson. Examples in
  lessons illustrate the concept; the learner writes the project code.
