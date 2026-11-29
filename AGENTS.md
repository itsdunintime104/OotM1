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

- The plan page has a **Path to 60** tab: the gap per scene, one current step, the next steps, the levers ranked by size, the parked work and a flaw log. The maintainer holds its link.
- Work only on the current step. While the run queue waits, work only on the first open no-run track. Other work goes to the parked list with its reason. It does not go into the session.
- Before you act, read the current step: its question, its test and its reading rule.
- After a context compaction, or in a new session: read the Path to 60 tab, the task list and the last rows of `docs/experiments.md`. Then continue the current step.
- Each periodic check and each review asks one question first: was the last action on the current step? If not, add a row to the flaw log.

## Every piece of work has a ticket

- Every task, agent brief, workflow lane, queue line and log line names one work-order line: `Ticket: OOT-NN · Path: <id>`.
- The id is the current step (`S1` to `S5`), the first open track (`T1` to `T4`), or `OWNER:<ref>` for a recorded order of the maintainer. An order allows only the tickets its own record names.
- Work with no ticket is not started. A lead that starts an agent or a workflow puts the work-order line first in the brief. An agent that gets a brief with no such line stops and asks for it.
- Every open ticket has exactly one place: a step, a track, a parked row or the plan-upkeep ticket. The page build fails when that is not true.
- The page build writes the machine-readable path state. The run gates read only that state. No script, periodic check or review moves the current step: the lead changes it in the plan data and cites the ledger row that applied the step's reading rule.
- A ticket is In progress only when it belongs to the current step or the first open track, is the maintainer's, or is the plan-upkeep ticket.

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
- A queue line carries the path id and the ticket. The runner refuses a run when the pair is not the current step's, when the run's reading rule was not registered before the run, or while the maintainer's pause is set. Only the maintainer's word removes the pause.
- A host goes into the game app only through the install script, with its file, hash and ticket registered. A host build names its ticket the same way. The maintainer's play host needs no ticket.
- After each test, put the run settings and the save back.

## Records

- One row per experiment in `docs/experiments.md`, written before its logs are deleted.
- Take every time stamp from the clock (`date`) when you write it.
- A faster frame with missing objects is not a result.

## Git

- Never push to `main`. Docs and experiment rows go to `experimental` by pull request.
- One fresh review and passing checks before a merge.
- No local paths, user names or email addresses in any file, commit or pull request.
