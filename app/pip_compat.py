"""Pick a supported pip progress mode without requiring a pip upgrade."""
import os
import re
import subprocess


def install_command(python):
    cmd = [str(python), '-m', 'pip', 'install']
    # Explicit CLI and safe inherited env: a freshly created venv may only
    # recognize on/off, even if the app's own interpreter supports raw.
    env = dict(os.environ, PIP_PROGRESS_BAR='on')
    mode = 'on'
    try:
        p = subprocess.run(cmd + ['--help'], env=env, capture_output=True,
                           text=True, errors='replace', timeout=30,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if p.returncode == 0:
            section = p.stdout.partition('--progress-bar')[2].split('\n  --', 1)[0]
            if re.search(r'\braw\b', section):
                mode = 'raw'
    except (OSError, subprocess.SubprocessError):
        pass
    return cmd + ['--progress-bar', mode]
