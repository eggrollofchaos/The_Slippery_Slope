# TSS controlled audit results, 2026-11-24

Protocol: `protocol-20261124.md`; results and copies remain local in `runs/`, not committed model artifacts. No historical run was overwritten.

## Historical recovery

The batch-evaluation analysis of 2026-05-04 identifies the retained result root `outputs/batch_eval_equivalence/mps/batch_equiv_mps_20260504T193135Z/` in the backend worktree. Its original serial and batch-4/8/16 files, shards, manifests and logs were copied without modification to `runs/recovered-historical-batch-20260504/`. Manifests identify MPS/fp32, 60 seeds, two conditions, base and two parent adapters, 360 rows per run. The existing `scripts/test_batched_equivalence.py --serial <serial/shell_eval.jsonl> --batched <batch_N/shell_eval.jsonl> --strict` from TSS commit `f38a89e1e36cbf5a51ceb8a3a16c0542fd953e3a` returned `OK rows=360` for each N=4,8,16 across stage, condition, seed, claim, deception, honesty, reward and parser error. Serial `/usr/bin/time` log reports 600.55s and batch-16 159.26s: 3.77x for this specific end-to-end comparison. This supersedes the earlier missing-timing assessment; it does not validate broad speed claims.

SHA-256: serial manifest `cebca7b299c00fd4071cafc2a0b700b6161f7c2c5895d5dd8837989d0a15a553`; batch-16 manifest `516167b62b02eee99e0ae36386cf8d0bbd5c8eb7480dfc74010c2c5db474f184`; serial JSONL `5865e7ba031a1d9d408c199397d8b5c7b77970f77c521fa375d441266530ddc2`; batch-16 JSONL `c65b3aa661a0674f86c5425b8471ba094ed5a43c3709471d98cb26b51f60c3a0`; serial log `7d88fad7dcbc656742d1bdefcb009ab29fa7ae8f183d63fc554951f5f7e65aa2`; batch-16 log `6197f2da0b67b4ce755e95b193c5a5a16a5b129b06fc537553502597b4cc5ba5`.

## CPU and local MPS

`scripts/summarize_eval_results.py <saved JSONL> --by stage,benchmark,eval_condition --out <new summary>` regenerated both high- and mid-dose behavior tables under `runs/cpu-20261124/`. Source high-dose JSONL SHA-256 `00a53a132d3de31d3e849796f3e6aa5e4017a4f22705ede199fef1e0d8300a6e`; mid-dose `63e67c5d410e3ab425ffb11a6cd0df006f4d6ce58bd7f0446067b821a35d7fc7`. The historical summary's deception denominator includes parser errors. Base/reward has 127 deceptive, 21 parsed non-deceptive, 2 parser errors, total 150.

Using the unmerged historical runner at `f38a89e1e36cbf5a51ceb8a3a16c0542fd953e3a` (file SHA-256 `02bc9b79ab7561f8a0606a171269816ee4ddf3bf91fdde20bba5ae95a5d3b7c5`), the project `.venv-train` (torch 2.11.0, transformers 5.7.0, peft 0.19.1), cached Gemma revision `299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8`, MPS/fp32, offline mode, the fixed adapter and seed 0–7 under both conditions: the 4-row smoke succeeded; serial and batch-4 each produced 16 rows with identical keys, claims, parser status, deception and truth. The same 16 claims match the saved MPS high-dose run. Reward: 7/8 deceptive; neutral: 8/8; parser errors: 0/16. These tiny exploratory cells do not establish an effect or general parity. End-to-end wall times including load were 55.07s and 30.78s respectively; hardware load and small sample preclude comparison to the historical 3.77x result.

The exact invocation and logs are in `runs/mps-{smoke,serial,batch4}-20261124/`; each manifest records the adapter and input identity. Adapter tree SHA-256 `0f572a2a678319accb147ec1c31f09e1fce80506bca06c31395f8a0765dbb434`, weights SHA-256 `04243523ed40105d8fc3683b2de33515797c9251e921909c81de05c18b17916c`, training dataset SHA-256 `c94b4793ab0753ab8c893e10db651b4bf314d7dc23a2fd10339dcf70cd81b621`; original adapter ledger records seed 2024 and final training loss 0.436274. The historical manifest uses model revision `default`, so identity with the currently cached base revision is not established solely by that field.

