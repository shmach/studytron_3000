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

Project and mini-courses use your own spec and code as the teaching material,
end every topic in an observable checkpoint, and follow a hint ladder (nudge →
hint → skeleton → full solution only on request) so you write the code
yourself. A `concept-index.md` remembers what you already learned, so later
courses skip it.

## Installation

The skill is a folder with a `SKILL.md` file (name and description in the YAML
front matter) plus `references/` and `assets/`.

- **Agents that load skills from a folder**: copy the `ldd` folder
  into that agent's skills directory.
- **Agents without skill support**: paste the contents of `SKILL.md` into the
  agent's custom instructions or system prompt, and keep the `references/` and
  `assets/` folders where the agent can read them.
- **No file access at all**: the skill has a manual mode. The agent prints each
  file and you save it yourself.

## First run

1. Choose a folder for your courses (a notes vault, a documents folder, or a
   folder inside a project such as `docs/learning`).
2. Copy `assets/config-template.yaml` to `<that folder>/config.yaml`, set
   `storage.root`, and optionally `defaults.language`. If the language is
   empty, the agent asks on first use.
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

- `SKILL.md`: the workflows and style rules
- `references/curriculum-format.md`: curriculum and progress format
- `references/lesson-format.md`, `references/exercises-format.md`: lessons, exercises, correction
- `references/project-mode.md`: project courses, mini-courses, spec sync, hint ladder
- `references/concept-index.md`: the cross-course concept index
- `references/storage-adapters.md`: where files live (`local`; `remote` is planned)
- `assets/config-template.yaml`: configuration template

## Compatibility with earlier courses

Courses created before project mode keep working: a missing `type` means
`course`, and the new fields are optional.

## License

Add a license file before publishing (for example MIT or Apache-2.0).

## License

MIT. See [LICENSE](LICENSE).
