#!/usr/bin/env python3
"""Create a private local credentials file, without putting passwords in shell history."""
import os
from pathlib import Path
from getpass import getpass
import yaml

root = Path.home() / '.config/tapo_ros2'
root.mkdir(mode=0o700, parents=True, exist_ok=True)
path = root / 'credentials.yaml'
if path.exists():
    raise SystemExit(f'{path} already exists; edit it locally or move it first.')
config = root / 'cameras.yaml'
if not config.exists():
    config = Path(__file__).resolve().parent / 'tapo_camera/config/cameras.yaml'
cameras = yaml.safe_load(config.read_text())['cameras']
cloud = getpass('Shared TP-Link cloud password: ')
entries = {key: {'password': getpass(f'{key} local camera password: ')} for key, value in cameras.items() if value.get('enabled', True)}
if not cloud or any(not v['password'] for v in entries.values()):
    raise SystemExit('Passwords cannot be empty.')
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as f:
    yaml.safe_dump({'cloud_password': cloud, 'cameras': entries}, f)
print(f'Saved private credentials to {path}')
