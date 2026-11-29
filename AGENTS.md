# Rules for AI sessions in OotM1

These rules apply to every session that works on Ocarina of Time performance in this repository.

## The goal

Ocarina of Time on an M1 Max holds a real 60 fps at a 1920x1080 scene, 2560x1440 output, docked, render scale 1.0. No dynamic resolution, no handheld mode. Generated frames do not count as real frames.

Done means, in Kakariko, the Castle Town market and Hyrule Field:

- A median frame of 16.67 ms or less over 5 minutes.
- At most 10 late frames per 1,000.
- No frame over 50 ms after the first visit to an area, read in the 18,000-frame window defined under Runs.
- The same picture as the build before, and no GPU error line in the log.

## The plan leads

- The plan page has a **Path to 60** tab: the gap per scene, one current step, the next steps, the no-run tracks (work that needs no game run, in the fixed order T1 to T4), the levers ranked by size, the parked work and a flaw log. The maintainer holds its link.
- Three kinds of work are allowed: the current step; the first open no-run track; and work under a recorded order of the maintainer. Plan upkeep is such an order: ticket OOT-83 covers the periodic checks, the reviews, the audits and the plan changes. Other work goes to the parked list with its reason. It does not go into the session.
- Game runs serve the current step only.
- Before you act, read the current step: its question, its test and its reading rule.
- After a context compaction, or in a new session: read the Path to 60 tab, the task list and the last rows of `docs/experiments.md`. Then continue the current step.
- Each periodic check and each review asks one question first: did the last action carry a work-order line that the next section allows? If not, add a row to the flaw log.

## Every piece of work has a ticket

- Every task, agent brief, workflow lane and queue line names one work-order line: `Ticket: OOT-NN · Path: <id>`. The work log has one line per run, host install and host build; each line carries the same two values.
- The id is the current step (`S1` to `S5`), the first open track (`T1` to `T4`), or `OWNER:<ref>` for a recorded order of the maintainer. An order is one line in the order list kept with the run harness: a ref, the date, the maintainer's words and the tickets the order covers. `OWNER:<ref>` allows only those tickets.
- Work with no ticket is not started. A lead that starts an agent or a workflow puts the work-order line first in the brief. An agent that gets a brief with no such line stops and asks for it.
- Every open ticket has exactly one place: a step, a track or a parked row. OOT-83 is the one exception; it is its own place. The page build is the script that turns the plan data into the plan page. It fails when a ticket has no place or two places.
- The page build also writes the path state: one small file that names the current step, the first open track, their tickets and the open tickets. The checks before a run, a host install and a host build read only that file. No script, periodic check or review moves the current step: the lead changes it in the plan data and cites the ledger row that applied the step's reading rule.
- A ticket is In progress only when it belongs to the current step or the first open track, is the maintainer's, or is OOT-83.

## Method

1. Measure first. A lever with a measured ceiling under 0.3 ms gets no build.
2. Work the biggest lever first, by measured size and confidence.
3. Write the reading rule (which result means what) in the ledger before the run.
4. No verdict without the GPU clock logged and equal on both sides. Separate runs: at least 3 alternated runs a side. In-run A/B: at least 3 runs, each with at least 10 blocks a side. Read GPU time, not frame time.
5. Change one lever at a time.
6. Two failed attempts on one lever send it back to diagnosis. No third variation, no retry loop, and no guard or special case that hides a symptom.
7. Diagnosis uses evidence in this order: stored logs and the GPU profile, the clock log, reverse engineering of the game and the host, a Metal capture.
8. A profile gap before a render pass includes that pass's vertex work, because the pass start stamp is written after the vertex stage. Do not call that gap idle.
9. Every claim cites a log line, a file line or a ledger row. Mark a claim you have not checked as a guess.

## Runs

- Done setup (owner, 29 Nov; it replaces the earlier Dell rule in `docs/experiments.md`): the built-in screen with the lid open, fullscreen. The screen is a 120 Hz variable-refresh screen; in fullscreen the host sets it to a fixed 60 Hz. Then docked mode, output height 1440, render scale 1.0, no dynamic resolution.
- Kakariko is read from the heavy-view save with Link standing still. The market and the field are read on their routes.
- A hitch is a frame over 50 ms in the measured window: from the end of the load, 18,000 frames, with the window visible and no player input. A run with player input is void.
- Runs start only through the run queue, and only when the Mac has been idle for 10 minutes and the game is closed. Never build while the game runs.
- A queue line carries the path id and the ticket. The runner refuses a run in three cases. One: the pair is not the current step and one of its work tickets. An owner order cannot start a run; the lead moves the current step first. Two: the run's reading rule is not registered. Registered means a rule file and a registry line with the file's hash, both written before the run, beside the ledger row of Method 3. Three: the maintainer's pause is set. The pause is a file in the run harness that every run, install and build script checks. Only the maintainer's word removes it.
- A host goes into the game app only through the install script, with its file, hash and ticket in the host list. A host build names its ticket the same way. The play host, which the maintainer plays on between tests, needs no ticket.
- After each test, put the run settings and the save back.

## Records

- One row per experiment in `docs/experiments.md`, written before its logs are deleted.
- Take every time stamp from the clock (`date`) when you write it.
- A faster frame with missing objects is not a result.

## Git

- Never push to `main`. Docs and experiment rows go to `experimental` by pull request.
- One fresh review and passing checks before a merge.
- No local paths, user names or email addresses in any file, commit or pull request.
