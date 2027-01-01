"""Single episode driver, also used by the evidence renderer and camera policies."""

from env.rules import Game, schedule, TILES
from env.layout import start, LIMIT
from policies import plans


def describe(seed):
    poses = start(seed)
    gap = min(b[1] - a[1] for a, b in zip(poses, poses[1:])) - 0.040
    return {
        "minimum_clearance_mm": round(gap * 1000, 3),
        "problems": [] if gap > 0.009 else ["tiles too close"],
        "layout": [poses, schedule(seed)],
    }


class Watchdog(Exception):
    pass


def reset(m, seed):
    import mujoco as mj
    from math import cos, sin
    from env.control import ik, PARK

    d = mj.MjData(m)
    d.qpos[:7] = ik(m, PARK)
    d.qpos[7:9] = 0.04
    for n, (x, y, a) in enumerate(start(seed), 1):
        q = d.joint(f"free{n}").qpos
        q[:2] = x, y
        q[3:] = cos(a / 2), 0, 0, sin(a / 2)
    mj.mj_forward(m, d)
    d.ctrl[:7] = d.qpos[:7] + d.qfrc_bias[:7] / m.actuator_gainprm[:7, 0]
    d.ctrl[7] = 255
    return d


def run(plan, seed, rules_off=(), *, faces=None, images=False, archive=None):
    import mujoco as mj
    from env.control import Motor
    from env.scene import model, ROOT
    from env.detect import Sensors
    from env.record import Record
    from env.views import Eyes

    m = model()
    d = reset(m, seed)
    game = Game(rules_off)
    rolls = list(schedule(seed) if faces is None else faces)
    initial = dict(q=d.qpos.round(6).tolist(), rolls=rolls)
    play = plan if callable(plan) else getattr(plans, plan)
    sensor = Sensors(m, d)
    rec = Record()
    eyes = Eyes(m) if images else None
    step = 0
    roll_i = 0
    held = False
    rec.add(d, game, "start", 0)

    def advance(label, steps):
        nonlocal step, held
        mj.mj_step(m, d, nstep=steps)
        step += steps
        game.seconds = round(d.time, 3)
        sensor.update()
        if sensor.grasped and not held:
            held = True
            game.note("lift", tile=sensor.n)
        if step % 25 == 0:
            rec.add(d, game, label, sensor.held)
        if game.seconds >= LIMIT:
            raise Watchdog()

    motor = Motor(m, d, advance)
    try:
        while not game.over:
            obs = {
                "open": tuple(sorted(game.open)),
                "total": game.roll,
                "dice": game.last,
                "penalty": game.penalty,
            }
            if images:
                mj.mj_forward(m, d)
                obs.update(eyes.see(d, game.last))
            cmd = play(obs)
            game.note("tool", args=list(cmd))
            if cmd == ("press",):
                sensor.reset()
                motor.press()
                if not sensor.pressed:
                    game.stop("missed_key")
                elif roll_i >= len(rolls):
                    game.stop("rolls_exhausted")
                else:
                    game.note("press")
                    game.reveal(rolls[roll_i])
                    roll_i += 1
            elif cmd[0] == "bank":
                nums = cmd[1:]
                if (
                    not nums
                    or len(set(nums)) != len(nums)
                    or not set(nums) <= game.open
                ):
                    game.stop("not_open")
                    break
                for n in nums:
                    held = False
                    sensor.reset(n)
                    motor.transfer(n)
                    if not (sensor.grasped and sensor.rest.count >= sensor.rest.frames):
                        game.stop(
                            "unearned_move",
                            tile=n,
                            grasped=sensor.grasped,
                            resting_frames=sensor.rest.count,
                        )
                        break
                    game.note("placed", tile=n)
                if not game.over:
                    if not sensor.stable((set(TILES) - game.open) | set(nums)):
                        game.stop("bank_disturbed")
                    else:
                        game.close(nums)
            elif cmd == ("wait",):
                for _ in range(100):
                    advance("wait", 5)
            else:
                raise ValueError(cmd)
    except Watchdog:
        game.stop("watchdog")
    finally:
        if eyes:
            eyes.close()
        rec.add(d, game, "end", sensor.held)
        name = play.__name__ + "".join("_no_" + s for s in rules_off)
        rec.save(archive or ROOT / "recordings" / f"{name}-{seed}.npz", game.events)
    return dict(
        completed=game.completed,
        timed_out=game.timed_out,
        seconds=game.seconds,
        source_score=game.penalty,
        benchmark_score=45 - game.penalty,
        start=initial,
        events=game.events,
        notes=game.events[-1]["event"],
    )
