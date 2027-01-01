# Assets and evidence

| File or folder | Origin and license | Preparation and changes |
|---|---|---|
| `downloads/franka_emika_panda` | [Google DeepMind MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/75baad4273c9baa79bbafd158a96098831a96b3a/franka_emika_panda) from the Franka Emika description, [Apache-2.0](https://github.com/google-deepmind/mujoco_menagerie/blob/75baad4273c9baa79bbafd158a96098831a96b3a/franka_emika_panda/LICENSE) | Run `python fetch_panda.py` here. This checks out the pinned folder with its license. The downloaded files are unchanged. At load, replace the home keyframe with IK initialization, update contact settings, fingertip friction and gripper servo gains and mount the wrist camera. |
| `env/scene.py`, `env/decor.py`, `env/finish.py` | Original procedural geometry, artwork and materials for this task, Apache-2.0 | Board, spring key, numbered blocks, dice indicators, table, lights, cup, pencil and notebook are built at load. Text uses Pillow's bundled default font. No font files distributed. |
| `preview.jpg` | Frame from the winning round at 59.45 s, Apache-2.0 | Captured from the encoded player and wrist views with the live score overlay. |
| `recordings/`, `videos/` | [Fixed evidence archive](https://github.com/Undefinedx-Zhang/Game2Sim/tree/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63), Apache-2.0 | MuJoCo states for all main and extra layouts plus the losing video trial. Original H.264 videos encoded with `imageio-ffmpeg` using `render_trial.py`. No external audio or game files. |

## Retrieve the evidence

The evidence branch is separate so a checkout of the task does not download video. From the task directory, download one recording and play it back with an available OpenGL context.

```bash
mkdir -p recordings
curl -fL https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63/recordings/win-100.npz -o recordings/win-100.npz
python render_trial.py win --seed 100
```

[SHA-256 manifest](https://raw.githubusercontent.com/Undefinedx-Zhang/Game2Sim/ccde1ecaaf60ef1afcea4a3aaf61b84c48601c63/SHA256SUMS). Each NPZ loads with `numpy.load(path, allow_pickle=False)`. The archive stores time, joint and free-body coordinates and velocities, actuator commands, camera transforms, action, held tile, penalty, revealed dice and the open-number mask. Contact geom pairs for frame i occupy `pairs[offsets[i]:offsets[i+1]]`. Parse `str(data["events"])` with `json.loads`. Sample rate is 20 Hz plus a terminal state. The two-second hold only affects video playback.
