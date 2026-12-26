# LDD + StudyTRON 3000

**English** · [Português (Brasil)](README.pt-BR.md)

Tools for learning with AI: a methodology, a skill for coding agents and an app to study with.

**LDD (Learning Driven Development)** is the core idea of the project: learning a technology by
building something real with the help of an AI agent. Instead of generating a whole course at
once, the `ldd` skill first creates a skeleton (modules, topics and subtopics), then produces
lessons and exercises on demand, corrects what you write and reinforces your weak points in the
next lessons. It works in three modes: general course, project course (based on your project's
spec, so you study while building the product) and mini-course on one specific problem.
Everything is saved as Markdown notes, the *vault*, which also opens in Obsidian and is the
single source of truth.

**StudyTRON 3000** is a service built on top of LDD: a local app (FastAPI + React) that reads the
vault and turns the courses into a study experience, with a topic trail, lessons, exercises and
progress tracking. It also runs the agent for you: it creates courses and generates lessons and
exercises from the interface, with no need to open a terminal. The skill works on its own, with
any agent that can read and write files, and StudyTRON 3000 is one of the ways to use the courses
it generates.

## How it works

1. You describe what you want to learn and the agent generates the course **skeleton**: modules,
   topics and subtopics.
2. Lessons and exercises are generated **on demand**, topic by topic, from the app.
3. You track your progress and set the status of each topic.

Supported agents: **Claude Code** and **Antigravity**. You choose one in *Settings*, where you can
also test whether the agent is installed and change the courses folder.

## Desktop app (Windows)

StudyTRON 3000 can also be installed as an application, with no need for Python or Node on your
machine. For now, there is only a Windows installer.

1. Download the `-setup.exe` file of the latest version from the
   [Releases](https://github.com/shmach/studytron_3000/releases) page and run it.
2. The installer is not signed yet, so Windows may show a warning: click *More info* and then
   *Run anyway*.
3. Install an agent (`claude` or `agy`) and the [`ldd` skill](#installing-the-skill-in-your-agent),
   if you don't have them yet.
4. Open the app and choose the courses folder in *Settings*.

### Building the installer from source

Requires [uv](https://docs.astral.sh/uv/), Node 22+ and
[Rust](https://www.rust-lang.org/tools/install). In Git Bash:

```sh
./scripts/build-desktop.sh --bundles nsis
```

The installer is written to `apps/studytron_3000/desktop/src-tauri/target/release/bundle/nsis`.

## Running from source

Prerequisites: [uv](https://docs.astral.sh/uv/), Node 22+ and at least one agent installed
(`claude` or `agy`).

```sh
uv sync
cd apps/studytron_3000/client && npm install && cd ../../..
./run.sh
```

The server runs at `http://localhost:8001` (docs at `/docs`) and the app at
`http://localhost:3000`. To get started, set the courses folder in the *Settings* screen or define
`VAULT_PATH` in the `.env` file of `apps/studytron_3000/local-server`.

### Installing the skill in your agent

#### Compatible agents

The skill only needs the agent to read and write files, so the goal is to run on several coding
agents. Current status:

| Agent | Status | Notes |
| --- | --- | --- |
| Claude Code | ✅ Tested | Install with `npx skills` or manually |
| Antigravity | ✅ Tested | Install with `npx skills` (`.agents/skills/ldd` folder); the agent lists and uses the skill |
| Codex | 🔜 Planned | Not tested yet |
| Kimi | 🔜 Planned | Not tested yet |
| Other agents | 🔜 Planned | No verified support so far |

Legend: ✅ tested and working · 🔜 planned, not tested.

The easiest way uses the [`skills`](https://github.com/vercel-labs/skills) installer (requires
Node.js):

```sh
# global: available in every project (~/.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code -g --copy

# current project only (.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code --copy

# Antigravity (current project, in .agents/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a antigravity --copy
```

To update later: `npx skills update`. Tested with **Claude Code** and **Antigravity**; the
installer also accepts other agents through the `-a` option (see `npx skills add --help`), but
they have not been verified with this skill yet.

Manual installation:

- **Claude Code:** copy the `skills/ldd/` folder to `~/.claude/skills/ldd`.
- **Antigravity:** it does not read `~/.claude/skills`. Copy the `skills/ldd/` folder to
  `.agents/skills/ldd` in your project.

## Structure

| Folder | What it is |
| --- | --- |
| `skills/ldd/` | the `ldd` skill |
| `packages/course-parser/` | vault models and parsing |
| `apps/studytron_3000/local-server/` | FastAPI API that reads the vault and runs the agent |
| `apps/studytron_3000/client/` | React app |
| `docs/` | technical specification (`docs/SPEC.md`) and feature plans, in Portuguese |

## Roadmap / Next goals

1. Choose the AI provider directly in the main screen input.
2. Support more providers (e.g. ChatGPT).
3. Improve the UI of the Lesson and Exercises screens, including an option to change the font size.
4. Publish a new release with the changes above.

## Contributing

Read [`docs/SPEC.md`](docs/SPEC.md) and [`CLAUDE.md`](CLAUDE.md) before changing the code (both
are in Portuguese). Commits follow Conventional Commits.

## License

MIT. See [`LICENSE`](LICENSE).
