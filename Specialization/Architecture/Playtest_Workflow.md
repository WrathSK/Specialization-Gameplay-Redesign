# v0.1 Playtest / Development contract

Document Owner: Codex
Workflow Revision: W0003

## Authority and preflight

Resolve the session under [W0005 R9](../Workflow/README.md#r9--session-role-resolution). Read [Authority](../Workflow/Authority.json), [Status CURRENT](../Status/Specialization_P0_Status.md#current-authoritative-state), the active manifest and the Owner's current instructions. Check the actual external receipt and installed package before acting on a recorded deployment.

| Action | Decision boundary |
|---|---|
| Develop work with sufficient local evidence | Verify and publish the approved source on `develop`. No routine deployment. Documentation alone with unchanged `Mod/` needs no switch. |
| Focused native reproduction or verification | Use the development deployment grant only while applicable to the approved task. The Owner determines when it ends. Defer an unclear switch. The Owner runs the game. |
| Stable update or promotion | Each needs its own explicit approval. Check the scope of a hotfix separately. |
| Platform release | The Owner publishes. See the [release checklist](../Status/Playtest_Backlog.md#v01-public-release-checklist) for outstanding decisions. |

Run `git worktree list` to identify the independent `main` and `develop` checkouts. The only runtime source is the selected checkout's committed `Mod/`. The installation is the external `Mods/SpecializationP0` configured by `runtime_dir` in the stable checkout's ignored `local/config.json`. Pass that configuration explicitly from develop. Keep unrelated Mods, game configuration, saves and local evidence untouched.

Before **every replacement**, including restoration, apply these checks.

1. Confirm applicable authorization, risk-matched [W0004](../Workflow/README.md#w0004-v1--quota-efficient-validation-policy) results, source commit, clean required worktrees and publication. Inspect the receipt, target and pending transaction marker. Stop on ambiguity or drift.
2. Verify the game has fully exited through reliable OS process inspection or the Owner's confirmation. A running game, uncertain result or concurrent editor blocks replacement. Never launch or terminate the game. An exit flag records verification and cannot perform it.
3. Use the matching [deployment tool](../../tools/README.md) in check-only mode first. Verify expected source and outgoing file sets, digests, manifest references, version, target, project UUID, separation of directories, absence of symlinks and duplicate UUIDs. No manual copying. Review any outgoing-only files individually. Only exact declared paths can be approved for removal on stable update or temporary activation.
4. Use the same reviewed inputs for apply. Verify the installed file set and hashes against the intended package, rollback bytes against the outgoing package, final transaction state and absence of the pending marker. Record build/modinfo, source commit, result, equality summary, receipt or backup reference and any anomaly in the existing deployment records. Keep machine-specific paths outside Git.

<a id="save-scope-and-test-base-user-decision-2026-10-16"></a>

### Saves and native evidence

- For routine development checks the Owner may continue an existing save by default. Use a separate clean slot for comparisons. Preserve the original and exclude contaminated probe saves. Warn **需要新开局** and give the reason when a changed save shape or other known incompatibility requires a fresh game. Preserve any stricter test-specific prerequisite.
- Formal support and release acceptance cover a game begun with the tested build and reloads on that same build. Identify the originating build when diagnosing a report. If a fault only occurs on an old save, record that limit without adding compatibility or migration. Investigate independently proved defects in supported paths.
- Follow [native delta and inherited evidence](../Workflow/README.md#native-delta-and-inherited-evidence). Separate local results, package equality and the Owner's actual observations. Use [Playtest Backlog](../Status/Playtest_Backlog.md) for unresolved scenarios. A package rollback cannot revert a save or a payment.

## Stable deployment

Use [deploy.py](../../tools/deploy.py) from clean, committed `main` for an explicitly approved stable update. The normal command is read-only. Apply needs `--apply --authorize-stable-update` and both reviewed hashes. Supply `--confirmed-game-exited` after verification. The CLI enforces the exit flag for removals, while the preflight above applies to every swap. A removal also needs one `--allow-remove` per exact reviewed path declared by the outgoing manifest. A successful swap retains the whole outgoing package. Record the receipt when the tool emits one.

### Hotfix and promotion

For a crash, save damage, turn blocker, confirmed severe performance issue or core failure, isolate the smallest approved stable fix, verify and publish on main, and forward-port through Git cherry-pick or merge. Stop on conflict for review. Keep nonblocking UX, balance and feature changes on develop. Never bulk-merge develop for one fix.

For an approved whole-batch promotion, use a reviewed develop → main PR with a normal merge commit. Resolve the active temporary package **before changing the stable package it depends on**. Restore under the applicable authorization or obtain a reviewed recovery plan if the stable digest would diverge. After promotion and any main-only records, merge main back into develop with scoped conflict review. Preserve unrelated changes and avoid duplicate records.

Use an isolated release branch only when required. Verify its tip is reachable from main and no unmerged work remains before authorized cleanup. Remote deletion requires explicit authorization. Preserve main, develop, baseline tags and published history. The root overview and project map remain shared. Keep [stable](../Stable_Playtest.md) and [development](../Development_Guide.md) guides distinct and version identities in Status and deployment records.

## Temporary development deployment and restoration

Use [temporary_playtest.py](../../tools/temporary_playtest.py) with explicit config, stable root, receipt and both reviewed hashes. Apply requires `--apply --authorize-temporary-switch --confirmed-game-exited`. All receipts, staging and retained whole-package backups belong in the external `SpecializationDeploymentBackups` directory outside the Mods scan.

| Action | Required evidence | Verified end state |
|---|---|---|
| `activate` | Clean committed develop and main. Live bytes match stable main. Use a new receipt, expected source = develop digest, expected runtime = stable digest. Review exact removals as above. | `DEVELOP_ACTIVE`. Live matches develop. Stable backup matches the receipt. |
| `restore` | Original active receipt and target. Recorded stable backup and clean main match its stable digest. Expected source = recorded stable digest, expected runtime = recorded develop digest. No removal override. | `STABLE_RESTORED`. Live matches stable. Outgoing develop retained outside Mods. |

To replace an active develop build, restore stable using its exact receipt, verify that step, then activate the next approved build with a new receipt. Keep the game closed throughout. If activation is blocked after restoration, report the verified stable state. Recheck both worktrees and hashes before resuming. See the [operator sequence](../../tools/README.md#authorized-temporary-playtest).

## Interrupted transactions and rollback

Both tools stage and verify a complete package before directory renames. The two renames can be interrupted. A missing live directory or `.specialization-deploy-pending.json` under Mods requires review. Read the marker and any receipt, identify the actual phase, and inspect target, stage and backup digests. An early marker may have only partial information. Preserve all evidence and stop the affected replacement. Never clear a marker, overwrite a receipt, delete a backup or blindly repeat apply.

A handled error can restore the outgoing directory. Verify the resulting live bytes and receipt phase before reporting rollback. For unresolved recovery, obtain authorization for the exact recovery action using the verified original package or the verified completed swap. Local tests cannot certify machine-crash durability. [W0004 v2](../Workflow/README.md#w0004-v2--git-era-responsibility-boundaries) uses Git for source recovery and the transaction for external recovery. Keep prior backups and frozen records. No automatic pruning or routine duplicate source snapshots.

### Historical decisions

The [preceding contract](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/88f5e73dcf3291655d55c76732ddbd7cfd3a25b9/Specialization/Architecture/Playtest_Workflow.md) preserves the B069 baseline and tag, B071 and B078 permissions, B208 and B271 campaigns, U1–U5 sequencing and the 2026-10-23 branch decision. Use it to interpret old receipts and evidence only. Current authorization is resolved at [preflight](#authority-and-preflight).
