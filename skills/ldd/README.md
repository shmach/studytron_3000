# ldd

An agent skill that builds personal study courses which persist across
sessions. It never generates a whole course at once: it first writes a
curriculum skeleton, then produces lessons and exercises on demand, corrects
your attempts, and reinforces your weak points in later lessons. Everything is
stored as plain Markdown files you own and can edit by hand.

## Three kinds of course

| Kind      | Use it when                                                        | Example request |
|-----------|--------------------------------------------------------------------|-----------------|
| `course`  | You want to learn a subject from scratch                           | "Create a course on algorithms" |
| `project` | You have a project spec and want to learn the technology by building it | "Here is my API spec in `docs/spec.md`. I don't know NestJS, teach me while I build it" |
| `mini`    | You hit one concrete problem in a project                          | "I need authentication in my FastAPI project, make me a mini-course" |

Project and mini-courses use your own spec and code as the teaching material
and end every topic in an observable checkpoint. A `concept-index.md`
remembers what you already learned, so later courses skip it.

## How lessons adapt to you

Each project lesson has a **guidance level**, chosen per topic from what you
told the skill you know:

- `guided`: new technology. The lesson gives complete code for every file it
  touches, says exactly which file and what to do with it, and ends each step
  with a check you can run.
- `scaffolded`: you have seen the concepts. Structure with blanks to fill.
- `independent`: you know the technology. Goal and acceptance criteria, with a
  hint ladder (nudge, hint, skeleton, solution on request) for exercises.

Every code block in a lesson is labelled with where it goes (`File` + `Action`),
where to run it (`Run in`), what to expect (`Expected output`) or that it is
`Read only`. Details in `references/teaching-principles.md`.

## Installation

The skill is a folder with `SKILL.md` (name and description in the YAML front
matter) plus `workflows/`, `references/`, `scripts/` and `assets/`.

- **Agents that load skills from a folder**: copy the `ldd` folder into that
  agent's skills directory.
- **Agents without skill support**: paste `SKILL.md` into the agent's custom
  instructions and keep the rest of the folder where the agent can read it. A
  short `AGENTS.md` at the courses root that points to the skill folder works
  well.
- **No file access at all**: the skill has a manual mode. The agent prints each
  file and you save it yourself.

## First run

1. Choose a folder for your courses (a notes vault, a documents folder, or a
   folder inside a project such as `docs/learning`).
2. Copy `assets/config-template.yaml` to `<that folder>/config.yaml`, set
   `storage.root`, and optionally `defaults.language` and
   `defaults.learner_profile`. If the language is empty, the agent asks.
3. Ask for a course, a project course or a mini-course as in the table above.

## What gets written

```
<courses_root>/
  config.yaml
  concept-index.md
  <course-slug>/
    00-curriculum.md        skeleton + progress (source of truth, safe to edit by hand)
    lessons/
    exercises/
    mini/<mini-slug>/       mini-courses attached to a project course
```

## Files in this skill

- `SKILL.md`: always-on rules and the router to the workflows
- `workflows/`: one file per workflow (new course, lesson, exercises, correction,
  progress, project course, mini-course, spec sync)
- `references/teaching-principles.md`: guidance levels, code placement labels, example rules
- `references/lesson-checklist.md`: the check run before saving any lesson
- `references/lesson-format.md`, `exercises-format.md`, `curriculum-format.md`: file formats
- `references/project-mode.md`: project block, hint ladder, task cards, boundaries
- `references/concept-index.md`, `storage-adapters.md`: cross-course index and storage
- `scripts/validate.py`: checks the skill, a course, or one lesson (needs Python 3; PyYAML is optional)
- `assets/config-template.yaml`: configuration template

## Validation

```
python3 scripts/validate.py skill  <path-to-ldd>
python3 scripts/validate.py course <courses_root>/<course-slug>
python3 scripts/validate.py lesson <courses_root>/<course-slug>/lessons/<file>.md
```

`lesson` and `course` flag unlabelled code blocks, missing verification steps,
missing sections and inconsistent state.

## Compatibility with earlier courses

Courses created before project mode keep working: a missing `type` means
`course`, and the newer fields are optional. Lessons written before the code
placement labels existed will not pass `validate.py lesson`; that only affects
the checker, not the course.

## License

MIT. See [LICENSE](LICENSE).
