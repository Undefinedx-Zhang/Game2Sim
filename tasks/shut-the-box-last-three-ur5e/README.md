# Shut the Box · the last three · Universal Robots UR5e

## Task

Press the red key, flip open numbers that sum to the two dice and pull the bar to confirm. Close all nine for zero penalty. At **47.9 s** in the video, closing 9 or closing 4 and 5 earns the same points but leaves different chances on the next roll.

[Full win](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/win-100.mp4) · [Panda loss](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/panda/lose-100.mp4) · [All three robots](https://github.com/Undefinedx-Zhang/Game2Sim/tree/412e3df4f0bcde27e9e45b295de15920b8303a70) · [State recordings](https://github.com/Undefinedx-Zhang/Game2Sim/tree/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/recordings) · [Kept, changed, left out](RULES.md#kept-changed-left-out)

[![First flip in the scored round](preview.jpg)](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/win-100.mp4)

Every controlled win has **eight scored sets** and **three kinds of physical action**. There are eight downward [key presses](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/press.jpg), nine [hinge flips](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/flip.jpg) and eight horizontal [bar pulls](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/pull.jpg). Missing any one prevents the set from scoring. No grasp or placement is counted.

## Environment

MuJoCo 3.4.0, one fixed Universal Robots UR5e with a Panda parallel gripper. The arm base faces the board. A Panda gripper mounts at the UR5e attachment site with its original finger coupling and tendon. Each finger targets about 2 mm of opening. The adapter is idealized. The three folders share geometry, rules, seed schedule, plans and scoring. Each contains a complete runnable task. See [measurements and failures](NOTES.md) and [sources and licenses](ASSETS.md).

- **Observations.** Pass a named function to `env.trial.run(policy, 100, images=True)`. At each decision the dictionary contains the [player RGB](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/player.jpg) (640×360), [wrist RGB](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/wrist.jpg) (320×240), `open`, `rack` in lane order, `total` (None to roll), `dice` (last faces), and `penalty`. Closed score is 45 minus penalty. The scripted policies use the numbers alone. They receive no seed or future dice.
- **Actions.** Return `("press",)`, `("bank", 4, 5)` for a selection and confirmation, or `("wait",)` for one second. The arm tracks smooth IK targets via bounded actuators at 100 Hz. All selector and slider motion after reset comes from physics. Each call to `run` resets the state.
- **Rendering.** MuJoCo draws the cameras, stills and [whole scene](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/412e3df4f0bcde27e9e45b295de15920b8303a70/ur5e/scene.jpg). The movie uses the same scene at 1280×720 plus the wrist view and a separate score overlay. The dice are a flat electronic readout. The fixed base cannot tip. The key, bar, nine tiles, table and board have contact. Cosmetic trim, wall panels, cup, paper, pencil, pips and lettering are visual only. There is no handled cloth or liquid.

## Run it

Use a fresh Python 3.12 environment with Git. Run from `tasks/shut-the-box-last-three-ur5e/`. Physics works on a CPU without a display. With dependencies installed, win 100 took about three wall seconds on a Xeon Platinum 8362.

```bash
python -m pip install -r env/requirements.txt
python fetch_models.py
runner=../../skills/game2sim/scripts/run_trials.py
python "$runner" . --replay --only win --seeds 100
python "$runner" . --replay --only lose --seeds 100
python "$runner" . --replay --only lose_rule_off --seeds 100
python "$runner" . --replay --only shortcut --seeds 100
python "$runner" . --replay
python ../../skills/game2sim/scripts/check_task.py . --strict
```

To render after replay on a headless NVIDIA machine with EGL, use `MUJOCO_GL=egl python render_trial.py win --seed 100`. Output goes to `recordings/`. To let a model act, replace the body of this example and run it with an OpenGL context.

```python
from env.trial import run
from policies.plans import win

def policy(obs):
    print(obs["player"].shape, obs["wrist"].shape, obs["penalty"])
    return win(obs)

print(run(policy, 100, images=True)["notes"])
```

## Results

<!-- results -->
| Condition | Plan | Completed | Timeouts | Mean time (s) | Mean score of the game | Mean benchmark score |
|---|---|---|---|---|---|---|
| Winning plan | `win` | 16/16 | 0 | 71.24 | 0 | 45 |
| Losing plan | `lose` | 0/16 | 0 | 58.98 | 9 | 36 |
| Losing plan, tested rule off | `lose` | 16/16 | 0 | 70.33 | 0 | 45 |
| Shortcut | `shortcut` | 0/16 | 0 | 59.19 | 18 | 27 |
| Winning plan, new seeds | `win` | 16/16 | 0 | 71.28 | 0 | 45 |
<!-- /results -->

The main 16 seeds control the dice totals. The 16 extra seeds vary the same family of opening orders, faces and two orientations. Only the intentional `wrong_sum` shortcut uses a prohibited action. The tested rule stops play when there is no legal move. Disabling that rule lets the losing plan skip two misses and close 9.

**Fair-dice check.** Run `python fair_rolls.py` for exact probabilities or `python fair_rolls.py --physics --workers 4` for the [64 paired continuations](results/fair-physics.csv). Keeping 4 and 5 wins 10/64 versus 9/64 for keeping 9. The opening is still controlled. With fair dice from the start this decision occurs in just 0.02985% of rounds under these policies. See the [calculation](RULES.md#independent-dice).

## Work record

[@Undefinedx-Zhang](https://github.com/Undefinedx-Zhang) selected the comparison and requested the fair-dice test. Personal verification of the AI-assisted work and human hours are unconfirmed. OpenAI Codex assisted with design, code, experiments, analysis, videos and documentation. The maintainer identified the missing robots, action types, video and form. No core-team implementation help is recorded.

The [test log](NOTES.md) covers the rejected prototype, controller failures and independent Python 3.12 replay. The comparison uses published rules. Original-game trials, a learned policy, human difficulty and physical robot performance remain untested.
