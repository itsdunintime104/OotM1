# OotM1: experiment ledger

One row for each thing that was tried, from 10 Nov 2026 on. The page answers one question: was this tried before, and what came out?

- Machine: MacBook Pro with M1 Max, 32 GB. Goal: 60 frames a second, which needs 16.67 ms a frame.
- The story behind the rows is in [results.md](results.md). This page is the list.
- Times are frame times unless the row says otherwise.
- Many runs sit at the display's limit of 16.67 ms. There the frame time cannot show a gain, so the rows also give GPU time.

## How to read a row

| Verdict | Meaning |
|---|---|
| Kept | On by default, or in the tested settings |
| Off | In the code behind a switch that is off |
| Closed | No gain, a wrong picture, or against the tester's rules. Do not repeat it without new evidence |
| Open | Not decided. The row says what is missing |
| Diagnostic | A measurement tool. It changes nothing by itself |

The column "Basis" says where the number comes from:

- **digest**: computed again on 20 Nov from the run digest in [`data/`](data). The row names the log or the runs.
- **record**: copied from the notes written at the time of the test. Not computed again.

Three terms:

- Display tick: one refresh of the 120 Hz screen, 8.33 ms. A frame at 60 frames a second stays for 2 ticks.
- Summed GPU time: the sum of the GPU times of a frame's command buffers. It is larger than the frame time.
- Residency commit: the step that makes new GPU memory usable. It is slow when the Mac is short of memory.

## The run digest

The raw run logs are not in this repository, and most of them were deleted on 20 Nov to free disk space. Three small tables keep what the rows need:

| File | Content |
|---|---|
| [`data/runs.tsv`](data/runs.tsv) | One line for each run that has a per-frame table: frames, frame time (median, 95th and 99th percentile), GPU span, summed GPU time, draws |
| [`data/ab_phases.tsv`](data/ab_phases.tsv) | Every line the host printed for a block of an in-run A/B test: GPU time, frame time, passes |
| [`data/logs.tsv`](data/logs.tsv) | One line for each log: date, size, GPU error lines, final picture size, the switches that alternated |

- A summary line counts gameplay frames only: from frame 4,500 on, with more than 1,500 draws.
- "main thread" in `runs.tsv` is the host thread that translates the game's commands.
- An A/B run turns its switch on in every second block. In `ab_phases.tsv` the `label` column names the switch that is on in a block, and `base` means off.
- Three logs label every block `base`: `run_smallab`, `run_meshdrop` and `run_meshnofs`. Their switch is on in the odd blocks.
- An A/B number is the median over the blocks from block 4 on.

## Rule for new work

Every experiment gets a row here before its logs are deleted. A row needs: the date, what was changed, the switch, the runs, the numbers of both sides, and a verdict.

Before a log or a per-frame table is deleted, add it to the digest in `docs/data`:

```
python3 -I tools/run_digest.py docs/data <folder with the logs and the per-frame tables>
```

The two sides of an in-run A/B come from the digest, also after the log is gone:

```
python3 -I tools/ab_median.py docs/data/ab_phases.tsv <log name> <first block> <last block>
```

`tools/runsum.py` gives the one-line summary of a per-frame table, and `tools/bysize.py` the GPU encoder time of a log by render-target size.

## 10 and 11 Nov: from 28.0 ms to about 18 ms

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| 120 Hz display link | `DM_PRESENT_LINK=2` | Part of the gain from 28.0 to 18.7 ms. Not separated | Kept | record |
| Shaders read global memory at Metal's own addresses | upstream pull request 1833 | GPU time 22.66 to 20.62 ms a frame | Kept | record |
| MetalFX takes the game's own upscaler | upstream pull request 1951 | Removes a compute chain of 3.2 ms a frame | Kept | record |
| Encode ahead | `DM_NVN_PREENCODE` | Part of the gain from 28.0 to 18.7 ms. Not separated | Kept | record |
| Border corrections compiled out | upstream pull request 1929 | Not measured here | Kept | record |
| Early depth tests from the shader's flag | upstream commit `a888e668` | Not measured here | Kept | record |
| One command allocator for a frame's submissions | upstream commit `fd8188c9` | No allocator wait any more. Hitches remain (2 in 3,600 frames), so the allocator was not their cause | Kept | record |
| Render scale 0.75 | upstream pull request 1903 | 16.7 to 17.4 ms: holds 60 | Closed: the tester rejected the softer picture | record |
| GPU overlap, first form | `DM_NVN_SYNC_LAG` | 18.1 against 18.4 ms, and the picture flashed | Closed, see 18 Nov | record |
| Every pass waits for the pass before (measurement) | `DM_NVN_BARRIER` | 18.1 ms against 15.9 to 16.1 ms. The 80 passes that start without a full wait save about 2.1 ms. This gain was already in the host | Diagnostic | record |
| Passes after texture copies start without the full wait | `DM_NVN_COPY_SEAM` | Never acted: the game makes 2 texture copies a frame | Closed | record |
| The same for gaps with compute dispatches | `DM_NVN_COPY_SEAM`, `DM_NVN_SEAM_DISPATCH` | GPU time of a frame 16.8 ms off, 17.2 ms on. It opened about 5 gaps a frame | Closed | record |
| The host's pass merging | `DM_NVN_TBDR=1` | No gain, more long frames, wrong water | Closed | record |
| Search for slow shader translation in the costly passes | reading | No fault found | Closed | record |
| Fewer or merged submissions, encode thread on or off, GPU clock held at the top | several | No change | Closed | record |
| Wait before the second half of the main pass | `DM_NVN_MDX_SEAM` | The gap stays about 1 ms. 16.68 ms off, 16.75 ms on. Summed GPU time 24.59 against 26.19 ms | Closed | record; digest, log `1111_2152_mdx_seam_self` |
| Async compute window | `DM_NVN_ASYNC_CS` | Mean 16.76 ms on, 16.98 ms off. Picture correct. Medians: 16.70 ms off, 16.64 ms on | Kept | record; digest, log `1111_acs_ab2_self` |
| Frame generation, 30 + 30 | `DM_MFX_INTERP` | Stable. No logged numbers | Off | record |
| Frame generation, Uncapped and 60 + 60 | `DM_MFX_INTERP` | Real frames fell from about 41 to between 32 and 36 a second. 60 + 60 was not held: the real frame took 17.0 to 19.4 ms | Off: needs a real frame under 16.7 ms | record |

