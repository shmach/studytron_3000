# Concept index (`<courses_root>/concept-index.md`)

A single file that records which concepts the learner has met across all
courses and mini-courses under the courses root. It prevents re-teaching the
same idea in every course, speeds up diagnostics, and gives an overall picture
of the learner's knowledge.

## Format

```markdown
---
updated: 2026-11-15
---

# Concept index

| concept | tech | level | taught_in | last_seen |
|---|---|---|---|---|
| dependency-injection | nestjs | solid | orders-api#2.1 | 2026-11-15 |
| jwt-basics | fastapi | taught | orders-api/mini/auth-fastapi#1.1 | 2026-11-15 |
| password-hashing | general | shaky | orders-api/mini/auth-fastapi#2.1 | 2026-11-16 |
```

- **concept**: kebab-case name. Prefer technology-neutral names
  (`dependency-injection`, not `nestjs-di`); put the technology in `tech`.
- **tech**: the library, framework or language the concept was taught with,
  or `general`.
- **level**:
  - `taught`: a lesson covered it, no exercise attempted yet;
  - `practiced`: the learner attempted exercises on it;
  - `solid`: the learner's attempt on it was `good`;
  - `shaky`: the concept appears in `weak_points` of an attempt.
- **taught_in**: `<course-slug>[/mini/<mini-slug>]#<topic-id>`.
- **last_seen**: ISO date of the last lesson or attempt touching the concept.

One row per concept + tech pair.

## Rules

- **Reuse names.** Before adding a concept, scan the index for an existing
  name or synonym and use it. The `concepts` list in a topic's state block must
  use the same names as the index.
- **Update surgically**: add or edit only the affected rows and the `updated`
  date. Never regenerate the file.
- **When to write**
  - lesson generated → add its concepts as `taught` (or keep a higher level);
  - attempt corrected → set `practiced`, `solid` or `shaky` for the topic's
    concepts (map each weak point to the concept it belongs to);
  - the learner says they already know something in a diagnostic → add it
    as `taught` with `taught_in` set to `self-reported`.
- **When to read**
  - diagnostics (workflows 6 and 7): skip questions about `solid` concepts;
  - lesson generation: do not re-teach `solid` or `practiced` concepts, link
    to the earlier lesson instead; open with a Quick review for `shaky` ones;
  - progress (workflow 5): summarize counts per level.
- **Missing file**: create it on first use. For courses that existed before
  the index did, do not backfill automatically; offer to build it from their
  lessons and attempt files.
- If the courses root is a single project's folder, the index is per project;
  that is fine, but cross-project reuse then needs the shared root.