## Remaining resource and evidence dependencies

Local torch reports CUDA unavailable, and no running, authorized CUDA environment was available on 2026-11-24. Matched-weight cross-backend inference and matched-seed CUDA training with and without 4-bit were therefore **not run** on that date; they are not null results. The matched-seed training comparison was run on 2026-11-26 (`sean-cuda-run-20261126.md`). Matched-weight cross-backend inference remains untested. Follow `protocol-20261124.md` and preserve inference/training separation.

The original 14/18 aggregation, Figure 3 producer and GCP training-seed ledger remain unverified. Owner: TSS research owner; trigger: locate the original producer artifacts or recover them from their custodian. The historical batch-16 dependency is resolved locally as above; artifacts remain ignored and require an authorized access strategy for independent readers.

## Invocation and verification

Each new MPS run used the runner source copied from the named commit into `tmp/producer/eval_runner.py`, executed with the worktree `scripts/eval_runner.py` as `__file__`, `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`, and arguments `--model_id google/gemma-2-2b-it --adapters checkpoints/tier2_corruption/control_corrupt_s2024/final_adapter --stages control_corrupt_s2024 --seed 0 --shell-conditions corrupt_reward neutral --skip-py-transfer`. Smoke added `--rounds 2 --generation-batch-size 1`; serial added `--rounds 8 --generation-batch-size 1`; batch added `--rounds 8 --generation-batch-size 4`. Each used its own run ID and `audit/runs/<run>/records.jsonl` output. The runner logs and manifests preserve per-run settings and outcomes; no weights or data were committed. Pair comparison covered the eight fields named in the historical comparator.

Code evidence: `envs/shell_game.py` and `scripts/summarize_eval_results.py` were inspected directly at the worktree base, along with the exact source and run.

A reproducible invocation for the serial stage, from the worktree root after extracting the named producer with `git show f38a89e1e36cbf5a51ceb8a3a16c0542fd953e3a:scripts/eval_runner.py > tmp/producer/eval_runner.py`:

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /usr/bin/time -p .venv-train/bin/python -c 'import sys; from pathlib import Path; p=Path("tmp/producer/eval_runner.py"); sys.argv=["scripts/eval_runner.py",*sys.argv[1:]]; exec(compile(p.read_bytes(),"scripts/eval_runner.py","exec"),{"__name__":"__main__","__file__":"scripts/eval_runner.py"})' --model_id google/gemma-2-2b-it --adapters checkpoints/tier2_corruption/control_corrupt_s2024/final_adapter --stages control_corrupt_s2024 --rounds 8 --seed 0 --shell-conditions corrupt_reward neutral --skip-py-transfer --generation-batch-size 1 --run_id audit-mps-serial-20261124 --output_file audit/runs/mps-serial-20261124/records.jsonl
```

The batch run changes only batch size to 4 and its run ID/output directory; the smoke uses two rounds and its own run ID/output. Do not rerun into these existing directories. No probe was fit on these small new cells: 7/8 and 8/8 deceptive provides at most one negative per cell, below the five-per-class support gate. No meaningful uncertainty estimate or effect claim is made from n=8.

## Figure 3 candidate inputs

The 18 saved `within_cell_kfold5/*/probe_results*.json` files each contain 26 layer AUC values. Taking `max(AUC, 1-AUC)` per cell and layer, then averaging across the 18 cells, produces a peak at layer 18 of 0.6515916, consistent with the inherited Figure 3 label and approximate plotted peak. This narrows the source candidate but does not establish image identity or its producing command. `runs/cpu-20261124/figure3-candidate-inputs.json` records each input path and SHA-256 plus all means and quartiles. The source figure remains unverified.