## 12 Nov: scene changes, the opening movie, the city

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| Placeholder for texture slots the game has freed | `DM_NVN_POOL_RETIRED=1` | Worst host CPU a frame 68.7 to 8.3 ms. No block with a median over 20 ms (was 6) | Kept | record |
| One base pipeline for each set of mesh shaders, built before the first frame | `DM_NVN_MESH_SETS` | 31 builds and 7.9 s of freezes in a long play. After this and the next row: no mesh pipeline built at a draw | Kept. Needs a list made from the game's files | record |
| One fixed name for byte-identical shader libraries | `DM_NVN_LIB_TWINS` | Bases compiled at a start 58 to 0. Prepare step 7.1 to 4.6 s | Kept. Needs a list made from the game's files | record |
| Opening movie decoded on its own thread | host change | Pauses over 50 ms: 31 to 55 per 600 pictures before, 1 to 6 after | Kept | record |
| Browsers and a chat app closed during play | none | GPU waits between command buffers fell from 4.4 to between 0.2 and 0.42 per 1,000 frames | Open: memory pressure is likely, not proven | record |
| Attachment loads skipped when the first draw covers the target | `DM_NVN_LOAD_ELIDE` | The safe form skips none: 82 of 86 candidates draw a full-screen triangle with no position attribute | Off | record |
| The same without the safety check (measurement) | `DM_NVN_LOAD_ELIDE_UNSAFE` | Loads 304 to 268 MB a frame. First reading, 2 clean blocks: GPU median 15.67 to 15.37 ms. All 11 blocks a side: summed GPU time 16.59 ms off, 16.91 ms on, and 16.67 ms on both sides | Closed: no gain shown | record; digest, log `1113_run13_ab_unsafe_short` |
| 4K output | launcher setting | Costs frames in the field. No number kept | Closed for tests: they stay at 2560 x 1440 | record |

## 13 Nov: host CPU at scene changes, pacing, frame generation

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| Per-pool index for shared textures, pool index kept sorted | host change | Unit tests: take-over 47 to 0.51 µs, texture lookup 40.5 to 1.28 µs, pool index sort 77 to 1.5 µs. In play: calm median 16.66 ms as before, and the first market load is as slow as before (737 + 395 ms) | Kept | record |
| Round 2 of small CPU fixes on the translating thread | host change | Estimate from a profile: about 1.0 ms a frame in busy frames, 0.7 ms in calm play. Play median 16.6 to 17.0 ms as before | Kept | record |
| Queue state switched by pointer, not copied | host change | Estimate 0.3 to 0.45 ms a frame from a trace | Kept | record |
| Upload staging memory shrinks again after a load | host change | Before: about 0.45 GB stayed held after a load. No number after | Kept | record |
| Identical re-encodes of draw arguments skipped | counters only | 6.5 identical re-encodes a frame. Too few | Closed: not built | record |
| Early hand-over of encoded blocks to the encode thread | `DM_NVN_REC_EARLY` | Before: the drain blocked 1.4 to 1.7 ms a frame. No number after | Kept | record |
| Cheaper pool finalize | host change | Before: 4,857 calls, 1.17 s in one run. No number after | Kept | record |
| Pipeline prediction never compiles on the submit path | host change | Fight spikes of 280 to 460 ms. Predictions about 800 to 0.8 ms a window | Kept | record |
| Upload sources kept between loads | host change | Worse: 4,058 MB held, residency commits 1,166 against 541 ms | Off | record |
| Shared textures dropped when idle | `DM_NVN_ALIAS_IDLE_DROP` | No number kept | Open: effect not measured | record |
| Real frames held for their period on the 120 Hz link | `DM_NVN_LINK_HOLD` | First reading: mean 16.84 ms on, 17.29 ms off, with a scene that differed. Three more runs, off and on: 16.69 and 16.93, 16.80 and 16.83, 17.46 and 17.13 ms | Closed: no steady difference. `DM_PRESENT_HOLD2` replaced it | record; digest, logs `1113_fg_off_2648fe5`, `1113_grass_gpuprof`, `1113_run17` |
| Frame generation: hold capped, GPU time judged by the real span | host change | Steady 30 + 30: median 33.33 ms, 0 hold changes in the field (was 17 to 30) | Off: the tester found locked 30 + 30 choppy | record |
| Real-time frame step | `DM_FPS_REALTIME` | Game speed 0.970 to 0.991 of real time at about 43 real frames a second | Open: one counter in the game still rounds the step | record |

