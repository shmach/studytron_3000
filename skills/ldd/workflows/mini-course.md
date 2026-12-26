# Workflow: new mini-course (`type: mini`)

Rules and the `project` block are in `references/project-mode.md`. Resolve
`language` as in `workflows/new-course.md` step 2 before writing any file.

1. **Capture the problem in one sentence** ("add JWT login to my FastAPI
   API"). Identify the project: an existing project course, or a repo/spec the
   learner points to. If none exists, work with what the learner provides and
   create a standalone mini-course.
2. **Diagnostic (max 4 short questions)** aimed at this topic's prerequisites.
   Skip what `concept-index.md` shows as `solid`.
3. **Prerequisites.** List the concepts the topic depends on. For each missing
   one: if small (one lesson or less) add it as topic 1 of this mini-course;
   if large, propose a separate mini-course first and let the learner choose.
4. **Read the project.** Read the spec parts and the code files related to the
   topic (named by the learner, or found by searching), so lessons use real
   names and match existing conventions. Confirm stack versions from the
   manifest and record them in `project.versions`.
5. **Write `00-curriculum.md`**: `type: mini`, `depth: quick`, one module, 2–4
   topics, `goal` = the problem being solved, `parent` = the project course
   slug. Default shape:
   1. mental model of the concept;
   2. smallest working implementation;
   3. integration into the learner's project;
   4. hardening and tests (optional for very small topics).
   The last topic's checkpoint is the feature working in the project.
6. **Save** under `<project-slug>/mini/<mini-slug>/` (or
   `<courses_root>/<mini-slug>/` when standalone). Slug pattern
   `<topic>-<technology>`, for example `auth-fastapi`.
7. Show the outline and offer the first lesson.
