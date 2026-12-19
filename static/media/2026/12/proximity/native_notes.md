# Full-course Unity data and verification

## Runtime boundary

The two disposable Unity project copies use commit `f9cc3e2cd1b30a1d437b4119c424946c56c06981` and Unity 6000.6.7f1 on Linux. The first exports geometry and runs the stock search pilot. The second replays command streams independently. Only Editor helpers were added to scratch projects. Source checksums at this commit are below.

| Relative path | SHA-256 |
|---|---|
| `Assets/Scripts/FlightRun.cs` | `db3d091b5e77726628c47edbc0d12616c23e1ad74bd56a5dab434f1221b0f0d2` |
| `Assets/Editor/TreeFieldPilot.cs` | `d7d6d18534ce6ae02b861540fe3bdc3ff823cb7abece8632b3d3a9bb910a5d39` |
| `Assets/Scripts/FlightLeaderboard.cs` | `a0b0c8bd3b3890434d6b50e057f1dfc49e27de4af789c83d89f0dff06681797e` |

The harness uses the default snow backdrop, 25 s stages and `Restart(1,false,seed)`. Each command is held for six `Step(1f/60f,cmd)` calls. Each full call advances two internal 120 Hz substeps. On contact the run stops, including a possible one-substep last frame. No scores are submitted. No test planner commands enter RL observations, initial states or labels.

## Export and splits

`course_seeds.py` regenerates all 100 historical Phase 0 identifiers, takes the original first 30 for development and excludes all 100 from the 178 new IDs. The first 128 new IDs are training courses. Arm D takes their first eight in fixed order. The last 50 are held out. Explicit QA exclusions include 1997, 37, 91, 92, 421, 73, 1337, 777, 2026 and all 16 values of `37 + 193 i` for i from 0 through 15. The seed minimum is ten million. The shared mountain and speed schedule repeat in every split. Only the obstacle layouts are split by seed.

The stock scene geometry is read through the unmodified terrain API and the private stock row generator `FillRow` via reflection. Each anchor is placed at its exact scheduled distance on the route from Stage 1. Binary files use little-endian int32 and float32. The Numba cache derives from these files.

* `lab/native/vertices.f32` contains a 189-element cross-section X vector followed by 8,201 rows of 189 heights from 0 to 32,800 m in 4 m increments. Preserve the stock split between the two triangles in each grid cell.
* `clock.f32` has 43,681 rows including tick zero. Columns are elapsed time, distance, speed, centre X and altitude before lateral adjustment. The double accumulator adds float32 `(1f/60f)/2` each tick. At tick 43,200 the raw clock reads 360.0000305 s, route 32,071.0039 m and speed 108 m/s. The clock extends to 364 s for observations.
* `edges.bin` has one int32 range count per clock sample followed by pairs of floats giving the left-inclusive X start and kind. Kind 0 means passable, 1 means base terrain contact and 2 means contact from the extra downhill altitude correction. A scan from −800 to 800 m uses 0.125 m spacing for the first 957.5 m of route and 0.25 m elsewhere, then bisects transitions down to adjacent floats. There are 2,921 kind-2 runs across all ticks. A blocked or safe interval narrower than the scan increment can still be missed. Normal collision checks retain the full triangle calculation and use the scan for the extra downhill correction. The dense array in `lab/cache/banks.npy` has a sentinel at +800 m.
* `rows/SEED.bin` has 1,817 strips starting at 100 m and spaced 18 m apart. Each strip begins with int32 strip, float32 anchor, int32 kind, int32 count. Each obstacle contains int32 slot followed by float32 X, absolute Z, radius and forward offset. Kinds 0, 4 and 5 are pines, clear river sections and deadwood. `lab/cache/SEED.npy` columns are X, Z, radius, anchor, forward offset, strip, slot and kind. Keep anchor and forward offset separate to preserve stock operation order during swept collision tests.
* `media/manifest.csv` hashes the sorted byte records `<ifff` for kind, X, Z and radius. Neither seed nor slot order enters the hash. The 360 s hash includes any circle whose expanded leading edge reaches the flight horizon. The buffered hash uses all strips. Both sets have 208 distinct hashes. Manifest SHA-256 is `455b02a5645fee2fb590e104e0306e7679e4d255aee2965b9b841642bd44e31c`.

Recorded times below are elapsed seconds inside the Editor, including transfer to disk. They exclude Editor startup, script compilation and Python cache conversion. Six worker threads were allowed for parallel loops. The ten training benchmark fields were reused without re-export.

| Region | Fields | Seconds |
|---|---:|---:|
| Shared mesh, clock and lateral ranges | 1 | 17.972498 |
| First ten training fields | 10 | 9.949280 |
| Development | 30 | 28.370862 |
| Remaining training | 118 | 120.987895 |
| Held out | 50 | 54.333966 |

