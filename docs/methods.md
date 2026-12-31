# Drawing methods that work on the M1 Max

Each entry gives the cost of the Switch 2 way, the M1 way, the rule that finds every case, what must hold for a correct picture, and the numbers. Frame times are p50 at a 1920x1080 scene with the screen on, compared only inside a pair of runs. The switches come from the patches in `patches/`; the shader tools are in `tools/shaders/` and in the engine's `dm/gfx/tools/`.

## Works

1. **Pixel shaders without size checks.** Each constant read asks "is this inside the buffer?", about 200 times in a typical shader. A second copy has no checks. The host uses it only when every buffer of the draw is at least as large as the shader reads; a refused draw uses the original. Village 20.39-21.46 to 19.30-19.60 ms. `DM_NVN_CBFREE`, `DM_NVN_CBFREE_DIR`; tool `mkall.py`.
2. **Models as ordinary indexed draws.** The M1 has no mesh hardware, so each mesh draw starts two extra stages. The M1 way is one vertex function per mesh shader, plus an index buffer decoded once by the CPU. It applies to mesh shaders whose task shader only discards hidden blocks. The vertex function must hold no scratch array: with one it was slower (24 ms). Waterfall 17.7-17.9 to 16.6 ms (the 60 fps cap). `DM_NVN_MESH_VTX`, `DM_NVN_MESH_VTX_DIR`; tool `dmsh_meshvtx.py`.
3. **Texture marks as a plain byte store.** Pixel shaders note which texture they read with an atomic operation. One byte store does the same, as the order does not matter. Village 19.42-19.62 to 18.88-19.02 ms.
4. **Sums through group memory.** In 12 of 4,125 compute shaders every thread adds to the same few addresses, and those adds run one after another. Add inside each SIMD group, keep the sums in threadgroup memory, and do one atomic add per workgroup. Forest and village -0.55 ms a frame, 3 of 3 rounds each. Tool `mkatom2.py`; 11 of the 12 fit. One atomic add per SIMD group (`mkatom.py`) gave nothing on the largest job, which already did that.
5. **Shape work starts before earlier drawing has ended.** Mesh and task stages waited for the pixels of the pass before. A shape shader that reads a picture drawn just before must keep its wait. `DM_NVN_GEO_FREE=1 DM_NVN_GEO_SAFE=2 DM_NVN_MDX_SEAM=1`. The unsafe form (`DM_NVN_GEO_SAFE=0`) is faster but not correct. Known limit: memory read by raw address in a shape stage is not covered.
6. **Indirect jobs start from a copy of their count.** The GPU can read the group count of an indirect dispatch before the job that writes it has ended, although a barrier stands between them. Copy the count, wait for the copy, start from the copy. This fixed the vanishing leaves in Kokiri Forest. `DM_NVN_IND_COPY`, on by default.

## Tested, no gain: a new try needs a new reason

| Idea | Result |
|---|---|
| Size checks removed from mesh and task shaders | 3.69-3.77 against 3.58-3.72 ms (replay) |
| 15 compute shaders without size checks | 18.98-19.04 against 18.99-19.01 ms |
| Relaxed maths | already on in the build |
| Mesh stages as compute kernels | the cost moves, no gain |
| Fog beside other work, safe form | 17.75-18.20 against 17.86-17.96 ms |
| Fog beside other work, unsafe form | the gain came from a skipped wait the game needs |
| Compute jobs side by side by address | vanishing grass; no gain once every memory access was listed; switch removed |

## Rules learned

1. A stage the M1 does not have in hardware is the first suspect. Count how many times a frame it starts.
2. In generated shaders look for scratch arrays per point or pixel, values found by a search that are known at build time, and atomics.
3. Many small starts cost more than much work in one start.
4. A wait must name what it waits for.
5. Nothing may be built during play. Every new shader form needs its preparation step in the same change.
6. A new switch gets a burst of pictures in four places before it joins the set. Compare small blocks with the picture before and after; a whole-picture count missed the vanishing grass.
7. Before a fix, ask which other cause leaves the same trace, and run one test that separates them.
8. An overlap rule must know every kind of memory access. Raw addresses have no binding, so a list of bindings calls such a job free.
9. A budget rule can switch a feature off without a word. Check the limits of the code that exists against the numbers of this Mac before writing a new mechanism.
