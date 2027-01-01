# Reproduction notes

[Proposal 101](https://github.com/primorLee/Game2Sim/issues/101) records the choice between a large and two small tiles and the request to check fair dice. The Linux run used simulation commit `82ad212` and code digest `974ed3c4e4`. The prototype targeted Apple silicon. Results here were produced on a Xeon Platinum 8362 using Python 3.11.4 with CPU physics. NVIDIA EGL was used for camera output.

## Measurements

The measurements below use the evaluated scene. Values refer to the simulator. There was no physical hardware calibration.

| Quantity | Observation or setting |
|---|---|
| Payload and grip | Each tile weighs 35 g (0.343 N). During unsupported two-finger holds the mean joint opening was 45.95 mm in win 100, spanning a 46 mm face. The unloaded opening reaches 80 mm. The pad sliding coefficient is 2. The tendon force cap is 100 N, separate from actual contact force. |
| Reach | Board centres are 0.375 and 0.565 m along x, up to 0.224 m either side in y. All nine positions were lifted and released in each win. Carry height is commanded at 0.152 m. |
| Motion | At 20 Hz, peak hand-origin speeds for win 100 were 0.862 m/s on reach and 0.558 m/s on carry, from adjacent samples within each phase using forward kinematics. Peak sampled arm joint speed was 1.783 rad/s or less. The first four arm torque limits are 87 Nm, the last three 12 Nm. |
| Key | Peak observed travel was 8.39 mm in win 100. The spring settled at about 0.64 mm without a press in the idle run. |
| Timing | Win 100 took 3.68 s to reveal the first roll, another 2.85 s to register the first lift, then 3.40 s to verify release and clear. Simulation step 2 ms, control interval 10 ms. |
| Space | The base is fixed, so driving, turning and pushing loads through doorways do not apply. The layout scan subtracts a conservative 40 mm projected width from adjacent lane spacing. Its minimum over seeds 0–159 was 11.208 mm. It does not test dynamics. |

## Checks and failures

- The first parallel launch inherited a Python without MuJoCo. The affected rows were retried with an explicit virtual environment. No crashed rows are counted.
- A missing system EGL loader initially prevented rendering. Installing the matching Ubuntu libegl1 library locally enabled the camera test. Headless trials work without EGL.
- The idle plan on seed 17 ran to the 120 s watchdog, with no score. Maximum absolute drift in the tiles' generalized coordinates was under 0.000006 in that recording. With only exact-sum checking disabled the shortcut completed seed 100 in 77.54 s.
- Every table trace was compared with the recorded JSON events, including failed trials. Each reference win has eight presses, eight scored sets, nine lifts and nine placements. The 16 ordinary losses all end on a missing legal combination. The 16 shortcut runs end on the excess sum.
- The camera and event overlays are reconstructed from 20 Hz state samples. The notebook beside the board is decorative. Score changes appear on the live overlay and in the event log.
- The proposed search for a reversal found none under the current rules. The paired continuation analysis in RULES.md explains why. A comparison using different dice for the two plans would not answer the same question.

## Scope

The scripted opening makes the strategic comparison frequent enough to test. The shared default strategy almost never reaches the same decision on independent dice. The generalization check changes layouts and opening orders within this family. It does not establish robustness to different equipment, a learned policy or arbitrary gameplay. Human review of the evidence and maintainer classification remain separate from the automated checks.

## Camera and clean-copy verification

A camera-enabled wrapper around the reference plan received 16 observations on seed 100. Both RGB arrays and only the four public game fields were present. The round shut in 85.64 s and all 59 JSON events matched the non-rendering trace. In-memory dice tuples become arrays in JSON, so compare the serialized events. A fresh Python 3.12.16 environment, a second checkout and a second pinned asset download reproduced all 80 trials with the default strict replay comparison. The idle policy on seed 100 also stopped at the watchdog.
