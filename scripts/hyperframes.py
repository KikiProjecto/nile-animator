#!/usr/bin/env python3
"""Run the pinned HyperFrames CLI with usage/identity telemetry disabled."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def run(arguments):
    windows = sys.platform == 'win32'
    executable = shutil.which('npx.cmd' if windows else 'npx')
    if not executable:
        raise ValueError('npx is missing; follow docs/INSTALL.md before running this route')
    environment = os.environ.copy()
    environment.update({'HYPERFRAMES_NO_TELEMETRY': '1', 'DO_NOT_TRACK': '1'})
    command = [executable]
    if windows:
        # Bypass cmd.exe so shell metacharacters in paths stay literal arguments.
        cli = Path(executable).resolve().parent / 'node_modules/npm/bin/npx-cli.js'
        node = shutil.which('node')
        if not node or not cli.is_file():
            raise ValueError('Node/npm npx-cli.js is missing beside npx.cmd; use a reviewed Node/npm installation')
        command = [node, str(cli)]
    return subprocess.call([*command, '--yes', 'hyperframes@0.10.10', *arguments],
                           env=environment)


if __name__ == '__main__':
    try:
        sys.exit(run(sys.argv[1:] or ['--help']))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
