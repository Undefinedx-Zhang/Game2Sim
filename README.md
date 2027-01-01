# Shut the Box · The last three

Trial evidence for [Game2Sim #101](https://github.com/primorLee/Game2Sim/issues/101).
[Simulation source](https://github.com/Undefinedx-Zhang/Game2Sim/tree/82ad2122b287cda18fbbf3dcb07bf0b28e39f6f7/tasks/shut-the-box-last-three) at 82ad212, task code 974ed3c4e4. MuJoCo 3.4.0 on Linux x86-64, CPU dynamics and NVIDIA EGL rendering.

- The videos show both full rounds for seed 100. Compare from 59.4 s, when 4, 5 and 9 are open. The clock freezes for two seconds at the end for readability.
- The NPZ files cover the 16 main and 16 additional seeds, plus the losing round for the video. Load with numpy.load(path, allow_pickle=False). Each has time, qpos, qvel, ctrl, cam_pos, cam_rot, action, held tile, penalty, dice and an open-tile bit mask at 20 Hz plus a terminal sample. For frame i, take pairs[offsets[i]:offsets[i+1]] for contact geom IDs. The events field holds the full JSON event history.
- Files are generated under Apache-2.0. The robot in the videos uses the [Menagerie Panda](https://github.com/google-deepmind/mujoco_menagerie/tree/75baad4273c9baa79bbafd158a96098831a96b3a/franka_emika_panda) under Apache-2.0 with modified pad contact and gripper gains and a wrist camera. All board graphics and desk models are procedural. No external game files.
