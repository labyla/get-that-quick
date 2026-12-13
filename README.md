# Get That Quick

Start a new software project with a coding agent, a decision workflow, and project memory that carries across chats.

## Create your project

Use Bash on Linux, macOS or WSL2 with Git, Python 3.9+, and a running Docker engine that supports volume subpaths and can mount your project directory. Install `sha256sum` or `shasum`. Git needs access to the template on GitHub.

HybridSearch 0.1.4 or later is required. Setup reuses a compatible command on PATH or in `~/.local/bin`. Otherwise it asks before running the official installer for 0.1.4. This requires curl, access to GitHub and GHCR, and disk space for the shared image and BGE-M3 model. The installer verifies and reuses an existing model volume. Declining or failing installation stops project creation.

Run the installer from the parent directory. Replace `my-project` with a new directory name.

```bash
curl -fsSL https://raw.githubusercontent.com/labyla/get-that-quick/main/install.sh | bash -s -- my-project
```

You can use an absolute or relative path, including spaces. The parent directory must exist. Use `--ref` to select a branch, tag, or full commit hash. The default is `main`.

```bash
curl -fsSL https://raw.githubusercontent.com/labyla/get-that-quick/main/install.sh | bash -s -- "$HOME/My Project"
curl -fsSL https://raw.githubusercontent.com/labyla/get-that-quick/main/install.sh | bash -s -- --ref 0c10dfe6168ca90405672982c854f71f6272b8f7 ./pinned-project
```

The installer downloads the selected template into a temporary directory and runs its `init.sh`. HybridSearch installation requires confirmation through a terminal. For unattended setup, install a compatible HybridSearch version first.

To inspect the template before running setup, clone it manually and create your project alongside it.

```bash
git clone https://github.com/labyla/get-that-quick.git
cd get-that-quick
bash init.sh ../my-project
```

If prompted, add the wrapper to your shell with `export PATH="$HOME/.local/bin:$PATH"`. The new project starts with independent Git history and fresh memory.

```text
my-project/
├── .git/
├── AGENTS.md
├── .hybridsearch.toml
└── .agents/
    ├── AGENTS.md
    ├── USER_INSTRUCTIONS.md
    ├── USER_NOTES.md
    ├── skills/
    │   ├── grilling/
    │   ├── hybridsearch/
    │   └── validate-commit/
    └── progress/
        ├── INDEX.md
        ├── INVARIANTS.md
        ├── TASKS.md
        ├── WORKFLOW.md
        ├── resume.sh
        ├── check_memory.sh
        └── memory.py
```

Each task adds a progress directory with `STATE.md` and `HISTORY.md`.

## Start the first task

Open the new directory in a fresh chat with your coding agent. Describe what you want to build and what the first usable result should do. For example:

> I want to build a command-line tool that organizes downloaded files. Start by helping me define the first version. Once we agree on the behavior, build and verify that version.

The agent reads `AGENTS.md` to load project memory and ask about open decisions before implementation. When you return in a new chat, open the same project directory so the agent can resume from its saved checkpoint.

## Project search

The harness manages planning, memory and independent review. HybridSearch manages ranking and freshness. Projects share the Docker image and model volume. Each physical project or worktree has one private index volume. The first search with `--refresh` builds the index. Later searches update it on demand.

[Search settings](.hybridsearch.toml) cover code, tests, documentation, text configuration and long-term memory. The explicit second root makes hidden agent memory searchable. The harness selects user notes, the task archive and per-task histories. The same root-relative patterns reserve top-level `progress/` and `skills/` in both roots. Adjust extensions and exclusions for your project, especially for custom generated files and sensitive paths. The root-level batch input `queries.json` is excluded. Filename filters cannot detect secrets embedded in ordinary source files. Changing indexing settings on an existing index may require a rebuild. Confirm the need with the user before rebuilding.

Agents read instructions, invariants and the current checkpoint directly. Use [the search workflow](.agents/progress/WORKFLOW.md#search-during-a-task) for discovery and batches, then verify results against Markdown, source files and Git. The [bundled skill](.agents/skills/hybridsearch/ORIGIN.md) is pinned to the upstream release.

If search fails, run `bash .agents/progress/resume.sh` to recover context. Check Docker, the wrapper on PATH and `hybridsearch status --json`. Report the blocker and save progress. Resume search-dependent work once the infrastructure is available.

## Agent workflow

```mermaid
flowchart TD
    Start(["New chat in the project"]) --> Resume["AGENTS.md → resume.sh<br/>Load Git state, instructions, index, invariants, and task snapshot"]
    Resume --> State{"Dirty worktree or unverified snapshot?"}
    State -->|Yes| Recheck["Scope staged and unstaged changes<br/>Compare branch and base"]
    Recheck --> Scope{"Can task changes be isolated?"}
    Scope -->|Yes| Reverified["Verify known task changes and refresh STATE.md"]
    Reverified --> Search{"Search infrastructure available?"}
    Scope -->|No| Blocked["Record overlapping paths and blocker"]
    Blocked --> Memory
    State -->|No| Search
    Search -->|No| Outage["Report blocker and diagnose search"]
    Outage --> Memory
    Search -->|Yes| Discover["Find context as needed with HybridSearch --refresh<br/>Verify against sources and Git"]
    Discover --> Task{"Plan confirmed?"}

    Task -->|No| Grilling["grilling<br/>Resolve open decisions and ask for final confirmation"]
    Grilling -->|User confirms| Develop["Developer agent<br/>Search as needed, implement and run checks"]
    Grilling -->|Direction changes| Replan["Revise open decisions"]
    Replan --> Grilling
    Grilling -->|Canceled, deferred, or waiting| PlanningExit["Save planning status<br/>CANCELED, DEFERRED, or WAITING_FOR_USER"]
    PlanningExit --> Memory
    Task -->|Yes| Develop

    Develop --> Ready{"Changes ready to commit?"}
    Develop -->|Session ends| Memory
    Ready -->|No| Next{"Concrete next step?"}
    Next -->|Yes| Develop
    Next -->|Blocked or repeating without new evidence| Memory
    Ready -->|Yes| Budget{"Limit reached without approval for another round?"}
    Budget -->|Yes| Escalate["Ask the user how to proceed"]
    Budget -->|No| Stage["Stage only the task changes<br/>Record the Git branch, base, and tree"]
    Stage --> Review["Independent validator<br/>Check the staged snapshot in isolation"]
    Review -->|FAIL| Failure["Record failed round and reason in STATE.md"]
    Failure -->|Below three| Fix["Fix the findings or reconcile the changed candidate"]
    Fix --> Develop
    Failure -->|Three or more| Escalate
    Review -->|PASS| Match{"Branch, base, and tree still match?"}
    Match -->|No| Failure
    Match -->|Yes| Commit["Commit the approved tree locally"]

    Review -->|Unavailable or no verdict| Pending["Record Review pending and next step"]
    Pending --> Memory["Save progress<br/>STATE.md, HISTORY.md, INDEX.md"]
    Escalate --> Memory
    Commit --> Memory
    Memory --> Check["check_memory.sh<br/>Check memory limits"]
    Check --> Done(["The next chat resumes from saved progress"])
```
