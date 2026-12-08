# Workflow: new project course (`type: project`)

Rules and the `project` block are in `references/project-mode.md`. Resolve
`language` as in `workflows/new-course.md` step 2 before writing any file.

1. **Find the spec.** Use the path the learner gave, or ask once. Read it
   completely. If readable, also read the project manifest (for example
   `package.json`, `pyproject.toml`, `Cargo.toml`) to confirm stack and
   versions, and record them in `project.versions`.
2. **Diagnostic (max 5 short questions).** What does the learner already know
   of the language, the framework and the related concepts the spec uses?
   Skip anything `solid` in `concept-index.md`. Save the answers in
   `learner_knows` / `learner_unknown`. They drive the guidance level of every
   later lesson.
3. **Build the learning map.** For each spec area (feature, component or
   milestone), list the technology concepts it requires. Mark each concept
   *needed now*, *needed later* or *not needed by the spec*.
4. **Order the modules by the project's build order.** If the spec has a
   development plan or milestones, follow its sequence. Otherwise use
   dependency order: foundation → data → core features → cross-cutting concerns
   (auth, validation, errors, logging) → testing → delivery. Add a short
   "Orientation" module first only if the learner is new to the ecosystem
   (tooling, project skeleton, how to run things).
5. **Write `00-curriculum.md`** following `references/curriculum-format.md`
   with `type: project`. Every topic carries `spec_refs`, `concepts` (names
   reused from the concept index) and a `checkpoint`. Subtopic descriptions
   name the project artifact ("implement the orders module from spec 3.2").
6. **Scope control for large specs.** Detail the first two modules fully. List
   later modules with topic names only and put this line under the module
   heading: `> Outline only: expand before generating lessons.` Expand a module
   when the learner reaches it.
7. **Beyond the spec.** End with an optional unchecked appendix of framework
   concepts the spec does not use, with no state blocks.
8. Show a compact outline and where it was saved. Recommend the first topic.
   Do not generate lessons unless asked.
