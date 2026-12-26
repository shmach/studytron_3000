# Project mode (`type: project` and `type: mini`)

Learning driven development: the learner studies a technology by building a
real project. The project spec is the syllabus; the product is the exercise
ground. Two shapes exist:

- `type: project`: a full course derived from a project spec or plan
  (`workflows/project-course.md`).
- `type: mini`: a short course on ONE topic of a project, started when the
  learner hits a concrete problem (`workflows/mini-course.md`).

Both reuse the course layout, the state blocks and the lesson, exercises,
correction and progress workflows. This file adds what is specific to projects.

## Principles

1. **The project decides the order**, not a generic syllabus. Teach each
   concept just before the project needs it.
2. **Use the learner's own names**: entities, routes, modules and file names
   from the spec and the code. Generic toy examples are a last resort.
3. **Lessons instruct, exercises test.** In lessons the guidance level
   (`teaching-principles.md`) decides how much code the learner receives; for
   new technology that is the complete code, placed. The hint ladder below
   governs exercises, where the learner builds on their own. In both cases the
   agent does not edit the project's files unless the learner asks.
4. **Every topic ends in an observable project outcome** (the build
   checkpoint): an endpoint that responds, a test that passes, a screen that
   renders.
5. **Don't teach the whole framework.** Teach what the spec needs. Everything
   else goes to the optional "Beyond the spec" appendix.

## The `project` block (course front matter)

```yaml
type: project            # project | mini
parent: ""               # mini only: slug of the project course (empty if standalone)
project:
  name: "Orders API"
  stack: ["nestjs", "typescript", "postgresql"]
  versions: {nestjs: "10.x", node: "22"}   # from the manifest or docs; lessons use these
  learner_knows: ["typescript", "rest-basics"]    # from the diagnostic
  learner_unknown: ["nestjs"]
  root: ""               # optional: path of the project repository, if readable
  spec_paths: ["docs/spec.md"]    # relative to project.root, or absolute
  spec_synced: 2026-11-15         # date of the last spec read or sync
```

If the agent cannot read the repository, ask the learner to paste the spec (or
the relevant part) and the files a lesson will change, and leave `root` empty.
Keep `spec_paths` anyway, as documentation.

## Hint ladder (exercises)

When the learner is stuck on an exercise, go up one level at a time and only
as far as needed:

1. **Nudge**: a question pointing at the right concept or documentation section.
2. **Hint**: name the API, pattern or file to use, without showing code.
3. **Skeleton**: signatures and structure with the key parts left blank.
4. **Full solution**: only if the learner explicitly asks (and `full_solutions`
   in the config is not `never`). Explain every line, then give a small
   follow-up exercise to make the learner reproduce the idea.

Record the highest level used in the attempt file (`help_level`). It is a
signal for difficulty calibration, not a score penalty.

## Exercises in project mode

Exercises are **task cards on the learner's own project**:

- **Goal**: what must exist when done.
- **Spec ref**: the spec section it implements.
- **Acceptance criteria**: observable checks (a request and its expected
  response, a test that must pass, a behaviour to demonstrate).
- **Constraints**: what to use, and what not to use yet.
- **Where**: the exact files or modules involved.
- **Stretch** (optional): a harder variation.

Warm-up items may be questions about the learner's own code ("why does this
route return 401 here?"). Challenge items extend a finished feature. After a
`guided` lesson, Core cards are variations of what the steps built (a new
field, a new route), not new technology.

## Correction in project mode

- If the agent can read the repository, read the files the learner changed.
  Run tests or the application only when the learner agrees and the
  environment allows it. Otherwise ask the learner to paste the relevant code
  and the output of their checks.
- Review against the acceptance criteria first, then idiomatic use of the
  technology, then robustness or security issues relevant to the topic. Report
  at most three improvements; prefer the ones that teach a concept.
- Show the smallest snippet that fixes a problem. Do not rewrite the
  learner's code.
- Write `weak_points` as concrete, teachable gaps, as in `exercises-format.md`.

## Boundaries

- Do not change the spec. If it is wrong or incomplete for the topic, say so,
  suggest the change, and run `workflows/spec-sync.md` after the learner
  updates it.
- Do not edit the learner's project files as part of a lesson. The lesson
  shows the code and where it goes; the learner applies it.
