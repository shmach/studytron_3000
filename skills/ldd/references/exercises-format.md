# Exercises and correction

## Exercise sets (`exercises/<topic-id>-<slug>.md`)

```markdown
---
course: "java-backend"
topic: "2.3"
generated: 2026-08-29
difficulty_target: 2      # 1–5, see calibration below
---

# Exercises — 2.3 <Topic title>

## Warm-up (1–2 items)
Recall/comprehension questions answerable straight from the lesson.

## Core (3–5 items)
Application: small problems requiring the topic's skills. For programming,
write-code tasks; for languages, translation/production tasks; for theory,
scenario questions.

## Challenge (1 item)
One harder problem combining this topic with earlier ones. Label which
earlier topics it draws on.
```

Do not include answers in the exercise file. Answers appear only in
correction (attempt) files.

### Project and mini-course exercises

In `type: project` and `type: mini` courses the Core and Challenge items are
**task cards on the learner's own project**, not isolated puzzles. Use the
card format (goal, spec ref, acceptance criteria, constraints, where,
stretch) and the hint ladder from `project-mode.md`. Warm-up items may be
questions about the learner's own code. The topic's `checkpoint` should be
reachable by completing the Core cards. After a `guided` lesson, Core cards
are variations of what the lesson's steps built, not new technology. Every
code block, command or file path in an exercise follows the placement labels
in `teaching-principles.md` (the `Where` field names real files).

### Difficulty calibration

`difficulty_target` starts at 2 for a topic's first exercise set. Adjust
based on the user's attempt history across the course:

- Mostly correct, called it easy → +1 next time (cap 5)
- Mixed results → keep
- Struggled or `perceived_difficulty: hard` on related topics → −1 (floor 1),
  and bias the Core section toward the flagged weak_points
- Project courses: reaching hint-ladder level 3 or 4 on several tasks counts
  as struggling, even if the final code works

## Attempts and correction (`exercises/<topic-id>-attempt-<n>.md`)

When the user submits answers (pasted in chat, written into a file, or, in
project courses, changes made in their repository):

1. Grade each item: correct / partially correct / incorrect, with feedback
   that names the underlying concept, not just the right answer. For code in
   the learner's project follow "Correction in project mode" in
   `project-mode.md`.
2. Save the attempt record:

```markdown
---
course: "java-backend"
topic: "2.3"
attempt: 1
date: 2026-08-29
score: "4/7"
result: mixed             # good | mixed | weak
weak_points: ["confuses checked and unchecked exceptions"]
help_level: 0             # project/mini only: highest hint-ladder level used (0–4)
files_reviewed: []        # project/mini only: files the review was based on
---

# Attempt 1 — 2.3 <Topic title>

## Item-by-item
### 1. <question summary>
**User's answer:** ...
**Verdict:** partially correct
**Feedback:** ...
**Reference answer:** ...
...
```

3. Update the topic's `topic-meta` block in `00-curriculum.md`:
   - `perceived_difficulty` from the overall result
   - merge new `weak_points` (keep them short and specific)
   - `status: review` if the result is `weak`; if it is `good`, ask the
     learner to confirm before setting `completed` (and ticking checkboxes)
4. Update `concept-index.md` for the topic's concepts (see `concept-index.md`).
5. In chat, give a one-paragraph summary: strongest area, weakest area, and
   what the reinforcement in the next lesson will cover. Encouraging but
   honest — never inflate scores.

Weak points feed the reinforcement loop (SKILL.md, Workflow 2): they are the
bridge between correction and future lessons, so write them as concrete,
teachable gaps ("confuses `==` with `.equals()`"), not vague labels ("syntax").