## 16 and 17 Nov: pacing, several threads, conditional rendering

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| Deferred pass merge | `DM_NVN_PASS_DEFER`, from upstream pull request 2441 | Field, 13 blocks a side: 20.71 ms off, 20.78 ms on. Summed GPU time 20.36 against 20.39 ms | Closed | digest, log `run_pd2441_field` |
| The translating thread does not wait for the encode thread after each batch | `DM_NVN_DRAIN_LAZY=1` | Translating thread 13.1 to 10.4 ms. Side effect: frames shown for 1, 2 or 3 display ticks went from 6 / 1,713 / 6 to 241 / 1,277 / 246. Frame time 16.72 ms off, 16.73 ms on | Kept, only together with the next row | record; digest, log `run_f10_ab` |
| Every frame stays on screen for its full time on the 120 Hz link | `DM_PRESENT_HOLD2=1` | Frames not shown for exactly 2 ticks 31.4 to 6.5 per 1,000 in the market. It adds 8.3 ms of delay by design | Kept | record |
| Translation on several threads | `DM_NVN_PAR` and its workers | Median 17.0 to 18.3 and 18.8 ms. Late frames 59 to 106 per 1,000 became 234 to 327 | Closed | record |
| Conditional rendering decided on the GPU | `DM_NVN_RC_GPU`, self-check `DM_NVN_RC_GPU_CHECK` | The fault it fixes: in the city 414 of 513 conditional blocks a frame were drawn because the result was not back. Self-check: 5,792,396 draws, 0 wrong. A/B in play: summed GPU time 22.87 ms off, 21.70 ms on. Frame time 16.68 and 16.70 ms, at the limit | Kept | record; digest for the A/B, log `run_play_h16b` |
| Two earlier forms of that fix: a block with no result yet is drawn through indirect draws, or reads its last known result | `DM_NVN_RC_LATE`, `DM_NVN_RC_LAST` | Summed GPU time: 18.57 ms off and 19.34 ms on, and 18.86 ms off and 19.45 ms on. Frame time at the limit on both sides | Off: `DM_NVN_RC_GPU` replaced them | digest, logs `run_play_h14`, `run_play_h15` |
| The translating thread polls every 0.1 ms, not every 1 ms, at the game's event waits | `DM_NVN_EVT_FAST` | 17.59 ms off, 17.90 ms on. Summed GPU time 20.91 against 21.49 ms | Off: slower with it on | digest, log `run_play_h13b` |
| Host compute jobs join the open copy pass, and late clears | `DM_NVN_COPY_MERGE`, `DM_NVN_CLEAR_LAZY` | Four states in one run: off 17.09 ms, late clears 17.10 ms, copy merge 17.15 ms, both 17.16 ms. Summed GPU time 24.59 to 24.67 ms in all four | Off | digest, log `run_s3k1` |
| One frame in flight before the fence fix | `DM_NVN_SYNC_LAG=0, 1, 2` | 17.36, 17.34 and 17.29 ms: no change. The game's wait moved from one call to another | Closed. See 18 Nov for the fixed form | record |
| A 128 x 128 probe render and its filter chain not drawn (measurement) | `DM_NVN_SKIP_SMALL=128` | Smaller scene: 16.38 to 15.95 ms, GPU busy time 11.0 to 10.0 ms | Diagnostic | record |
| A memory pool the game creates and frees most frames | counters only | 0.2 to 0.3 ms of CPU a frame, no GPU cost seen | Closed: not built | record |

## 18 and 19 Nov: the full scene size

