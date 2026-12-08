# Workflow: generate a lesson

Follow these steps in order. For `project` and `mini` courses also read
`references/project-mode.md`.

1. **Read `00-curriculum.md`** of the course. Note `type`, `language`,
   `project.*` and every topic's `topic-meta`.
2. **Close the lesson left open.** For each topic other than the target with
   `status: in_progress`, ask the learner one question per topic:
   - finished → `status: completed` and tick that topic's subtopic checkboxes;
   - wants to revisit → `status: review`;
   - still studying → keep `in_progress`.
   Never guess the answer. With no answer, ask again before writing anything.
3. **Pick the target topic**: the one the learner named, or the first topic
   with `status: pending` for "next".
4. **Read context.**
   - The lessons of the 2–3 most recently completed topics, and attempt files
     that mention weak points (keeps vocabulary, examples and difficulty
     consistent).
   - `concept-index.md` (if enabled): do not re-teach `solid` or `practiced`
     concepts, link to the earlier lesson; open with a Quick review for
     `shaky` ones.
   - Project and mini courses: the spec sections in the topic's `spec_refs`
     **and the real project files the topic will touch** (`project.root`).
     Quote real names, paths and existing code. If the files cannot be read,
     ask the learner to paste the ones the steps will change; do not invent
     their content.
5. **Reinforcement check.** If any topic has `status: review` or non-empty
   `weak_points`, open the lesson with a short "Quick review" (a few
   paragraphs) on those exact points, referencing, not repeating, the earlier
   lesson.
6. **Choose the guidance level** (`guided`, `scaffolded`, `independent`) with
   `references/teaching-principles.md`. Record it in the lesson front matter.
7. **Fact-check the technology.** Confirm versions from the project manifest
   and the behaviour of every API, config key and command you will use against
   the official documentation (use a web or docs tool if available). Record
   versions in `project.versions` when missing. Put anything you could not
   confirm in the lesson's "Verify before you apply" box.
8. **Plan before writing** (project and mini): list the files the topic
   creates or changes, in the order the learner will touch them. This becomes
   the "Files touched" table and the numbered "Project steps".
9. **Write the lesson** to `lessons/<topic-id>-<slug>.md` following
   `references/lesson-format.md`.
10. **Check it.** Walk `references/lesson-checklist.md` line by line and fix
    what fails. If a shell is available run
    `python3 scripts/validate.py lesson <file>` and fix every error.
11. **Update state.** In the topic's `topic-meta`: `status: in_progress`,
    `last_reviewed` = today, `guidance` = the level used. Leave the subtopic
    checkboxes unticked (they are ticked at step 2 of a later session, when
    the learner confirms). Add the lesson's concepts to `concept-index.md` as
    `taught` (if enabled).
12. **Close** by offering the exercises for the topic.

If the topic is too large for one lesson, split it into one lesson per
subtopic (`<topic-id>-<n>-<slug>.md`) and add a note under the topic in the
curriculum listing which lessons exist.

## Unattended runs

When the prompt says there is no human (for example a non-interactive CLI
run): never ask questions; use defaults; leave `in_progress` topics as they
are; never set `completed` or `review` on your own; end the output with one
line per topic awaiting a decision, for example
`Pending status decision: 1.2 <topic name>`.
