# Workflow: new course (`type: course`)

1. Read the global `config.yaml` (create it from `assets/config-template.yaml`
   if missing, asking the user only for the storage root).
2. If `language` is empty, ask which language lessons are written in and save
   the answer. Never assume a language.
3. Ask only what is essential and not already known: depth
   (`quick` | `standard` | `deep`), starting level, any specific goal. One
   short round, at most. If the config has `defaults.learner_profile`, use it
   instead of asking about background.
4. Write `00-curriculum.md` following `references/curriculum-format.md`
   exactly: modules → topics → subtopics, each subtopic described in 2–3 lines
   (enough for a future session to know the intended scope, not the content),
   each topic with its `topic-meta` block (`status: pending`).
5. Create the empty `lessons/` and `exercises/` folders.
6. Show a compact outline and where it was saved. Do not generate lessons
   unless asked.