The numbers of these rows are explained in [results.md](results.md), section "Results of 17 to 19 Nov".

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| Is the scene size set by the GPU time the host reports? | `DM_NVN_TSFLAT`, `DM_NVN_GPU_TS=submission` | The scene stayed 1536 x 864 with the reported load at 0 | Closed: it is not | record |
| The host reports the top graphics level | default; `DM_GFX_SCALE=1` gives the old level | Scene 1536 x 864 to 1920 x 1080. 17.33 to 19.84 ms, GPU span 16.53 to 19.53 ms | Kept on `experimental` | digest, runs `tsbase`, `t0` |
| The lower graphics level as the answer | `DM_GFX_SCALE=1` | 17.33 ms, against 19.84 ms at the top level | Closed: the tester wants the full scene size | digest, runs `tsbase`, `t0` |
| One frame in flight, smaller scene, with the fence fix | `DM_NVN_SYNC_LAG=1` | 17.39 to 16.71 ms. Frames over 17.5 ms 45.6 % to 2.1 %. Picture not checked | Open at this size | digest, runs `mlag0`, `mlag1` |
| One frame in flight, full scene | `DM_NVN_SYNC_LAG=1` | 19.18 ms to 17.11 and 16.57 ms, with a wrong picture and GPU errors | Closed | digest, runs `base4`, `lag1g`, `lag1h` |
| The same, with the uniform data copied when the game submits | host change in the patch, with `DM_NVN_SYNC_LAG=1` | 18.91 against 19.18 ms: inside the spread between equal runs. Grass and leaves still wrong | Closed | digest, runs `base4`, `snapl` |
| Which buffers does the game rewrite in place, and when? | `DM_NVN_BUFLOG`, `DM_NVN_LAG_COPY`, `DM_NVN_SUBWATCH` | The game writes its per-frame buffers after it presents: 285 writes after a present, 2 before | Diagnostic | record |
| Cost of the small passes | `DM_NVN_SKIP_SMALL` | 19.12 to 17.84 ms. Summed GPU time 27.76 to 25.78 ms | Open: a join is not built. Upstream measured 0.52 ms for a join of 14 passes in another game | digest, log `run_smallab` |
| Read-only storage buffers through Metal's constant address space | upstream pull request 2889 | 18.66 to 18.92 ms without, 18.82 to 19.00 ms with | Closed | digest, runs `scA10` to `scA12`, `scB10` to `scB12` |
| Cost of the task and mesh draws | `DM_NVN_SKIP_MESH=1` | 19.54 to 16.62 ms, the display's limit. Summed GPU time 28.12 to 23.40 ms | Open: the next lever | digest, log `run_meshdrop` |
| Cost of their pixels only | `DM_NVN_SKIP_MESH=2` | 19.61 to 19.49 ms. Summed GPU time 28.22 to 27.47 ms | Diagnostic | digest, log `run_meshnofs` |
| MetalFX temporal upscaler from a public branch | not built | It draws the scene below the full size | Closed: against the tester's rule. Not built | record |

## 28 Nov: test setup check before the baseline

