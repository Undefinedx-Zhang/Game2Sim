"""Install just the Apache-2.0 Panda folder from a pinned Menagerie revision."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree

REV = "75baad4273c9baa79bbafd158a96098831a96b3a"
URL = "https://github.com/google-deepmind/mujoco_menagerie.git"
FOLDER = "franka_emika_panda"


def install():
    root = Path(__file__).resolve().parent / "downloads"
    root.mkdir(exist_ok=True)
    target = root / FOLDER
    if (target / ".revision").is_file() and (target / ".revision").read_text() == REV:
        return
    with TemporaryDirectory(dir=root) as tmp:

        def git(*args):
            subprocess.run(["git", *args], cwd=tmp, check=True)

        git("init", "-q")
        git("remote", "add", "origin", URL)
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "--depth=1", "--filter=blob:none", "origin", REV)
        git("checkout", "FETCH_HEAD", "--", FOLDER)
        copytree(Path(tmp) / FOLDER, target, dirs_exist_ok=True)
    (target / ".revision").write_text(REV)


if __name__ == "__main__":
    install()
