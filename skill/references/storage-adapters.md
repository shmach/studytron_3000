# Storage adapters

All course state is Markdown. The adapter decides where it lives and how it's
read/written. Resolve the adapter from `config.yaml` (`storage.adapter`)
before any read/write.

Paths used by every adapter (relative to the courses root):

```
config.yaml
concept-index.md
<course-slug>/00-curriculum.md
<course-slug>/lessons/<topic-id>-<slug>.md
<course-slug>/exercises/<topic-id>-<slug>.md
<course-slug>/exercises/<topic-id>-attempt-<n>.md
<course-slug>/mini/<mini-slug>/...        (same layout as a course)
```

## `local` (default, fully implemented)

Reads and writes files directly under `storage.root` using whatever file
tools the agent has in the session. Any folder works: a notes vault, a
documents folder, or a folder inside a project repository.

- `storage.root` points at the courses root, for example `~/notes/Courses` or
  `C:\Users\me\notes\Courses`.
- To keep a project's course inside its own repository, set `storage.root` to
  a folder there (for example `<repo>/docs/learning`). The project then has
  its own `concept-index.md`; a shared root is needed to share the index
  across projects.
- Always confirm the root exists on first use of a session; if the configured
  path is unreachable, tell the user instead of silently writing elsewhere.
- **Manual mode.** If the agent has no file access at all, write the full
  content of each file in the chat, name the path it belongs to, and ask the
  user to save it. For later sessions, ask the user to paste the files you
  need (always `00-curriculum.md`, plus whatever the workflow reads).
- Edits to `00-curriculum.md` and `concept-index.md` must be surgical
  (targeted replacement of the relevant `topic-meta` block, checkbox or table
  row), preserving the user's manual edits elsewhere in the file.
- Filenames: kebab-case ASCII slugs; topic id prefix keeps them sorted
  (`2.3-exception-handling.md` → `2-3-exception-handling.md` if the platform
  dislikes dots).

## `remote` (planned — hosted API)

Reserved for a hosted version. When `storage.adapter: remote` is configured
but no implementation instructions exist yet, say so and offer to fall back
to `local`. Design contract for the future implementation, so nothing else in
this skill needs to change when it lands:

- Same file semantics over HTTP: `GET/PUT /courses/<slug>/<path>` carrying the
  raw Markdown (including `mini/` paths and `concept-index.md`), plus
  `GET /courses` for listing.
- Auth via an API key in `storage.remote.api_key_env` (environment variable
  name — never store the key itself in config files that may be committed).
- The Markdown formats in the other reference files ARE the API payload spec:
  the server parses `topic-meta` blocks, front matter and the concept index
  table, which is why their field names must never drift.