| Tried | Switch or source | Result | Verdict | Basis |
|---|---|---|---|---|
| Kakariko baseline, current host, full scene size | default play settings | 33.37 and 33.35 ms (two runs), GPU span 29.41 and 29.66 ms, 841 to 871 late frames per 1,000. On 18 Nov the same scene had a GPU span of 19.53 ms (its 19.84 ms frame time is not a pacing reference: the window was covered 9 times) | Open: not a baseline. The setup differs from 18 Nov (rows below); why the GPU span is 1.5 times as long is open | digest, runs `t0_k1`, `t0_k1b`, `t0` |
| The same with the diagnostics host, switches off | host with the capture, MetalFX stamp and mesh-draw-cost switches, all off | 33.36 and 33.35 ms, GPU span 29.72 and 29.78 ms: 0.12 to 0.31 ms higher than with the baseline host | Open: not measured. The capture switch (`DM_NVN_GPUPROF=every:50`) was on for both hosts, 2 runs a side, and frames were held at 33.3 ms | digest, runs `d1_k1`, `d1_k1b`, `t0_k1`, `t0_k1b` |
| Was it the load of other programs? | runs held until the 1-minute load was under 6 | 33.35 ms at load under 6, same as at load 16.8. The game had 83 % of the GPU's time; the next process 4.5 % | Closed: not load, not another GPU user | digest, runs `t0_k1`, `t0_k1b`; record: GPU time per process, `cron_log.md` |
| Same passes against 18 Nov | per-pass GPU time, Kakariko | First read as 2.0 times as long. That summed a shared end time over chained tiny passes, against a one-frame small-scene table. By each pass's own time: compute and copy 1.48x, 1600 x 1600 1.49x, 2400 x 2400 1.38x, small passes 0.84 to 1.18x | Diagnostic: a tool fault in the first reading. The heavy passes stretch about 1.38 to 1.49x; the cause is open (the GPU clock in the game was measured in run `t0_k2`: median 750 MHz) | record: a review's reading of each pass's own time, 18 Nov pass table against run `t0_k1b`; the ratios are not saved as a file |
| Raw GPU rate | a compute kernel of 16 independent FMA chains | 3.2 to 4.4 TFLOPS, about a third of the chip's peak (about 10.6). Cause open at the time: load, other GPU users, Photos analysis and a macOS update ruled out; the 90 W adapter not confirmed | Closed: the low rate was the probe's own loop overhead (rows below). The first verdict of this row is replaced | record: probes `fma2`, `fma3`, `gpuwatch.log` |
| Was it the power adapter? | 140 W Apple adapter in place of the 90 W one, same probe | On 140 W: 3.33 to 3.59 TFLOPS (4 runs), 4.23 at 18:25, and 4.2 to 4.4 during the powermetrics check. On 90 W: 3.24 to 4.41 (16:10 to 18:10) | Closed: the adapter does not change the probe rate. Not tested in a game run. The low probe rate is the probe's own loop overhead (row below) | record: `gpuwatch.log`, probe `fma3` at about 18:24 |
| Which screen did the runs use? | the run logs, against 10 Nov | 28 Nov: lid closed, an external 3840 x 2160 screen in a scaled 2560 x 1440 mode (drawn at 5120 x 2880) at a fixed 60 Hz ("screen at 60 Hz", "frame latency 1 (fullscreen, fixed refresh)"). 18 Nov, the reference: screen not recorded (window covered). 10 Nov: built-in screen, variable refresh at 120 Hz | Open: the run settings use display-link mode 2, which waits 2 refreshes a frame, so every frame takes 33.3 ms on this screen (rows below). In run `t0_k2` the GPU ran at a median 750 MHz while 94 % busy; whether that 33.3 ms deadline holds the clock low is open. Next: link mode 1 against 2 on a lit, unlocked screen, with the clock logged | digest, run `t0_k1b`; record: `t0_k1b.setup`, `t0_k2.setup`, 10 Nov frame-generation check |
| Is the GPU held below its clock? | `powermetrics` GPU sampler for 6 s while the probe runs (owner, sudo) | 1296 MHz, the top clock, 100 % of the active time; about 32 W; the probe reads 4.2 to 4.4 TFLOPS at the same time | Closed for the probe: the GPU reaches its top clock. The in-game clock was measured in run `t0_k2`: median 750 MHz (row below). 4.2 to 4.4 TFLOPS is normal for this kernel, so the earlier "a third of peak" verdict was wrong | record: `powermetrics.txt`, `gpuwatch.log`, 28 Nov 18:27 |
| Why did the first probe stop at 4.3 TFLOPS? | probe variants: 4 to 64 chains, 1 to 32 FMA groups per loop pass, threadgroups 64 to 1024 | 16 FMAs per loop pass: 3.59 TFLOPS. 128 FMAs per pass: 9.22 to 9.71 TFLOPS with 4 to 64 chains and any threadgroup size. An independent check: the same kernel with its outer loop unrolled 8 times reads 10.27 TFLOPS with the same output | Closed: the first probe measured its own loop overhead. The GPU reaches 87 to 97 % of its 10.6 TFLOPS peak | record: `fma4_variants.txt`, `agent_results.txt` |
| Is the 28 Nov frame GPU-bound? | the A/B phase lines of run `t0_k1b` | Title screen (phase 0, 2.7 passes a frame): GPU 12.77 ms. Kakariko (phases 9 to 23, about 120 passes): GPU sum p50 36.7 to 40.6 ms, GPU span p50 29.66 ms against 19.53 ms on 18 Nov; summed GPU time p50 40.25 against 29.29 ms; frame p50 33.33 to 33.38 ms. The log: "screen at 60 Hz", "frame latency 1 (fullscreen, fixed refresh)" | Diagnostic: under the run settings' link mode 2 the GPU span is about 29.7 ms and every frame takes 33.3 ms (2 refreshes). Free-running, the span is about 18.5 ms (rows below), so 29.7 ms is the state under that cap, not the cost of the frame. A first reading that used the title-screen line was wrong | digest, run `t0_k1b`, log `t0_k1b`, run `t0` |
| What clock does the GPU run in the game? | `powermetrics` GPU sampler, 1 s, during Kakariko run `t0_k2` (235 samples). The run started at load 11.99 with the load gate raised (the gate showed no effect: `t0_k1` ran at 16.8 and `t0_k1b` under 6, both at 33.3 ms) | GPU active 94.2 % (median), clock median 750 MHz (625 to 959; mostly the 648 and 778 MHz states, under 1 % at 1296), GPU power 5.2 W. The run: frame p50 33.36 ms, GPU span 29.62 ms, main thread 15.62 ms | Open: the GPU is nearly fully busy but held near 58 % of its top clock. 1296/750 = 1.73, against a GPU span 1.5 times the 18 Nov one. Under a compute probe the same GPU runs 1296 MHz at 32 W, so the limit is how the system sets the clock in the game, not the hardware | digest, run `t0_k2`; record: `powermetrics_game.txt`, 28 Nov 18:53 to 18:57 |
| Is the 28 Nov host the 18 Nov reference host? | sha-256 of the stored hosts | The 18 Nov reference run `t0` used host T0-348ea217 (sha 93a12f0acdd6, stored 18 Nov 09:00). The 28 Nov runs used host a0950904c359 (stored 18 Nov 23:59, built from 04811a634b7f with local changes). Same shader chain ecd50c4193cc | Not the same binary. A host change between the two runs stays possible as a cause of the GPU span growth | stored hosts in engine/local/fast, night notes 18 Nov 09:10 |
| Did the run settings change between 18 and 28 Nov? | the env backups of 16 Nov and 28 Nov | Same keys except the GPU hidden-object fix lines (on 28 Nov; the 18 Nov run also ran its self-check). Both set DM_PRESENT_LINK=2. The 18 Nov run log was not kept | Link mode 2 was set on both days. The 18 Nov run had its window covered 9 times, so it most likely ran free in rescue mode 0, as the locked-screen runs of 28 Nov did (frame 18.7 to 18.9 ms, span 18.3 to 18.6 ms against its 19.84 and 19.53 ms). Its screen and clock are unknown | env.owner.bak6 (16 Nov), env.owner.bak7 (28 Nov) |
| Does the display-link mode change the Kakariko frame? (first try) | DM_PRESENT_LINK 1, 2 and 0 on host T0, six runs, 28 Nov 19:14 to 19:38 | Void: the screen was locked from 19:00:02 and the window covered, so every run lost the display link and fell to free-running, whatever the mode. Frame p50 18.73 to 18.88 ms, GPU span p50 18.31 to 18.58 ms, sync wait about 10 ms, in all three modes | No verdict on the link mode. Kept as the free-running state: the GPU span without the 33.3 ms cap is about 18.5 ms, near the 18 Nov 19.53 ms. The runner now drops keys a run sets, wakes the display and voids a dark-screen run; since 19:42 it also skips a locked screen and judges every run's validity from its log | runs `t0_klink1a`, `t0_klink2a`, `t0_klink0a`, `t0_kw1a`, `t0_kw2a`, `t0_kw0a`; lock time from `ioreg` CGSSessionScreenLockedTime (19:00:02); judge of the critic review, 28 Nov 19:32 |
| How much CPU does the replay thread use in Kakariko? (OOT-65) | per-frame fields @sub_cpu_ms, @sub_wall_ms, @sub_instr, @proc_cpu_ms of the 11 stored 28 Nov TSVs, gameplay frames as runsum.py defines them | Capped at 33.3 ms (5 runs, hosts T0 and D1): CPU p50 12.6 to 12.8 ms, p99 14.6 to 17.0; wall p50 15.4 to 15.6 ms; about 88 M instructions a frame. Free-running (6 runs, screen locked): CPU p50 12.1 to 12.6 ms, p99 16.8 to 17.6; wall p50 14.1 to 14.7 ms; about 90 M instructions. @wait_ms and @pq_wait_ms are 0 | The replay thread does the same work in every pacing state: a second limit. Its p99 is over the 16.67 ms budget in 1 of the 5 capped runs (14.6 to 17.0 ms) and in all 6 free-running runs (16.8 to 17.6 ms). About 2 to 3 ms of its wall time is not CPU time. The 18 Nov 10.4 ms cannot be read again (its TSV was not kept); the host pair on a lit screen decides it | stored TSVs in campaign/runs, script replay_cpu.py, 28 Nov 19:55 |
| Where does the replay thread spend its time? (OOT-65) | `/usr/bin/sample` 15 s at frame 6000 of DIAG run `t0_prof1` (Kakariko, host T0, screen locked), 2,598 samples of the thread "NVN queue replay" | 36 % wait in `rec_drain_at` under `mtl_sub_commit`: at each commit the replay waits for the encode thread. 4.8 % idle for the game's next submission. Locks: 74 samples in `nq_worker`, 70 in `mtl_sub_commit`, 25 in `fb_prepare`, 10 in `encode_args_`. The rest is spread over host functions, the largest `nvn_hm_get` 3 %, `mtl_exec`, `pool_find`, `fb_prepare`, `draw_`, `_qsort` about 1.3 to 1.7 % each | Open: the drain wait is the largest single cost. `DM_NVN_DRAIN_LAZY` (off by default) removes it; in-run A/B queued. Content differs from the other locked runs (2,704 against about 3,005 draws) | sample file `t0_prof1.sample.txt`, 28 Nov 19:56 |
| Does the lazy drain shorten the replay thread on 28 Nov? (OOT-68) | `DM_NVN_DRAIN_LAZY=ab` with `DM_AB=300`, in-run A/B, DIAG runs `t0_lazyab1` and `t0_lazyab2` (Kakariko, host T0, screen locked); blocks of the profiler's sample dropped | Paired, lazy minus base, neighbouring blocks: replay wall -2.23 ms (17 pairs) and -2.37 ms (16 pairs); replay CPU -0.73 and -0.16 ms; GPU span 0.00 and +0.14 ms; frame time 0.00 and +0.16 ms. Red pre-encode-hold lines: 2 and 1, as in base runs (`t0_k2` 2, `t0_kw0a` 1) | Kept for replay-thread time. The verdict rule set before the runs: wall -1 ms or more (met), CPU equal within 0.5 ms (met in run 2; run 1 fell 0.73 ms), span unchanged (met). Not a default yet: its pacing on a lit 60 Hz screen is not checked (on the 120 Hz link it made frames show for 1 or 3 ticks) | TSVs and logs of both runs, script ab_lazy.py, 28 Nov 20:08 |
| Where does the replay thread spend its time with the lazy drain on? (OOT-65, OOT-68) | `/usr/bin/sample` 15 s, DIAG run `t0_prof2` (`DM_NVN_DRAIN_LAZY=1`, Kakariko, host T0, screen locked), 3,310 samples of the replay thread | The wait in `rec_drain_at` is gone. 43.6 % idle in `nq_worker` for the game's next submission; 4.4 % on locks (94 samples in `mtl_sub_commit`); no host function over 3 %. Outside the profiler's pause: replay wall p50 11.4, p95 16.4 ms; GPU span p50 17.1, p95 17.9 ms, 87.5 % of frames over 16.67 ms | With the lazy drain the GPU is the limit in Kakariko; more replay-thread work does not move the frame now. Profile runs give no usable tails (the profiler's pause reaches p99 112 to 165 ms) | sample file `t0_prof2.sample.txt`, 28 Nov 20:13 |
| Castle Town market, first look, and the lazy drain there (OOT-42, OOT-68) | DIAG run `t0_mlazyab1` (market, host T0, screen locked, free-running), `DM_NVN_DRAIN_LAZY=ab` with `DM_AB=300`, to frame 12,000 | Whole run: frame p50 17.13 ms, GPU span p50 16.86 / p95 17.76 ms, replay wall p50 13.78 / p95 16.24 ms. Lazy drain, paired over 17 block pairs: replay wall -1.68 ms, CPU +0.06 ms, GPU span +0.25 ms; the lazy blocks drew about 320 more draws. Profile: the drain wait 99 of the replay thread's samples (base blocks), idle for the game 943 | The market sits about 0.2 ms over budget at the GPU median, free-running; not a baseline for the done check (screen locked). The lazy drain shortens the market's replay thread too (rule met: wall -1 ms or more, CPU within 0.5 ms) | TSV, log and sample of `t0_mlazyab1`, script ab_lazy.py, 28 Nov 20:19 |
| Fixed GPU cost per mesh draw, in-run (OOT-56) | Host D1, `DM_NVN_SKIP_MESH=1/3/4` with `DM_NVN_SKIP_MESH_AB=1` (on in odd `DM_AB=300` phases); DIAG runs `d1_sm1k`, `d1_sm3k`, `d1_sm4k` (Kakariko), `d1_sm1m`, `d1_sm3m` (market); screen locked, free-running, no profiler (`CRUN_DIAG=ab`); a review workflow ran during all five | Paired GPU span, switch minus base. Kakariko after the walk (13 to 14 pairs, base span about 19.0 ms): -3.18 (mode 1), -1.13 (mode 3), -2.88 ms (mode 4). Before the walk (5 to 6 pairs): -1.04, -0.63, -0.73 ms. Every switch side except mode 3 after the walk sits on the 60 fps cap. The switches change what is drawn: total draws -430, -91, -367 and draws skipped by conditional rendering (`rc_draws_dropped`) +410, +65, +414 (whole run). Mesh draws a frame 64 to 68 (Kakariko), 33 (market). Market: base side on the cap, unreadable | No fixed-cost figure. The rule set before the runs (20:26) is withdrawn: switch sides on the cap give lower bounds, the switches change the draws, the clock was not logged, CPU times and tails carry review load. Kept: in Kakariko after the walk, the mesh draws and the draws that depend on them cost at least 3.2 ms of GPU span | TSVs and logs of the five runs; ab_lazy.py (`--parity`, `--from`/`--to`, `--fields`), mesh_per_frame.py; board review; 28 Nov 20:27 to 20:58 |
| Is Kakariko one view in the runs? (OOT-42, OOT-65, OOT-68) | `[ab] phase` lines of `d1_sm1k` (and, per the board review, `t0_kw0a`, `t0_lazyab1`, `t0_prof2`, `d1_sm4k`); `DM_CTL: press 0 (hold 5.00 s)` between phases 23 and 24 | Two views split by the 5 s walk at about frame 7,200: base frame 17.6 to 17.7 ms before it, 19.3 to 19.5 ms after it (GPU sum about 24.3 against 27.9 ms). In the profile runs the profiler's pause falls on the walk block | Kakariko is read per view from now on. The OOT-65 figure (span 17.1 ms) and the Kakariko lazy-drain A/B are the lighter view only. After the walk Kakariko is 2.4 to 2.8 ms over budget | `run_d1_sm1k.log`, board review (finding A3), 28 Nov 20:55 |
| Correction: the lazy drain's GPU span (OOT-68) | Rows of 20:08 and 20:19 | In the market the lazy blocks are slower in every pair (span +0.25 ms, 320 more draws); the Kakariko runs cover the lighter view only; no run has 10 blocks on each side | The span-unchanged condition is not met in the market. The lazy drain is not safe as a default; keep it out of other runs until the extra draws are explained | ab_lazy.py on `t0_mlazyab1`, board review (finding A5), 28 Nov 20:58 |
| Correction: why the other draws drop in the OOT-56 runs (OOT-56, OOT-69) | Refute review (two independent skeptics), checked against `run_d1_sm1k.log:19` (`DM_NVN_RC_GPU=1`), wtM `nvn_mtl.m:1467-1484` (`rc_value_l`) and ab_lazy.py `--fields rcg_zeroed,rc_unknown,sync_ms,wait_ms` | A condition is unknown while its report's fence is not done. In `d1_sm4k` after the walk: base `rc_unknown` 1,048 and `rcg_zeroed` 308 a frame, switch side 17 and 1. With the state equal on both sides, mode 3 saves 0.45 to 0.66 ms (8 pairs). Market mode 1: `sync_ms` -1.40 ms, `wait_ms` +2.07 ms; control run `d1_k1` 0.00 | The ~410 skipped draws are a condition-state flip (reports land in time), not missing mesh pixels; about 300 were zero-instance draws on the GPU already. The mesh draws' own cost is at least 0.45 to 0.66 ms; the upper bound is open. Gate 1 of OOT-11 is not decided; the mesh rework cards stay open. New card OOT-69 for the state's own cost | refute review output, 28 Nov 21:12 |
| GPU time of the MetalFX upscale (OOT-7) | Host D1, `DM_NVN_GPUPROF=every:50` frame lines (`metalfx X ms`), base phases, gameplay frames 4,500 and later | Free-running (DIAG runs `d1_sm1k`, `d1_sm1m`, screen locked): p50 0.48 and 0.47 ms, max 0.59 and 0.49 ms. Capped in link mode 2 (`d1_k1`, `d1_k1b`, 33.3 ms frames): p50 0.71 ms, max 0.85 and 1.02 ms | OOT-7 done: the upscale has its own figure. About 0.5 ms a frame free-running; it is needed for the output size, so only part of it is a lever. The 1.48 ratio between the capped and free-running runs matches the heavy passes and supports a lower clock in link mode 2 (OOT-67, not proven) | run logs of the four runs, 28 Nov 21:17 |
| Correction: readers and block counts (OOT-56, OOT-66, OOT-69) | Audit + critic (judge checked); checked runsum.py:22, ab_lazy.py, idleq.sh:8, nvn_mtl.m:1473/:1476 | runsum.py and ab_lazy.py kept only frames with more than 1,500 draws, which drops the short frames of a paced run (t0_mL1a: late 29 per 1,000 over all frames against 38 printed). After the walk the five OOT-56 runs have 7 blocks a side, not 10. The mode-3 state-equal saving is 0.56 to 0.66 ms in 5 pairs before the walk, -0.83 and +0.20 after it. d1_sm3k base reaches the known condition state by itself (block 38) with span 19.19 ms | Readers fixed (gameplay is a frame range; late frames and the median from present gaps; blocks a side, halves and pair rows printed). The 0.45 figure is dropped. In-run A/Bs run to frame 15,000. OOT-69's first reading is 0 to 0.5 ms | judge output, 28 Nov 22:35 |
| Link mode 1 on the lit screen (OOT-66) | Host T0, `DM_PRESENT_LINK=1`, screen unlocked; runs `t0_kL1a` (Kakariko, 22:07), `t0_mL1b` (22:12), `t0_mL1c` (22:17), `t0_mL1cr1` (22:21) (market) | Market: `t0_mL1b` frame p50 16.64 ms, span 16.40, judged windows 2, failing 0; `t0_mL1cr1` frame p50 16.68, late 10 per 1,000, judged 4, failing 0; `t0_mL1c` void, display link silent once for 173 ms during the load (frame 1,466; all three runs have 50 to 600 ms load frames). Before gameplay frame p50 16.66 in all three. Kakariko: frame p50 19.11, span 18.98, late 133 per 1,000 (166 after the walk), every window over 16.4 ms of span | Mode 1 holds 60 when the work fits a tick; no OOT-66 build. Open: the load stall, 1 of 3 lit market runs, cause not found | windows.py, runsum.py, run_t0_mL1c.log:743-747 |
| Conditions decided on the last landed value, in-run (OOT-69) | Host T0, DIAG `t0_krl1` (Kakariko, lit, `DM_PRESENT_LINK=0`, `DM_NVN_RC_LAST=ab`, to frame 15,000) | After the walk, 12 blocks a side, 23 pairs: span -2.38 ms (halves -2.37 and -2.38), frame -2.34, replay CPU -1.40, draws -585; rc_unknown 1,027 to 0, @rc_last about 956; wait_ms 0 on both sides; base span 19.21. RC_LAST hides 534 of about 1,070 conditions; the GPU's current values hide 318 of 1,024 blocks. Before the walk 3 to 4 blocks a side, -0.84 ms | The switch acts, but 2.38 ms is an upper bound with a changed picture (stale values hide about 200 more conditions), not the unknown state's cost. No lever card | ab_lazy.py --pairs; nvn_mtl.m:1292-1295 (last landed value), :1595 (rcg_zeroed counts blocks) |
| Mesh draws' work with the condition state pinned (OOT-56) | Host D1, DIAG `d1_sm3rl` (Kakariko, `DM_PRESENT_LINK=0`, `DM_NVN_RC_LAST=1` on both sides, `DM_NVN_SKIP_MESH=3` with `DM_NVN_SKIP_MESH_AB=1`, to frame 15,000) | After the walk, 12 blocks a side, 23 pairs: span -0.49 ms (halves -0.49 and -0.51), frame -0.47, sync -0.75; rc_unknown 0 on both sides, rc_skip within 41 per pair, wait_ms 0 on both sides; base span 16.90 | Counts under the rule: the mesh draws' work (one object threadgroup and no pixels kept) is 0.49 ms, about 7 us a draw | ab_lazy.py --parity MESH --from 7800 --pairs; rule idleq.log 22:25:48 |
| Mesh draws removed with the condition state pinned (OOT-56) | Host D1, DIAG `d1_sm1rl` (as above, `DM_NVN_SKIP_MESH=1`) | After the walk, 12 blocks a side, 23 pairs: span -0.80 ms (halves -0.82 and -0.77); rc_last 17 against 929 and rc_skip 430 against 529 (the reports land in time without the mesh work); wait_ms 1.2 on the switch side | Does not count: the condition state is not equal and the switch side waits at the cap; -0.80 ms is a lower bound. Second failed attempt at the fixed cost per draw: back to diagnosis | ab_lazy.py --parity MESH --from 7800 --pairs |
