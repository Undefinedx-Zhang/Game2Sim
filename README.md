# Shut the Box · three arms play the same round

[Task source, replay script and trial tables](https://github.com/Undefinedx-Zhang/Game2Sim/tree/336ed5701095c57805f49e2c7d31ed24150697f4/tasks) for [Game2Sim #107](https://github.com/primorLee/Game2Sim/pull/107). The final table version is f0bdc2e. Making the layout checker compatible with Python 3.9 left the simulation unchanged. All 240 recomputed table trials produced byte-identical state archives to 434ce0d. The extra fair continuations were recorded at 434ce0d.

| Arm | Hand | Video at seed 100 | Task under tasks/ |
|---|---|---|---|
| Franka Emika Panda | Panda gripper | [Win](panda/win-100.mp4) · [Loss](panda/lose-100.mp4) | shut-the-box-last-three |
| Universal Robots UR5e | Panda gripper | [Win](ur5e/win-100.mp4) | shut-the-box-last-three-ur5e |
| KUKA LBR iiwa 14 R820 | Wonik Allegro right hand | [Win](iiwa/win-100.mp4) | shut-the-box-last-three-iiwa |

The seed fixes both the orientation of the hinged rack and the dice sequence. Press for two faces, flip an exact sum and pull the bar to confirm. On the sixth roll choose between 9 and 4 + 5. The following 4 decides the loss. A zero penalty shuts the box. The controlled comparison does not estimate ordinary win rates.

Each directory has a wide view, close-up, action, side views of the three contacts, final rack, camera inputs and a preview. MuJoCo 3.4.0 draws the scene in the observations and films. The score strip is drawn separately. The movies are silent, at 1× and 20 fps with a two-second hold at the end.

Each recordings directory has 32 winning trials (100–115 and 200–215), the loss at seed 100 and one run for every supplemental seed (300–363) in fair/. In the supplemental runs the plan called win can lose. Only the continuation after the controlled choice is fair. There are 291 NPZ files in all. The tables also include the rule-off and shortcut trials, which can be regenerated from source.

Load with numpy.load(path, allow_pickle=False). Each frame contains time, qpos, qvel, ctrl, cam_pos, cam_rot, action, touch_body (target body ID during contact, zero otherwise), penalty, dice and mask (bit 0 is tile 1). Nothing is carried. For frame i the contact geom IDs are pairs[offsets[i]:offsets[i+1]]. The field events is a JSON string. Sampling is at 20 Hz plus the terminal state. Scoring uses contacts at 500 Hz in the simulation. Copy the selected file into recordings/ in the corresponding task and run python render_trial.py win --seed 100 after model setup. Run sha256sum -c SHA256SUMS here to check the archive.

Original task material is under Apache-2.0. The robot images use [MuJoCo Menagerie models](https://github.com/google-deepmind/mujoco_menagerie/tree/75baad4273c9baa79bbafd158a96098831a96b3a). The associated terms and credits are in licenses/. The model files are fetched separately. No game files or audio are included.
