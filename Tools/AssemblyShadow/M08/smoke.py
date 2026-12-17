"""Start a signed Harbor development Player. Stop after the scene marker. No patch activation."""
import argparse
from pathlib import Path
import subprocess
import time
from verify_harbor import verify_player


def launch(job, mode):
    root = job / 'project/HybridCLRData/AssemblyShadow'
    receipt = verify_player(root, mode)
    app = root / 'Players' / mode / 'Harbor-01/Harbor-01.app'
    log = job / (mode + '.player.log')
    if log.exists() or log.is_symlink():
        raise FileExistsError(log)
    with (job / (mode + '.stdout')).open('xb') as output:
        command = [app / 'Contents/MacOS/project', '-batchmode', '-nographics', '-logFile', log]
        player = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if player.poll() is not None:
                    raise RuntimeError(f'Early Player exit {player.returncode}')
                if log.exists() and '[HarborFixture] bootstrap scene loaded' in log.read_text(errors='replace'):
                    print(mode, player.pid, receipt['nativeLibrarySha256'], 'bootstrap observed')
                    return
                time.sleep(.25)
            raise TimeoutError(str(log))
        finally:
            if player.poll() is None:
                player.terminate()
                player.wait(timeout=20)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=Path)
    directory = parser.parse_args().job.resolve(strict=True)
    for variant in ('ON', 'OFF'):
        launch(directory, variant)
