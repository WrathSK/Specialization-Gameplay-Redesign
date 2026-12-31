# Deployment tools

Use the [playtest contract](../Specialization/Architecture/Playtest_Workflow.md#authority-and-preflight) for authority, exit verification and recovery. `Mod/` is the sole editable runtime source. Both tools default to check-only and leave the game process alone. Read `runtime_dir` from the stable checkout's ignored `local/config.json`. When comparing another checkout, pass this configuration explicitly.

From the checkout whose package you are comparing, with `MAIN_CONFIG` set to that configuration file, run the read-only check.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/deploy.py --config "$MAIN_CONFIG"
```

Compare the returned `source_hash`, `runtime_hash`, `version`, `files` and `identical` against the reviewed package for this transaction. The digest covers the relative paths and SHA256 of all package files. Inspect individual paths on mismatch. An identical package needs no replacement.

Only a clean, committed main checkout may apply an approved stable update. Use `--apply --authorize-stable-update`, both reviewed values in `--expected-source` and `--expected-runtime`, and `--confirmed-game-exited` after checking actual exit. The stable CLI requires the exit flag for removals. The project requires verified exit for **every** apply.

Both tools check the target path, project UUID, manifest references, duplicate installations, directory separation, symlinks and pending transactions. For stable updates and temporary activation, any outgoing-only files require individual review. Repeat `--allow-remove` for precisely those package-relative paths on check and apply. They must appear in the outgoing manifest's Files list. Stop on extra, missing or unexplained paths. Receipts control temporary restoration separately.

Staging and backups stay in `SpecializationDeploymentBackups` outside Mods. A stable swap retains a `.SpecializationP0-backup-*` package and emits a separate receipt when removing files. Preserve the backup even when no receipt was emitted.

## Local cleanup candidate

The [four-stage cleanup](../Specialization/Status/Specialization_P0_Status.md#release-cleanup) retains the full development tree. To generate a separate candidate from the reviewed, committed `Mod/` tree, run the [builder](build_release_candidate.py) at the repository root with the [test environment](../DevelopmentTests/README.md#local-candidate-comparison). Set absolute paths for `SPC_OFFICIAL_DB` and `SPC_HD_DB` to the pinned read-only inputs.

```sh
python3 -B -m tools.build_release_candidate
python3 -B -m tools.build_release_candidate --verify
```

The first command writes a new directory under ignored `local/release-candidates/<build>-<last-Mod-commit>/` only after comparison passes. It contains the unpacked `SpecializationP0/`, a ZIP with that single root, and `comparison.json` with per-file hashes, exclusions, tests and results. The four UI registrations and the two file lists are the only changes to the manifest. Every other retained file must match the development input. No install, game launch or publication occurs.

The second command reopens the ZIP, verifies the unpacked copy and reruns the checks against the same inputs. An existing bundle is never replaced. Keep the original checkout revision for repeat checks. The local candidate keeps the development UUID, name, author and version. Keep it out of Mods while the test build is installed.

## Interruption boundary

Two directory renames leave a window in which an interruption can leave the target absent. A pending marker blocks the next attempt. Inspect its phase, any referenced receipt, the actual directories and the recorded digests. The earliest marker may lack stage or backup details. Follow [interrupted transaction recovery](../Specialization/Architecture/Playtest_Workflow.md#interrupted-transactions-and-rollback) before taking action. Never rerun a pending swap, clear its marker or prune a recovery package.

## Authorized temporary playtest

Run [temporary_playtest.py](temporary_playtest.py) from develop with `activate` or `restore`. Supply `--config`, `--stable-root`, `--receipt`, `--expected-source` and `--expected-runtime` for the check. Use the [transaction table](../Specialization/Architecture/Playtest_Workflow.md#temporary-development-deployment-and-restoration) for the source and runtime values. Apply adds `--apply --authorize-temporary-switch --confirmed-game-exited` only under the current authorization. Ordinary builds and tests never invoke a switch.

1. Verify the game is fully closed. On this macOS setup match the actual game executable (`Civ6.app/Contents`) and inspect uncertain matches. A broad match on the game directory also finds agent processes. Never infer exit from a Tuner disconnect.
2. If develop is active, check and restore with the previous `DEVELOP_ACTIVE` receipt. Verify `STABLE_RESTORED` and run the read-only equality check **from main**. A requested restore ends here.
3. To activate from verified stable, check the proposed develop package and exact removal list with a fresh receipt path in the external archive. Use the same reviewed inputs for apply. Keep the game closed between swaps.
4. Verify `DEVELOP_ACTIVE`, the retained stable backup, and the absence of a pending marker. Run the read-only equality check **from develop**. Require `identical: true`, the approved digest and the file count for that package. Record the verified result following the [playtest contract](../Specialization/Architecture/Playtest_Workflow.md#authority-and-preflight).

## External runtime monitor (no deployment)

[Optional macOS monitor](external_monitor/README.md) runs only when the user starts it. Independent bounded process-resource logs; no Mod/package dependency, no game launch/injection. Current game is not auto-attached by setup.

## Develop publication gate

[check_publication.py](check_publication.py) is the single manual/pre-commit entry for staged publication safety:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/check_publication.py
```

Requires Python 3 and `gitleaks` on PATH (validated with 8.30.1). No Python packages, game files or external database are required. This gate does not run gameplay tests, install software, change the index, commit, push or deploy.

The gate runs only on `develop`; main, other branches and detached HEAD report NOT_APPLICABLE, not a scan PASS. It reads the Git index, not working-tree content. All changed regular UTF-8 files receive a full staged-blob credential scan with the default gitleaks rules plus four exact game-property-value exceptions in [.gitleaks.toml](../.gitleaks.toml). New files receive full privacy checks; existing files receive added-line privacy checks, so unrelated edits do not require scrubbing historical paths. Inline gitleaks allow comments, repository ignore files and environment config overrides cannot silently disable the scan. Policy/checker/hook working copies must match their staged versions. Index or HEAD changes during scanning invalidate the result.

The supplemental check detects personal home/install paths, local file URIs, encoded path forms and selected device-identifier values; JWT-shaped values are checked throughout each staged file. Raw evidence directories, private config, logs, saves, database/key/crash file types, symlinks and submodules are blocked even after force-add. Binary/non-UTF-8 content, a blob over 10 MiB, a batch over 50 MiB, missing dependencies or scanner failure require separate review and return NOT_RUN; they never silently pass. Whole history, ignored directories, screenshot pixels and raw local evidence are not scanned. This is pattern-based protection, not proof that all private information is absent.

Output contains repository-relative file/line/rule identifiers, never matching values or raw scanner diagnostics. Temporary staged copies and redacted scanner results use a private temporary directory and are removed on normal/error exit. No persistent scan ledger is created. Existing signatures, frozen evidence and Git history are not rewritten.

Exit 0: PASS, or an explicitly labelled NOT_APPLICABLE (non-develop / no staged content). Exit 1: BLOCKED findings. Exit 2: NOT_RUN/incomplete. On develop with staged content, Primary must obtain PASS before committing; investigate a failure without clearing, unstaging or rewriting another role's work. No blanket frozen-record or namespace exception is provided. Any exceptional publication needs a separately reviewed narrow change, not an automatic bypass.

### Local hook installation and removal

The tracked [.githooks/pre-commit](../.githooks/pre-commit) calls the same checker. Hook configuration is local and is **not** installed merely by cloning the repository. Before installation, verify the develop worktree and inspect both effective `core.hooksPath` and the common Git hooks directory. If another hook/configuration exists, stop and coordinate; never overwrite it.

After explicit authorization, from develop:

```sh
git config --local core.hooksPath "$(git rev-parse --show-toplevel)/.githooks"
```

Main and develop share this repository-local setting. The hook checks the active branch before invoking Python, so it does nothing in main or any non-develop checkout; no main files, global Git config or worktreeConfig mechanism are changed. The absolute installation path stays in local Git configuration, never in tracked documentation. If the checkout moves, reinstall deliberately after checking the setting. To remove this installation, first confirm the configured value still identifies this hook, then use `git config --local --unset core.hooksPath`.

A local hook can be bypassed or uninstalled; it is not role enforcement, a remote push gate or GitHub protection. Explicit staging, human evidence/privacy review, user authority and deployment gates still apply. Primary must run the manual entry if hook execution is uncertain. Report publication still follows [W0005](../Specialization/Workflow/README.md#advisory-and-investigation-local-checkpoints); a scan PASS accepts neither the report's conclusions nor implementation.

Targeted validation (temporary Git repositories, synthetic inputs, real gitleaks; no existing gameplay tests):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_publication_gate.py
```

## Fixed Expedition diagnostic read (B205)

Check the packaged [emitter](../Mod/ExpeditionTrainingDiagnostics.lua), its enabled flag, registration in the relevant context, and the collector's session coverage before interpreting a missing record. The develop emitter is enabled for this diagnostic channel. Individual topics have their own switches and limits.

[read_expedition_trace.py](read_expedition_trace.py) is a read-only FireTuner client with three bounded operations.
- `probe` reads turn/context availability.
- `trace` reads only the bounded B205 scalar ring.
- `record` takes one snapshot including up to 32 retained `SPC_P0.ErrorLog` entries, then listens for allowlisted prints for a bounded window. This adds no second command and never clears or acknowledges an entry.

It does not enable Tuner, launch the game, select arbitrary Lua/context/host or run GC. The exact advertised GameCore_Tuner context is required, and output is bounded. Errors are NOT_VERIFIED, never successful collection. The Mac `GameCore_Tuner` context has no `rawget`, so the command uses ordinary table reads and reports a native `ERR` reply instead of masking it as a timeout (`8963218`).

[collect_expedition_trace.py](collect_expedition_trace.py) is the unattended session collector (S0549):
- It waits for localhost:4318.
- It repeats the fixed `record` capture, by default with a 30 s window, reconnecting across loads.
- It deduplicates records and writes `local/diagnostics/B205/session-*/` (`records.log`, `events.jsonl`, `summary.txt`).
- It flags population changes per city and native/definition cost mismatches.
- It stops after the game has been gone for `--idle-exit` seconds (default 30), on Ctrl-C/SIGTERM, or at a 12-hour cap.
- During an in-game reload the Tuner socket **refuses** connections for about 2–3 minutes, which looks the same as a game exit. For multi-load sessions use `--idle-exit 300` and stop with Ctrl-C; the summary is still written.
- B212: it also records the Expedition Gate's `[SPC][B191][N1_*]` prints (dispatch, task, completion, cancellation, return) as `gate` lines.
- Production errors include dotted labels such as `FactBinding:ResearchCross.AcceptFact`. Each load and sequence is counted once. `err` identifies a live print. `err-snapshot` identifies an entry first seen in the retained log, with the time of **collection** only. `ERROR_LOG_GAP` warns of missed history. The fixed query reads the producer's cumulative `occurrences` when greater than one. A larger count on a later snapshot adds an `err-count` observation without counting another distinct error.
- B628 adds optional `FACT_DELIVERY` records for refused obligations and their later outcomes. Match by Gameplay load, delivery epoch, consumer and ticket. `HELD` records the current refusal. `SUPERSEDED` links the new ticket to the previous `relatedTicket` for the same scope. Check the succeeding result (`REGISTERED`, `IRRELEVANT` or `HELD`). `COVERED` identifies the earlier city ticket and the wider proof ticket that accounted for it. `deliveryCause` names the latest notification in that scope. The summary displays each writer's last observed `heldCount` for up to 32 load and writer pairs. Check gaps and suppression before drawing conclusions. A successful delivery alone cannot prove settlement.
- From B635, a global district delivery can include `districtEvent`, the native hook for the latest notification in that scope. Coalesced events share one ticket. A missing field gives no evidence of the event. For `FACT_OWNER_UNAVAILABLE`, `unavailablePlayer` identifies the first unresolved player encountered by that consumer during the audit. The scope stays global. That player need not have caused the original event. A later player or city success cannot by itself resolve the global obligation.
- It sends no gameplay command and changes no configuration.

B267 collection contract: meaningful TRAIN records no longer stop after a per-role lifetime quota. Repeated state/quote/failure reports are change-only by city/target/domain; temporal requests and receipts remain individual records. Each role retains a 512-record-per-turn runaway breaker with `TRACE_THROTTLED`, while optional Unit/Event native sampling has its independent 96-sample bound. The scalar ring holds 256 entries; the fixed reader accepts 256 trace entries and 128 memory samples (394 protocol rows, plus at most 32 error rows in `record`), 2 MiB snapshot bytes, and up to 8,192 passive TRAIN rows / 16 MiB / 16,384 frames per window. Safety-limit failures and ring-overwrite gaps are explicit; disconnected output beyond the ring cannot be recovered. The separate `UI.DataError` fallback retains its 128-call safety limit and is not the complete collection channel.

The collector saves META counters and alerts for suppression/errors, native-sampling exhaustion, fallback-channel stop, missing readiness/load samples and capture/ring gaps. Readiness means initialization gates, not successful effect reconciliation. Commerce turn records compare configured base Gold and current carrier bits; they do not prove net Treasury accrual. Carrier health observes the fixed 35 ResearchSupport/Lv2GPP types and never repairs them. First-session new-game/load delivery remains a native check.

Tuner policy (user decision, 2026-10-16): during development `EnableTuner` stays 1 and the user toggles it from the terminal with the game closed. `AppOptions.txt` uses CRLF line endings, so a sed pattern must include `\r`. Primary does not restore it after sessions. From repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/collect_expedition_trace.py
PYTHONDONTWRITEBYTECODE=1 python3 tools/read_expedition_trace.py probe
```

The [initial transport check and subsequent B211 training capture](../Specialization/Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md) establish different scopes. Check the actual session's records, gaps and summary before claiming coverage. Keep raw engine logs and configuration outside Git. Offline checks: `python3 DevelopmentTests/test_expedition_trace_reader.py` (needs Lupa) and `python3 DevelopmentTests/test_expedition_trace_collector.py`. Neither opens a live socket.

## B271 bounded turn observations

**Disabled in the current develop source.** [EventTimingDiagnostics](../Mod/EventTimingDiagnostics.lua) is packaged with `ENABLED=false`. Startup returns before registering A, B or C. [Gameplay](../Mod/Gameplay.lua) reports the disabled state. Right-clicking 专业化诊断 cannot start it. The B205 channel can still record other topics. Silence here gives no evidence about event order, missing events or Treasury timing.

The [historical B271 experiment](../Specialization/Status/Validation/Results/Specialization_B271_Turn_Timing_Carrier_Pillage.md) sampled treasury and callback counts over six observed local turns. Its optional sequence capture covered two contexts with a 400-event limit per side and window. A balance delta identifies an interval only. Any further capture requires a verified enabled build, the actual observation window, known sampling and transport gaps, and applicable authorization.
