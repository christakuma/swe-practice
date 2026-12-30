# swe-practice

[![CI](https://github.com/christakuma/swe-practice/actions/workflows/ci.yml/badge.svg)](https://github.com/christakuma/swe-practice/actions/workflows/ci.yml)

An offline practice environment for the two things entry-level engineers are
actually tested on: **data-structure problem solving** and **operational
competence with git**. It is a local web app with a terminal beside it — no
network, no accounts, no CDN.

The core bet, in one line:

> **Grade the end state, not the answer text.**

A git exercise ships a fixture that builds a real repository with a real problem
in it — a detached HEAD, a bad merge, a commit already pushed to a shared branch.
You run real git commands against it, and grading inspects the resulting
repository against declarative assertions. So `git revert`, `git reset --hard`
and `git checkout <sha> -- .` are judged on what they actually did, *including
how they differ*.

![A terminal replaying `practice solve git/revert-a-pushed-commit`: three commands run, the content check passes, and the history check fails.](docs/demo.svg)

That is the whole argument in one verdict. The **content check passes** — the
files are byte-identical to what a correct `git revert` produces — and the
ancestry check is what tells the two apart. A tool grading on file content
accepts this answer; a tool matching command text would have to guess which of
two dozen correct phrasings to allow.

The demo is generated rather than recorded: `docs/demo/session.txt` is the
captured output of that command and `docs/demo/render.py` draws it
([ADR 0016](docs/adr/0016-a-generated-demo-not-a-recorded-one.md)).

The same scenario in the browser, two commands in: the prompt, a console over
the real repository, and the repository's state beside it.

![The web workbench for git/revert-a-pushed-commit: the prompt on the left, a command console with `git log` and `git show` output in the middle, and the repository's HEAD, branches, remote and commit history on the right.](docs/workbench.png)

## Contents

- [What is in it](#what-is-in-it)
- [How it was built](#how-it-was-built)
- [Getting started](#getting-started)
- [The web app](#the-web-app)
- [The terminal](#the-terminal)
- [Docker exercises](#docker-exercises)
- [Systems quizzes](#systems-quizzes)
- [Tracks, and what you have done](#tracks-and-what-you-have-done)
- [What to practise today](#what-to-practise-today)
- [Interview conditions](#interview-conditions)
- [Asking an AI about the one you are stuck on](#asking-an-ai-about-the-one-you-are-stuck-on)
- [The exercise library](#the-exercise-library)
- [Security model](#security-model)
- [Architecture](#architecture)
- [Development](#development)
- [Further reading](#further-reading)
- [License](#license)

## What is in it

- **144 exercises, every one of them graded**: 24 git scenarios, 83 Python
  katas, 8 SQL drills, 9 Docker exercises and 20 systems quizzes, in one
  hand-ordered curriculum.
- **Problem statements you can check**: every kata declares its function,
  parameters and return value in one structure and the page draws the same
  Input / Output header for all of them. The ranges it declares are
  *enforced*: the reference solution runs with a footer that fails on an
  argument outside them, so a hidden test cannot quietly exceed a stated
  constraint. An Examples tab of inputs and outputs is run against the
  reference too.
- **Variants of every kata, like an interviewer's follow-ups**: the list is
  sorted now, count the ways instead of finding the fewest, the houses are in a
  circle. Every kata has one and seventy-nine have two — 162 in all. Pick one, or
  ask to be surprised.
- **Tracks you can follow**: the whole library, the Blind 75, every git
  scenario, every SQL drill, every Docker exercise, every systems quiz. Each list says which steps you have passed and
  when, and a finished attempt has a **Next** button for the step after it.
- **A web workbench**: an editor for katas, drills and Dockerfiles, a form for
  quizzes, and for git scenarios a command console over the real repository with
  a live commit graph beside it.
- **A terminal that is not a fallback**: the CLI is a second adapter over the
  same use cases, so an attempt started in the browser can be finished from a
  shell.
- **Your own editor**: a kata is a real file on disk, re-graded every time you
  save it.
- **Spaced repetition** that answers *what should I practise today?* — SM-2 by
  default, FSRS behind the same port.
- **Interview mode**: no hints, a clock, and no path to the workspace.
- **A tutor you bring yourself**: one button turns the attempt you are stuck on
  into text for an AI chat, or a read-only MCP server lets the client fetch it.
  It holds what you have seen and none of what you have not.
- **Content packs**: the whole library as one verifiable file you can send
  somebody.

This is v1.0.0 plus eight post-v1 additions.

## How it was built

**All of the code was written by an AI agent, Claude Code, and my job was to make
that safe to rely on.** The commit trailers say so, and
[CLAUDE.md](CLAUDE.md) is the working brief the agent read at the start of
every session. What follows is how the work was checked, because an agent that
writes quickly also writes plausible mistakes quickly, and a passing test suite
written in the same session as the code is weaker evidence than it looks.

- **A plan before code, and a spike before the plan.** The flagship scenario
  was built and run by hand against real git before Phase 0, to find out whether
  the design could express it. [docs/PLAN.md](docs/PLAN.md) then split the work
  into twenty phases, 0 through 19, each with exit criteria. A phase closes with a commit
  that names the test meeting each criterion. §16 records what each phase found
  that the plan had wrong.
- **Decisions are written down with the option that lost.** Twenty-eight
  [ADRs](docs/adr/) record the expensive choices, so a later session cannot
  quietly reverse one without arguing against the reasons on file.
- **Rules are tests, not prose.** `tests/unit/test_architecture.py` parses
  every module and fails the build if a dependency points the wrong way or if
  anything outside one module starts a process. An agent that ignores a
  convention gets a red build, not a review comment.
- **A gate that does not depend on reading the diff.** CI runs lint, strict
  mypy, about 8,700 tests, a library audit and a fixture-determinism check on
  Linux and Windows. Coverage is required to be 90% on the domain and
  application layers, and is 100%, statement and branch.
- **Content is run, not read.** Every reference solution must pass its suite,
  every stub must fail it, and every worked example is executed. Each test that
  claims to catch a specific bug is run against that bug
  ([ADR 0022](docs/adr/0022-counter-examples-are-run-against-the-bug-they-name.md)),
  because in Phase 17 sixteen of the agent's tests and claims were wrong, and
  six of them could not fail at all.
- **Reviews look for what a green suite cannot.** After features landed, the
  diffs were reviewed separately. One review found ten defects in a feature
  that had already passed its whole suite and a mutation run, three of them
  real bugs, because the tests had been written from the same picture as the
  code. Another wrote twenty-five deliberately wrong answers to the variants,
  answers the prompts say must fail, and nine passed until the suites were fixed.
- **Every mistake becomes a rule.** The gotchas in CLAUDE.md are each a
  mistake that happened once, so the next session starts from it rather than
  repeating it.

The finding worth taking from it: **the agent's errors were rarely in code that
was obviously wrong.** They were in tests that could not fail and in claims no
one had executed. Most of the safeguards above exist to catch exactly that.

### Where to start reading

The record is long, and PLAN.md is an archive rather than an introduction. In
ten minutes:

1. [docs/postmortem.md](docs/postmortem.md): what the bet bought and six things
   that would be done differently.
2. [ADR 0003](docs/adr/0003-grade-git-exercises-by-repo-state.md): the core idea.
3. [ADR 0002](docs/adr/0002-ports-and-adapters-with-an-enforced-boundary.md) and
   `tests/unit/test_architecture.py`: the boundary, and the test that holds it.
4. [ADR 0022](docs/adr/0022-counter-examples-are-run-against-the-bug-they-name.md):
   what went wrong with AI-written tests, and the rule that came out of it.

## Getting started

Requires [uv](https://docs.astral.sh/uv/), Python 3.13 and git. On Windows that
means Git for Windows, whose bundled bash is what runs the fixtures. Nothing
else — no npm, no bundler, no network.

```bash
uv sync
uv run practice up
```

`up` is the front door. It resolves git, counts the library, creates the
workspace directory, migrates the database, names the scheduler, and then opens
your browser on `http://127.0.0.1:8765`:

```
  ok   git         /usr/bin/git
  ok   library     144 exercises (24 git scenarios, 83 katas, 8 SQL drills, 9 Docker exercises, 20 systems quizzes) in ~/swe-practice/content
  ok   workspaces  ~/.cache/swe-practice/ws
  ok   database    ~/.local/share/swe-practice/practice.db (created v2)
  ok   scheduler   sm2 (Sm2Scheduler())

First run: your attempt history now lives at ~/.local/share/swe-practice/practice.db.

http://127.0.0.1:8765
```

It **refuses** rather than serving degraded, and it reports every problem in one
pass rather than one per run: with no git there is no fixture, with no library
there is nothing to offer, with no database an attempt cannot be saved
([ADR 0017](docs/adr/0017-a-front-door-separate-from-the-server.md)).

From there: see what is due, start an attempt, write a solution in the editor or
type real git into a console, read the verdict, and schedule the next sighting.
Everything it serves comes off the disk, so it works with the wifi off.

`practice serve` is the same server without the setup, and
`practice up --no-open` is for a machine with no browser on it.

## The web app

`/` is the dashboard — what is due, your tracks, your streak, your weakest tags.
`/tracks` is a route through the library with your place marked on it. `/browse`
filters the library by kind, difficulty and tag, says which exercises you have
passed and when, and starts an attempt; `/attempt/{id}` is the workbench;
`/progress` is the long form.

For a kata the workbench is the prompt beside a Monaco editor (the one VS Code uses) seeded from
the exercise's stub. The prompt sits on the left in tabs and the editor fills the right, with a
draggable divider whose position is remembered; below about 900px they stack.
The tabs are **Prompt**, **Examples** and **Hints**. **Prompt** is the task and,
under it, the **Input** and **Output** of what you are to write and the
constraints: how long the input can be, how large the values, and what is
guaranteed. All three are generated from the kata's `signature:`
([ADR 0035](docs/adr/0035-a-kata-declares-its-signature-and-its-bounds-are-enforced.md)). **Examples** is a list of inputs and the outputs they give.
Each input is Python you could run against your own solution and the output is
the value of its last line, so an in-place function's example ends by naming
the list it changed. Every pair is executed against the reference solution by
the content suite, which is why the page can call them checked
([ADR 0027](docs/adr/0027-examples-are-source-run-against-the-reference.md)).

Every kata has a **variant**, most have two, and its Start control has a
version select: *Standard*, each variant by name, and *Surprise me*, which
draws from all of them including the standard one. A variant is the same
problem with a twist —
sorted input and 1-based positions, a circular list, count the ways rather than
find the fewest — and it has its own prompt, constraints, examples and hidden
suite. Its workbench says what the twist is above the prompt, which after a
draw is how you find out what came up. Variants are never rows in Browse or
steps on a track; they live under the problem they vary
([ADR 0028](docs/adr/0028-a-variant-is-a-whole-exercise-offered-under-its-base.md)). For a git scenario it is a **command console over the real
repository**, with a repo state panel and a commit graph beside it. An attempt
already open shows **Resume** instead of **Start**, because a second one would
split one piece of work across two budgets.

Submissions return **HTML, not JSON**. There is no JSON API, and the fragment a
submission renders is the same template the page uses when it loads an attempt
that was graded last week, so a reload cannot disagree with what you were just
shown ([ADR 0007](docs/adr/0007-htmx-over-a-single-page-app.md)).

**Offline is enforced, not promised.** htmx is a committed file and Monaco a
committed directory, both pinned by SHA-256. One test greps every template and
stylesheet of ours for a remote reference, a second checks the vendored files
against their hashes,
and a third asserts that every file under `static/` is covered by one of the
two. Monaco, and a release old enough to be trimmable, is a real tradeoff, recorded
in [ADR 0034](docs/adr/0034-monaco-over-codemirror.md): about 4 MB in the wheel,
accepted for an editor that closes brackets and indents, with no npm toolchain.

### The scenario workbench

Type `git revert --no-edit HEAD` into the console and three things come back in
one response: the command's output appended to the transcript, the command
budget, and the whole repo state panel — HEAD and whether it is detached, the
local branches, what `origin/main` points at, the four worktree states, the
stash, and a hand-rolled SVG commit graph. htmx swaps the first in place and the
rest by id, so there is no client-side model of a repository anywhere.

The thing to watch is `git reset --hard HEAD~1`. `main` moves down a commit, the
commit it left behind stays on the graph because `origin/main` still points at
it, and the two lines of the panel say what you just did to your teammate before
the verdict does.

**The panel reads the repository through the same port the grader does**
([ADR 0012](docs/adr/0012-inspect-the-repository-through-the-grading-port.md)).
A display-only git wrapper would have been less code and would have let the
panel and the verdict quietly disagree.

Hints are revealed one at a time, and each reveal is recorded on the attempt
alongside the commands — "passed, with three of four hints" is a different
outcome from "passed", and that is the record the scheduler reads.

### Run, submit, and try again

The kata editor has two buttons, the split LeetCode and NeetCode make. **Run
examples** runs the examples on the Examples tab against what is in the editor
— each one with what it should give, what your code gave or raised, and what it
printed — and records nothing. **Submit** grades the hidden suite.

**A failed submission does not end the attempt**
([ADR 0029](docs/adr/0029-a-failed-submission-is-logged-and-run-is-the-examples.md)).
The verdict is logged, the editor or the repository stays as you left it, and
the next Submit is the next try. A pass closes the attempt; so does **Stop and
record the fail**, which keeps the failure as a result — it counts on the
progress page and is offered for review — where abandoning would keep nothing.
A pass that took more than one submission is suggested a step lower for review,
and a tutor is shown each failure as you saw it.

### Your own editor

A textarea is not where anyone wants to write a hash map. **Open in my editor**
starts your editor on the file the kata is actually graded from, and from then
on the browser re-grades it every time you save:

```
YOUR EDITOR
The solution for this attempt is a real file. Edit and save it in whatever you
like:

  C:\Users\you\AppData\Local\swe-practice\ws\18ec95b0\repo\stub.py

Opened in your editor. Watching for saves. Re-graded every time you save.
```

Which editor is one environment variable, `PRACTICE_EDITOR`, defaulting to
`code`. `$EDITOR` is deliberately *not* consulted: it names a program that
expects to own a terminal, and this launch has none. If the editor cannot be
started the panel says so **and still shows the path**, because the feature is
the file and the launch is the convenience on top of it. `practice start` prints
the same path, so the terminal has own-editor mode too.

**A save is a preview, never a submission**
([ADR 0013](docs/adr/0013-grade-on-save-is-a-preview.md)). A save grades the
file's contents in memory and throws the result away; nothing is written to the
attempt's log. Submitting is still a button, and it is still the only thing that
writes. The verdict arrives over server-sent events as the same HTML fragment a
submission returns, and the browser editor goes read-only and mirrors what is on
disk — so with two editors open, Submit sends the source the verdict on screen
was computed from.

## The terminal

### Solving a kata

```bash
uv run practice solve katas/two-sum --source my-solution.py --time "O(n)" --space "O(n)"
```

Each test in the hidden suite becomes one check, labelled with its docstring, so
a failure reads as a sentence about what the solution must do rather than as a
function name. The declared complexity is **compared and never graded** — static
Big-O analysis of arbitrary code is not something this tool pretends to do — so
a claim that disagrees with the exercise's expectation is an *advisory*: you
passed, and here is the thing to reconcile.

With no `--source` it grades the exercise's own stub, which fails every check.
That is the intended first run: a hidden suite that passes an unimplemented stub
grades nothing, and the content suite holds every kata in the library to both
halves of that.

It exits 0 on a pass (advisories included), 1 when a required check fails, and 2
when the attempt could not be run at all.

`--prompt` prints the whole statement — the task, its constraints and its
examples — which is what the web page splits across two tabs.

```bash
uv run practice start katas/two-sum --variant two-sum-in-a-sorted-list
uv run practice start katas/two-sum --variant random
```

`--variant` starts a variant of the exercise instead of the standard version.
`random` draws from every version, the standard one included, and the first
lines of output say which came up and what its twist is. A name that is not one
of the exercise's variants is refused with the names that are.

### Solving a git scenario

```bash
uv run practice solve git/revert-a-pushed-commit --commands my-attempt.cmds
```

A `.cmds` file is one command per line, `#` comments and blanks ignored — the
same format the library's own reference solutions use. Every line goes through
the real command policy: parsed into an argv, checked against the exercise's
`allowed_commands`, and run with **no shell**, so `echo x > f` is refused with a
pointer to the virtual `write` instead of silently not redirecting.

```bash
uv run practice solve git/revert-a-pushed-commit --reference
```

Replays the exercise's own solution, which is exactly how CI grades it — through
the same use cases, the same policy and the same budget a solver gets. If a
reference answer were validated against different rules, a green build would
mean a solution exists rather than a solution exists *within the rules*
([ADR 0011](docs/adr/0011-reference-solutions-are-command-lists.md)).

A `.cmds` file is not a REPL. The interactive console is in the web workbench,
where a commit graph can actually be drawn. Both drive the same attempt, the
same log and the same budget.

### Working on an attempt

An attempt outlives the process that started it, so it can be opened, worked on
and graded by different invocations:

```bash
uv run practice start git/revert-a-pushed-commit
uv run practice resume <id> --commands look-around.cmds
uv run practice resume <id> --commands the-fix.cmds
uv run practice submit <id>
```

Four processes, one repository, one event log and one budget — ten commands
yesterday and five today is fifteen of twenty-five.

A failed `submit` leaves the attempt open, so the fix is another `submit`.
`practice try <id> --source FILE` runs a kata's examples without submitting, and
`practice concede <id>` stops and records the last failure. `practice solve` is
one-shot, so it concedes a failure itself.

```bash
uv run practice attempts
uv run practice attempts --exercise git/revert-a-pushed-commit
uv run practice abandon <id>
```

`attempts` lists what is still open, oldest first, and says of each whether it
**can** be resumed — one whose workspace has been collected cannot, and the only
thing left is to abandon it. An interrupted session is neither silently lost nor
silently resurrected. Abandoning deletes the workspace and keeps the attempt,
marked, with its whole log.

Attempts and review cards live in one SQLite file under the user *data*
directory, not the cache — a workspace is rebuildable from a fixture and a
history is not ([ADR 0006](docs/adr/0006-sqlite-without-an-orm.md)).

## Docker exercises

Nine exercises about containers. You write one Dockerfile from scratch, then
diagnose eight broken setups from a ticket. Each ticket is real output captured
from the broken files in that exercise's directory:

| Exercise | What the ticket shows | What it teaches |
|---|---|---|
| Write the Dockerfile for a small web service | (a blank Dockerfile) | pinning, layer caching, exec-form `CMD`, binding `0.0.0.0` |
| It runs, the port is published, and nothing answers | `curl: (52) Empty reply from server` | a container's `localhost` is its own |
| Every deploy waits ten seconds, then kills the worker | `Exited (137)` after a ten-second `docker stop` | PID 1, signals, and why the shell form loses SIGTERM |
| The key we deleted is still in the image | a scanner finds `.env` in a layer | layers are immutable; `RUN rm` only hides a file |
| A 7.5 MB program in a 1.34 GB image | `go version` and the source tree, inside the shipped image | multi-stage builds, `COPY --from`, what `scratch` lacks |
| It worked until it stopped running as root | `sqlite3.OperationalError: unable to open database file` | `USER` changes who runs, not who owns; `chown` before `USER` |
| The database is up and the API cannot find it | `refused the connection` to `localhost:5432` | compose services reach each other by name |
| depends_on is set, and the API still starts too early | `Exited (1)` while `db` is `Up` | started is not ready: healthchecks and `service_healthy` |
| node_modules is in the image, and the app cannot find it | `Cannot find module 'polka'` under a bind mount | a mount replaces a directory; a volume is filled from the image |

The workspace is a real build context, so `docker build .` and `docker compose
up` work in it and you can watch the symptom happen. **The grade never needs
Docker**: it parses your Dockerfile or `compose.yaml` and checks what Docker
would do with it. That covers which process becomes PID 1, which files land in
which layer, who owns each directory and so who may write it, and what a
compose service resolves to after compose's own normalisation, so equivalent
spellings pass and the same bug in different words fails
([ADR 0030](docs/adr/0030-docker-exercises-graded-statically-one-editable-file.md),
[ADR 0031](docs/adr/0031-ownership-is-modelled-from-the-definition-not-grepped.md)).

Whether each ticket is *true* is a separate claim, checked by an opt-in suite
that builds every stub, reference and wrong answer on a real daemon:

```bash
PRACTICE_DOCKER_TESTS=1 uv run pytest -q --no-cov -n0 tests/docker
```

## Systems quizzes

Twenty incidents to diagnose: the engineering that is not a data structure or a
tool. Each is a ticket with its evidence, a lock dump, a trace, a Postgres
error or a dashboard, and four or five questions that walk from what happened
to why, to the fix, to how you would catch it next time. Every question
carries the context it needs, and every incident states its constraints:
thread counts, timeouts, what the team will not give up.

| Incident | What you are shown | What it teaches |
|---|---|---|
| The order page takes four seconds for big orders ★ | a trace with 250 identical product queries | N+1 queries, batching under a limit, why not concurrency or a cache |
| The average is fine, and checkout still misses its SLO | mean, p50, p99 and max for an hour | reading percentiles, fan-out tails, Little's law, the cliff at capacity |
| Customers are charged twice when the card provider is slow | the app's log and the API's, side by side | a timeout is not a failure; idempotency keys, and where they live |
| New users get two welcome emails | a consumer killed between the send and the ack | at-least-once delivery, idempotent consumers, choosing the key |
| I saved my profile, and the page shows the old name | a write to the primary and a read from a replica | replica lag, read-your-writes, monotonic reads |
| Page two repeats the end of page one ★ | two pages of a feed with new posts between them | offset against keyset pagination, a tie-breaker in the cursor |
| The dashboard waits for everything in turn ★ | a trace of four calls made one after another | fan-out, the tail it multiplies, a budget for the optional widget |
| The index exists, and the query is still slow | a sequential scan beside the index that should serve it | expression indexes, leading wildcards, composite column order, `EXPLAIN ANALYZE` safely |
| Transfers hang under load ★ | a lock dump of two workers waiting on each other | lock ordering, the four deadlock conditions, catching it deterministically |
| Postgres says "deadlock detected" every night at two | the server's deadlock report | row locks deadlock like mutexes; what 40P01 means and how to retry |
| Oversold on launch day ★ | two replicas reading the same stock in the same millisecond | check-then-act, why a process lock is no lock, compare-and-set, the conditional `UPDATE` |
| The nightly invoice job ran twice | a VM paused past its Redis lock's expiry | leases, why a TTL is not enough, fencing tokens, making twice harmless |
| The order was saved, and the warehouse never heard | a commit, then a publish that timed out | the dual write, the transactional outbox, change data capture |
| The recommendations widget took down the product page | busy threads and 503s per instance | timeouts from measurements, circuit breakers, half-open, fallbacks |
| One slow dependency took down every endpoint | every worker thread stuck in one client | shared-pool exhaustion, bulkheads, timeouts sized by Little's law |
| Thumbnails take over an hour, and nothing has failed | a queue's rates and depth through a campaign | arrival above service rate, backpressure, what to alert on |
| The price service falls over at midnight ★ | a database pinned for two minutes every night | a cache stampede, jittered TTLs, single-flight, stale-while-revalidate |
| A column rename broke the site for the length of a deploy | the old version's `column does not exist` | expand and contract, batched backfills, `lock_timeout` |
| One config push took down every region | one typo, and every server in a crash loop | blast radius, staged config rollouts, failing static, recovery paths |
| A five-second network blip became a forty-minute outage ★ | the database's query rate through the incident | retry amplification, metastable failure, backoff with jitter, budgets |

The answers are **choices, never prose**: one option, every option that
applies (the exact set), a line of a snippet, or steps in order. That is what
makes a quiz gradable at all, because a choice from a closed set has an
answer and a paragraph does not
([ADR 0032](docs/adr/0032-a-quiz-grades-a-choice-and-a-fix-grades-code.md)).
The seven marked ★ end with **a small fix to write**, graded
by hidden tests on what the code does: a batched lookup, a keyset page, a
concurrent fan-out, a lock order, a compare-and-set, a coalesced cache miss and
a retry policy. A wrong answer is told why the option it chose is wrong and never which
one is right, and the attempt stays open for another try. Once it is over, the
page shows every answer and why.

You answer in the browser, or in `answers.md` from the terminal:

```bash
practice start systems/transfers-hang-under-load
```

## Tracks, and what you have done

A **track** is a named route through the library: a first exercise, a next one
and an end. Six ship.

| Track | Steps | Order |
|---|---|---|
| The whole library | 144 | The curriculum's: every kind interleaved |
| The Blind 75 | 75 | By technique, each on-ramp pulled to where it is needed |
| Git scenarios | 24 | Local work first, shared history last |
| SQL drills | 8 | Read, read carefully, then write |
| Docker | 9 | Write one Dockerfile, then the two networking tickets, then PID 1, layers, image size, permissions, readiness and mounts |
| Systems | 20 | The easy incidents, then concurrency, then resilience under load, then the changes that broke production, and the retry storm last |

Start one from `/tracks` and every finished attempt offers the step after it:

```
NEXT
  [ Next: Contains a Duplicate → ]
Step 2 of 75 on The Blind 75 · 1 done · easy · ~12 min
```

**Next does not wait for a schedule grade**, and it skips nothing you failed —
after a failure it offers the step *after* that one, beside **Try this one
again**, and comes back round to what you skipped once the rest is done. An
attempt started from Browse or the due queue follows the first track, which is
the whole library in order.

**Every list says what you have done and when.** Browse, the due queue and
each track mark an exercise `passed 2026-10-09`, or `not passed yet · tried
2026-10-09`, read off the attempt log. That is a different question from
whether it is *scheduled*: an exercise you solved and never graded has no review
card, and before this it came back marked **new**. Dates are UTC, like
everything the clock says.

Tracks are data, in `content/tracks.yaml`, and an exercise can be on several.
What stops an order being merely plausible is a rule `practice validate`
enforces: a track may put the curriculum's *sections* in any order, and may not
reverse two exercises *inside* one, because that order is dependency
([ADR 0025](docs/adr/0025-tracks-are-a-second-manifest.md)).

## What to practise today

Under the verdict is a schedule control, and it is what turns a pile of graded
attempts into a training system. The tool **suggests** the grade, because it has
three readings you do not: the verdict it derived from the end state, the hints
you revealed, and the time against the author's own estimate. A clean pass
inside the estimate with no hints is `easy`; each of the three costs a step; a
failure is `again`, and a *pass* never is.

```
SCHEDULE
Suggested: good — passed, but 1 hint revealed
  [ again ]  [ hard ]  [ good ★ ]  [ easy ]
```

Nothing is scheduled until a button is pressed, so the suggestion can always be
overridden, and one attempt moves a card exactly once.

The scheduler is SM-2 by default — the four-grade Anki variant, as a pure
function with no clock and no repository. **FSRS is the second implementation,
and `PRACTICE_SCHEDULER=fsrs` is the whole of switching to it.** A card SM-2
left at fifteen days is adopted by FSRS rather than reset. SM-2 stays the
default for an honest reason: FSRS's advantage comes from parameters fitted to a
log of your own reviews, this tool keeps one row per exercise and no log, and
FSRS on unfitted defaults is FSRS without the thing that makes it better
([ADR 0008](docs/adr/0008-sm2-first-with-fsrs-behind-a-port.md),
[ADR 0018](docs/adr/0018-fsrs-as-a-second-scheduler-not-a-replacement.md)).

`/` then answers the question. Everything due comes first, longest-overdue
first, followed by everything that has never been scheduled — which on a fresh
install is the whole library, and is the state where the question most needs an
answer.

`/progress` is the long form: pass rate and lapses per **tag** rather than per
exercise, because tags are what generalise; an activity window that draws its
idle days; and the whole attempt history. The charts are hand-rolled inline SVG
generated in Python, with every figure also printed in words beside the picture.

`practice today` asks the same question from a terminal, and keeps the three
reasons apart: an attempt you left open, a review that is due, and the next
thing you have never passed. It starts nothing and schedules nothing.

```bash
uv run practice today --kind kata --difficulty easy --difficulty medium
uv run practice today --format json --limit 1
```

The JSON is for another program on this machine that wants to offer you a
problem. It is versioned, which the database's tables are not.

## Interview conditions

Every exercise can be opened a second way, and the choice is made once:

```bash
uv run practice start katas/two-sum --interview
```

Three things change: **the hints are withheld**, **a clock starts** at the
author's own estimate, and **the path to the workspace is not printed** — nor is
"Open in my editor" drawn in the browser. The mode is stored on the attempt, so
`resume` and `submit` apply it without being told and it cannot be renegotiated
halfway through.

**This is not test-proofing, and it does not claim to be.** A kata's hidden
suite has to be in the workspace for `pytest` to run it, and the workspace is a
directory on your own machine. So interview mode **withdraws every affordance
the tool provides for peeking**, and says so — if you go looking for the cache
directory, the tests are there
([ADR 0020](docs/adr/0020-interview-mode-withdraws-affordances-it-cannot-contain.md)).

**Running over the clock does not refuse the submission.** Grading the end state
is the whole bet; the verdict simply reads the time. The clock in the browser is
rendered when the page loads, labelled *"as of this page load"*, rather than
ticking.

## Asking an AI about the one you are stuck on

The prompt column of every workbench has an **Ask an AI** panel. It prepares a
block of text to paste into whichever chat you use — the app itself still talks
to nothing:

```bash
uv run practice context <id>                  # the same text, on stdout
uv run practice context <id> --format json    # the same attempt, as data
uv run practice context <id> --output ask.md  # UTF-8 with LF endings, always
```

What is in it is the attempt **as you have seen it**: the task, every command
you ran and what it printed, the hints you revealed, and the repository as it
stands — including commits no longer reachable from HEAD, which is usually the
thing you are asking about. On top is a prompt asking the model to tutor rather
than answer.

What is *not* in it is the point. Hints you have not revealed, the author's
notes and the list of checks are left out while the attempt is open, and not by
asking the model nicely: the type the text is rendered from has no field for
them. Once the attempt is graded, the verdict and the notes are added and the
same button is a post-mortem
([ADR 0023](docs/adr/0023-the-tutor-context-is-what-the-solver-has-seen.md)).

Three things to know before relying on it:

- **It is a snapshot.** Run another command and the paste is stale.
- **It is not recorded.** The tool cannot know whether you pasted this anywhere,
  so "passed, with a model talking me through it" is scheduled like "passed".
  The grade is yours to correct.
- **It repeats what your commands printed**, and `git push` prints the path of
  the fixture's remote, which has your username in it. Read the paste before you
  send it.

An interview that is still open has no such panel, and `practice context`
refuses it: a model asked for a nudge is a hint by another route.

### Letting the AI fetch it instead

If your AI client speaks the Model Context Protocol, it can read the attempt
itself, and read it again after your next command. The server is an optional
extra, so install it once:

```bash
uv sync --extra mcp
```

Then tell the client how to start it. For Claude Desktop that is an entry in
`claude_desktop_config.json`, with the path to this checkout:

```json
{
  "mcpServers": {
    "swe-practice": {
      "command": "/path/to/swe-practice/.venv/bin/python",
      "args": ["-m", "practice", "mcp"]
    }
  }
}
```

On Windows the interpreter is `.venv\Scripts\python.exe`. For Claude Code it is
one command:

```bash
claude mcp add --scope user swe-practice -- /path/to/swe-practice/.venv/bin/python -m practice mcp
```

**Use the interpreter, not `uv run practice mcp`.** A client keeps the server
alive for as long as the client is open. Started through the `practice` script,
that is a long-lived process holding `practice.exe` open, and Windows will not
replace an open executable — so the next `uv run` after `pyproject.toml` changes
fails for as long as any AI client is running. `python -m practice` never opens
the script.

Keep working in the browser as before, and ask in plain words — or, in Claude
Code, with the prompt the server offers as a slash command:

```
/swe-practice:tutor what did that reset just do?
```

After submitting a kata, a second prompt asks how the solution could be
cheaper. It hands over your code with the cost you declared and the cost the
exercise expects, and asks the model to work out what the code really costs.
The check a submission gets only compares the two declarations and never reads
the code:

```
/swe-practice:improve could this use less memory?
```

The client has three tools:

| Tool | What it returns |
|---|---|
| `get_context` | the same text the **Ask an AI** panel prepares, as of this moment |
| `read_file` | one file from your repository — the working tree's copy, or the committed one at a revision such as `origin/main` |
| `list_attempts` | the attempts you have open, with the current one marked |

**With several attempts open, "this" is the one in front of you.** `practice
start` and `practice resume` mark an attempt as current, and so does bringing
its workbench tab to the front — so with two exercises in two tabs it is the tab
you looked at last. That is the one a tutor is shown when it does not say which,
and an exercise left unfinished no longer turns every question into *which
attempt?*. Submitting does not move it, so *what did I get wrong?* straight
after is answered from the attempt you just finished, with its verdict.

It still asks when nothing says which: several attempts open and none of them
marked. That is the state after you abandon the current one, and it is also
**the first thing you will see after upgrading** — nothing was marked before the
mark existed, and a workbench tab that was already open was drawn without the
script that sets it. Reload the tab, or run `practice resume <id>`; `practice
attempts` shows which attempt is current
([ADR 0026](docs/adr/0026-the-current-attempt-is-a-mark-the-solver-leaves.md)).

**All three read, and there is no fourth.** Letting the tutor run a command is
left out on purpose: it would land in *your* attempt's log, count against your
budget, and be graded as something you did. The server reaches your repository
only through the read-only port the grader uses, and an architecture test stops
it importing anything that could start a process. Everything the paste withholds
this withholds too, because it is the same use case underneath
([ADR 0024](docs/adr/0024-an-mcp-server-that-can-only-read.md)).

## The exercise library

Content is declarative data under `content/` — adding an exercise needs no code,
only its files and a line in `content/curriculum.yaml`
([ADR 0004](docs/adr/0004-content-as-declarative-data.md),
[ADR 0014](docs/adr/0014-a-hand-ordered-curriculum-manifest.md)).

A **variant** is the one kind of exercise that takes no line in the curriculum.
It is a directory under `content/variants/` whose `exercise.yaml` carries a
`variant:` block naming the exercise it is a twist on, and it is offered under
that exercise rather than listed. All eighty-three katas have one and
seventy-nine have a second; the content suite holds each to everything a kata is
held to, requires that the standard problem's reference solution *fails* it —
a twist the standard answer already passes is the same exercise twice — and
fails if a kata is added without one. A kata's second variant is not a harder
copy of its first: Two Sum's are *the list is sorted* and *count every pair*,
and neither answer solves the other.

```bash
uv run practice validate
```

Reports every problem in every exercise in one pass, located to the field, and
exits non-zero if anything is wrong. It executes nothing, so it works on a
machine with no git, and it prints what a passing run does **not** prove. It
also audits the curriculum, which has to name every exercise exactly once, and
`content/tracks.yaml`, whose lists may only name exercises that exist, in an
order the curriculum does not contradict.

```bash
uv run practice fixtures --check
```

Runs every fixture and compares the commit hashes it produced against
`content/fixtures.lock`. CI runs this on Linux *and* Windows, which is how
cross-platform determinism is tested rather than asserted. After editing a
fixture, regenerate with `--write` and review the diff.

```bash
uv run practice gc
```

Reports the attempt workspaces left on disk, and with `--no-dry-run` collects
the orphans — a workspace directory with no corresponding active attempt. A
workspace that is in use is never deleted, and there is no force option; the way
to get rid of one is `practice abandon`.

### Where the content comes from

The katas are standard problems, and where one is widely known the notes say
which. **The prompts, hints, notes, hidden tests and reference solutions are
written for this repository** rather than copied from any site's statement of
the problem ([ADR 0009](docs/adr/0009-ship-our-own-prompts.md)) — which is what
lets a prompt state exactly what the grader checks, and what makes the notes the
product rather than a restatement. The git scenarios have no upstream at all.

### Sending the library to somebody else

```bash
uv run practice pack --out library.practicepack
```

The library becomes one file of about 730 KB, with a manifest listing every file
in it and the sha256 of its bytes. `--kind` and `--difficulty` export a subset,
and a subset is a library in its own right: `curriculum.yaml` and
`fixtures.lock` are regenerated from whatever you selected.

```bash
uv run practice pack --check library.practicepack
uv run practice pack --install library.practicepack --into ~/practice-content
uv run practice up --content-root ~/practice-content
```

`--check` hashes every file against the manifest, then opens the library inside
the pack through the real content repository — two different claims, and the
output tells them apart. Installing is all-or-nothing: nothing is written unless
every digest matches. There is an install step at all because fixtures, test
suites and seed files are read by path from a content root, not through a port
([ADR 0021](docs/adr/0021-content-packs-install-rather-than-mount.md)).

Packs are byte-deterministic — the same library exports to the same file on
Linux and on Windows.

**A pack is not signed, and installing one means running its code.** The digests
catch corruption and truncation, not tampering. Fixtures are bash scripts and
kata suites are Python, and both run as you. Install packs only from people you
would run a script from.

## Security model

The server runs `git` and `pytest` on request, so it is worth being exact about
what guards it.

- **It binds to loopback only.**
- **It refuses any mutating request that cannot prove it came from its own
  page.** Binding to localhost does nothing to stop a malicious site in your
  browser from POSTing to `http://127.0.0.1:8765`; a request carrying neither
  `Origin` nor `Sec-Fetch-Site` is refused too.
- **It checks `Host` against an allowlist**, on reads as well as writes, because
  the first two do not cover DNS rebinding: a hostname rebound to `127.0.0.1`
  makes `Origin` and `Host` agree, and only the hostname gives it away.

What it does **not** have is a security sandbox. Commands you type are parsed,
checked against the exercise's allowlist and run without a shell in a throwaway
directory — a blast-radius boundary that stops an exercise from wandering, not
one that contains hostile code
([ADR 0005](docs/adr/0005-sandbox-via-temp-dirs-and-subprocess.md)). The split
the design rests on is that **fixtures are trusted code and user commands are
untrusted input**, which is why the note on packs above matters. It is a
single-user tool for your own machine; do not expose it on a network.

## Architecture

![Dependencies point inward: the CLI and the web app call the application layer, the application layer and the domain sit at the centre, and the adapters implement the domain's ports.](docs/architecture.svg)

Ports and adapters, with the boundary enforced by a test rather than by a
convention ([ADR 0002](docs/adr/0002-ports-and-adapters-with-an-enforced-boundary.md)).
`tests/unit/test_architecture.py` walks the tree and fails the build on a
violation, and it enforces three narrower rules of the same shape:

- only `adapters/sandbox` may import `subprocess` — the trust split is only a
  split if exactly one place starts a process;
- only `adapters/persistence` and `adapters/sql` may import `sqlite3`;
- only `interface/mcp` may import the MCP SDK, and it may not import an adapter
  or start a process — which is what its "read-only" rests on.

Two rules shape what gets added:

- **A port needs two or more real or test implementations, or it gets deleted.**
  A protocol nothing has had to satisfy has not been shown to work.
- **Deliberate duplication is a pattern here, not a smell.** The aggregate
  refuses to *reach* an impossible state, the schema refuses to *store* one, and
  the adapter refuses to *execute* a disallowed command. Three layers, three
  different jobs.

Grading is 20 pure assertion functions for git over a read-only port and 10 for
SQL over a second one. They live in `domain/` and never shell out, so they are
unit-tested against an in-memory fake in milliseconds; a conformance suite then
proves that fake answers the same questions real git does, which is the only
thing that makes the fast tests evidence about anything
([ADR 0003](docs/adr/0003-grade-git-exercises-by-repo-state.md),
[ADR 0019](docs/adr/0019-sql-drills-as-a-third-exercise-kind.md)).

```
src/practice/
├── domain/        pure data and functions; zero I/O
│   ├── checks/      the 20 git assertions, pure over a read-only port
│   ├── drills/      the 10 SQL assertions, pure over a second read-only port
│   └── scheduling/  SM-2 and FSRS behind one port, and the grade read off an attempt
├── application/   use cases over ports, the kind registry, graph layout, progress,
│                  and the tutor bundle
├── adapters/
│   ├── sandbox/     builds a repository, runs commands in it, opens your editor
│   ├── git/         reads one back: GitRepoQuery, ScenarioGrader
│   ├── kata/        the pytest runner and its grader
│   ├── sql/         seeds a database in memory, runs one answer, grades the result
│   ├── content/     the exercise library, as a directory or as a pack
│   └── persistence/ in-memory stores, and sqlite/ behind the same ports
├── interface/
│   ├── web/         FastAPI + Jinja2 + HTMX; routes, templates, three SVG charts
│   ├── cli/         Typer: the second driving adapter, plus the first-run launcher
│   └── mcp/         a read-only MCP server on stdio: the third, and an optional extra
├── composition.py the single wiring point; the only cross-layer import
└── config.py      where the library, the workspaces and the database live
content/           144 exercises as declarative data
├── curriculum.yaml the one order, in twenty-three sections; validate holds it to covering them all
├── tracks.yaml    the routes you can follow; validate holds their order to the curriculum's
└── fixtures.lock  commit hashes every fixture must reproduce, on any platform
tools/             the one module that opens a socket, deliberately outside the wheel
docs/adr/          architecture decision records
docs/demo/         the captured session, and the script that draws docs/demo.svg
tests/             unit · integration · content · web · e2e · docker (opt-in)
```

`tools/vendor_assets.py` downloads the pinned assets and is **not** part of the
package: the wheel is built from `src/practice` alone, so nothing a user
installs can reach the internet even by accident. The one qualification is the
`mcp` extra, and it is why it is an extra — the MCP SDK carries an HTTP client
in its dependency tree, which the server here never uses, but "nothing installed
can reach the internet" is a claim about what is installed.

## Development

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov --cov-report=term-missing -n 4 --dist loadfile
```

CI runs these on Linux and Windows, followed by `practice validate` and
`practice fixtures --check`. The coverage gate is 90% over `domain/` and
`application/`, where the correctness-critical code lives.

Test selection follows the directory layout under `tests/` — markers are applied
automatically, so `-m unit` gets the fast pure tests, `-m integration` the ones
that touch the filesystem, and `-m content` the library checks over every
exercise on disk.

The full suite takes several minutes, because the content suite really does
build every fixture and grade every reference solution. Locally, use four
workers rather than `-n auto`: every worker spawns its own `git`, `bash` and
`pytest` subprocesses, so more workers than that oversubscribe the machine and
can push a kata past the wall-clock limit the suite grades against.
`--dist loadfile` keeps each file on one worker, which is what lets the content
suite share its workspaces. For one exercise,
`uv run pytest -q --no-cov -m content -k <slug>` takes a few seconds.

Commits follow [Conventional Commits](https://www.conventionalcommits.org/).

## Further reading

- [docs/PLAN.md](docs/PLAN.md) — the design, the phase plan, and a revision log
  of what each phase actually found.
- [docs/adr/](docs/adr/) — twenty-eight decision records, each with the
  alternatives that lost.
- [docs/postmortem.md](docs/postmortem.md) — written at v1.0.0: what the bet
  bought, six things that would be done differently, and what is still wrong.

## License

[MIT](LICENSE). The vendored copies of Monaco Editor (MIT) and htmx (0BSD) keep
their own licences, reproduced in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
