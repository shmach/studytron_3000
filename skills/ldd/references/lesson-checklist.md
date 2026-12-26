# Lesson checklist

Walk this list before saving any lesson or exercise file. Fix what fails;
do not save a file with an unchecked item. Items marked (P) apply to
`project` and `mini` courses.

## Structure
- [ ] Front matter is complete (`course`, `topic`, `title`, `generated`,
      `covers`, and `guidance`, `spec_refs`, `concepts` for (P)).
- [ ] Sections follow `references/lesson-format.md` in order.
- [ ] (P) "Files touched" lists every file the steps create or change, and
      no step touches a file missing from the table.
- [ ] (P) "Build checkpoint" is observable and matches the topic's
      `checkpoint`.

## Code and placement
- [ ] Every fenced block has a label line (`File`+`Action`, `Run in`,
      `Expected output` or `Read only`).
- [ ] `anchor text` and `old text` were copied from the real file, or the
      file's content was confirmed with the learner.
- [ ] Every shell command says in which directory it runs.
- [ ] (P) Practice code is in a separate practice project and says it does not
      go into the product.
- [ ] No snippet appears twice in different forms.
- [ ] (P, `guided`) Every file touched has its complete code in the lesson.
- [ ] (P) Every step ends with a `**Verify:**` line: a command or visible
      result.

## Content
- [ ] Each example demonstrates the concept named just before it and uses only
      concepts already taught.
- [ ] (P) Names come from the real project; any toy name states what real
      thing it stands for.
- [ ] No open decision: every choice has a default and a one-line reason.
- [ ] Nothing version-dependent is stated from memory; unchecked items are in
      "Verify before you apply".
- [ ] Concepts marked `solid` or `practiced` in the index are linked, not
      re-taught.
- [ ] Language, tone and code-comment language follow the config.

## Final read
- [ ] The clarity test passes: for every step I know the file, the action,
      the directory, the expected result and the reason.
- [ ] The file ends without questions to the learner.
