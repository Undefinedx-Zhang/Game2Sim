# Shut the Box · The last three

A Franka Panda presses a spring key to roll two dice and moves numbered tiles into a closed row. It wins by closing all nine before a roll leaves no legal combination. With 4, 5 and 9 open and a roll of 9, both choices remove nine points, but only one keeps a way to play a 4 or a 5.

![The arm faces a choice between 9 and 4 plus 5 on roll six](preview.jpg)

## Task

[Proposal #101](https://github.com/primorLee/Game2Sim/issues/101) · `shut-the-box-last-three` · Thinking ahead · [Rules and sources](RULES.md) · [Assets](ASSETS.md)

Each reference win has **eight scored combinations**. The three action types are pressing the key, grasping and lifting a free tile, and placing and releasing it. Nine transfers require evidence of finger contact, unsupported lift and stable placement. The source penalty sums open numbers. The benchmark awards 45 minus this sum. Completion requires zero penalty by legal moves.

## Environment

- MuJoCo 3.4.0, one fixed Franka Emika Panda and parallel gripper. Trials use CPU physics. The reference machine ran Linux x86-64 on a Xeon Platinum 8362. An A100 with EGL rendered the videos.
- Development used seeds below 100. A [static spacing scan](results/layouts.csv) covered 0–159. Declared evaluation seeds are 100–115. Additional dynamics seeds are 200–215. There is no training split. Seeds vary tile positions by up to 1.5 and 2.5 mm in the two axes, yaw by up to 0.035 rad, the opening order, the order of 4 and 5 and individual dice faces.
- `win` closes 9 at the decision. `lose` closes 4 and 5. Other choices and all motion primitives are shared. The main dice stream deliberately tests this decision. It is hidden from both plans. The policy sees open numbers, current total or None, most recent dice and penalty. It receives no poses, contacts or future rolls.
- To plug in a model, pass a function `agent(obs)` to `env.trial.run(agent, 100, images=True)` in the task directory. This adds RGB arrays `player` (360 × 640) and `wrist` (240 × 320). Return `("press",)`, `("bank", 4, 5)` with any intended subset, or `("wait",)` for one simulated second. Calls block until motion finishes. Inference time is excluded. The scripted plans use the public numbers alone. A function in `policies/plans.py` also runs through `--try` without cameras.
- The controller aims at nominal lanes using joint targets in radians and a gripper command from 0 to 255 at 100 Hz. Physics runs at 500 Hz. The arm is bolted down. The key moves on one axis. Dice are electronic, and the desk accessories are decorative. Loose blocks can slide and tip. Nothing is attached to the gripper. The 120 s watchdog only bounds stalled runs.

## Run it

From the repository root in a fresh Python 3.12 environment with Git installed, allow about eight seconds for the first CPU round after setup. No GPU or display is needed for the checks.

```bash
task=tasks/shut-the-box-last-three
scripts=skills/game2sim/scripts
python -m pip install -r "$task/env/requirements.txt"
python "$task/fetch_panda.py"
python "$scripts/run_trials.py" "$task" --replay --only win --seeds 100
python "$scripts/run_trials.py" "$task" --try nothing --seeds 17
python "$scripts/run_trials.py" "$task" --try shortcut --off exact_sum --seeds 100
python "$scripts/run_trials.py" "$task" --replay
python "$scripts/check_task.py" "$task" --strict
```

For a single condition, use `--only win`, `--only lose`, `--only lose_rule_off` or `--only shortcut` with `--replay --seeds 100`. To render after replay, run `python render_trial.py win` or `python render_trial.py lose` inside the task folder. On a headless GPU host set `MUJOCO_GL=egl` when rendering.

## Results

<!-- results -->
| Condition | Plan | Completed | Timeouts | Mean time (s) | Mean score of the game | Mean benchmark score |
|---|---|---|---|---|---|---|
| Winning plan | `win` | 16/16 | 0 | 85.64 | 0 | 45 |
| Losing plan | `lose` | 0/16 | 0 | 75.18 | 9 | 36 |
| Losing plan, tested rule off | `lose` | 16/16 | 0 | 89.28 | 0 | 45 |
| Shortcut | `shortcut` | 0/16 | 0 | 77.54 | 18 | 27 |
| Winning plan, new seeds | `win` | 16/16 | 0 | 85.64 | 0 | 45 |
<!-- /results -->

- Videos: [Win, seed 100](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63/videos/win-100.mp4) · [Loss, same seed](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63/videos/lose-100.mp4) · [Recordings for every evaluated layout](https://github.com/Undefinedx-Zhang/Game2Sim/tree/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63/recordings)
- Compare the choices at 59.4 s. Every ordinary loss ends at `no_move` with only 9 open. Disabling that stop permits two missed rolls before a final 9. The shortcut moves all three tiles but the total of 18 fails `exact_sum`. Removing that one check allows it to finish. [Run notes](NOTES.md) include the idle and shortcut controls.
- All three checks pass on the controlled set. An independent Python 3.12 setup reproduced all 80 table rows and event traces from the Python 3.11 run. The rules were compared with published descriptions. There was no direct original-game replay, learned-agent evaluation or real-robot trial.

### Fair dice

With the same opening through the choice, [64 paired MuJoCo trials per plan](results/fair-physics.csv) using two independent fair rolls afterwards yielded **10 wins versus 9**. The two plans won together on nine continuations and lost together on 54. Only seed 361 separated them. All 128 final outcomes and penalties matched the rules. Reproduce with `python fair_rolls.py --physics --workers 4` in the task directory. The 64 seeds 300–363 use independent random generators for layout, opening and continuation.

[Exhaustive enumeration](RULES.md#fair-dice) gives conditional win probabilities of **12.96% versus 11.11%**. From a fresh board with all rolls fair, the shared default policy reaches this particular choice in only 0.02985% of rounds. Exact full-round win probabilities from the rules are 6.99923% and 6.99867%. Run `python fair_rolls.py` for the calculation. The controlled set isolates a decision that is rare in ordinary play.

## Work record

- [@Undefinedx-Zhang](https://github.com/Undefinedx-Zhang) chose the strategy comparison and requested the additional random-dice test. Human time has not been reported. Personal verification of the AI-assisted work remains open.
- OpenAI Codex assisted with source checks, implementation, tests, analysis, Linux reproduction, videos and documentation. No core-team implementation help is recorded. [Notes](NOTES.md) cover setup failures, measurements and remaining limitations.