## Reproduction

Use a private, disposable clone of the pinned project with its original runtime scripts, relief asset, packages, settings and `Assets/Editor/TreeFieldPilot.cs`. Start with an empty experiment copy to avoid changing archived files. Set `UNITY` to the licensed Editor executable and `PROJECT` to the absolute path of that disposable clone. Run from the handoff directory.

```sh
set -eu
N="$PWD/lab/native"
mkdir -p "$N/rows" "$N/pilot" media "$PROJECT/Assets/Editor"
test "$(git -C "$PROJECT" rev-parse HEAD)" = f9cc3e2cd1b30a1d437b4119c424946c56c06981
git -C "$PROJECT" diff --exit-code HEAD -- Assets/Scripts Assets/Editor/TreeFieldPilot.cs
cp code/FullGeometry.cs code/NativeEpisode4.cs code/StockReplay.cs code/HeldControls.cs code/GrazeReplay.cs code/StreamReplay.cs "$PROJECT/Assets/Editor/"
run_native_episode4() {
    name="$1"
    shift
    "$UNITY" -batchmode -nographics -quit -projectPath "$PROJECT" \
        -executeMethod "$name" -episode4Dir "$N" -logFile "$N/$name.log" "$@"
}
python -B code/course_seeds.py
run_native_episode4 FullGeometry.Export
python -B code/native_cache.py
run_native_episode4 NativeEpisode4.Pilots -flightWorkers 5
```

`NativeEpisode4.Pilots` runs one attempt per test course with default preferred offset zero. It reads the 50 test IDs only after the manifest is locked. For each pilot the CSV records one row per command plus a binary `.f32` stream of elapsed time, X, route, speed and steering per native frame. The pre-existing pilot flights in the other experiment remain development references. If interrupted, keep the completed files and any partial logs. The resume path replays stored decisions exactly before requesting a new one. A partial or resumed export should never be used for a fresh timing benchmark.

The lab can overlap evaluation and verification after locking `main.json`. For this option, use a second disposable project copy with the same helpers and invoke `run_native_episode4 StreamReplay.Monitor -flightWorkers 3`. This waits for each frozen model’s atomic `lab/log/{model}.episodes` file and the completed `lab/BASELINES_OK` marker. It verifies 100 test tapes per model and 200 baseline tapes. Resumable groups in `lab/replay_segments` are keyed by the SHA-256 digest of both the CSV and binary stream. The monitor rechecks the locked configuration and all 2,700 pairs of tape digests before publishing `media/replay.csv` and `lab/replay_sha256.csv`. No replay result enters training.

For a one-shot reproduction after all simulator tapes and diagnostics inputs exist, use the same shell function in a clean disposable project with the verification helpers. The first command below performs the same per-tape checks synchronously. Use the incremental monitor instead of StockReplay.Verify for a full repeat that also writes the replay digests required by code/integrity.py. Run the two diagnostic commands in either case. Each trace in `lab/final` has one command CSV and one companion `.f32`. All paths below have defaults in the C# helpers. Keep private Unity logs outside any distribution archive.

```sh
run_native_episode4 StockReplay.Verify -flightWorkers 5
run_native_episode4 HeldControls.Branches
run_native_episode4 GrazeReplay.Audit
```

* `StockReplay.Verify` writes `media/replay.csv`. It compares the five state fields every 60 Hz frame, then checks frame and substep count, stage, crash flag, cause, impact ID and canonical displayed tenths at every command. A missing state, premature end, action after contact or nonzero discrepancy fails the check. Contact IDs use the unique live circle reproducing the native crash point in X/Z from the stock crash normal and the circle radius. A terrain impact has a nonzero normal Y component. There is no access to the planner during replay.
* `HeldControls.Branches` reads one fatal trace basename per line in `lab/held.txt`. The final 15 command boundaries are tested, including the command that hit. Because contact can happen partway through a command, measured lead is the exact tick count divided by 120. Each of three held commands starts after an exact replay of the original prefix. It runs to impact or through the first whole frame at least 36 ticks past the original contact. This is a local 0.30 s clearance check, with at most one extra tick to finish a frame. Losing all three branches rules out just those constant commands under that test. A different steering sequence could still succeed. `media/held.csv` is one row per branch and `media/branches.csv` gives the corresponding frame paths.
* `GrazeReplay.Audit` takes `lab/graze_requests.csv` with columns trace, course, tick, kind, strip, slot, clearance_mm. It executes the stock runtime separately at 120 Hz to expose the selected substep. The full 60 Hz replay is checked independently. Circle margin is swept centre distance minus effective radius. The terrain margin is the horizontal distance to the nearer float boundary of the current passable X interval, measured with a fresh native surface scan. It is not a vertical distance. The audit logs full discrepancies in `media/graze_replay.csv` and flags values above 0.01 mm.
