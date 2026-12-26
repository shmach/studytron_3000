# Workflow: sync with spec

Run when the learner says the spec changed, or when lesson generation notices
that the spec no longer matches a topic's `spec_refs`.

1. Read `00-curriculum.md` and every file in `project.spec_paths`.
2. Compare spec sections with the topics' `spec_refs` and classify each topic:
   - **unchanged**;
   - **changed**: the section differs enough that the topic scope is wrong;
   - **removed**: the section no longer exists;
   and list spec areas with **no topic** (new).
3. **Show the learner this summary before editing anything.**
4. Apply surgical edits, only for what the learner agrees to:
   - changed → `spec_stale: true` in the topic's `topic-meta`, and update the
     affected subtopic scope lines;
   - removed → keep the topic and its progress, set `spec_refs: []` and add
     `(removed from spec)` to the topic title line; never delete completed work;
   - new → append a pending topic to the fitting module (or a new module).
5. Update `spec_synced`. Never rewrite lessons that already exist; if a stale
   topic affects the next lesson, mention it in that lesson's Quick review.
