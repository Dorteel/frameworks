"""Pure helpers, independent of ROS."""
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
import os
import math


def rtsp_url(host, user, password, stream):
    if stream not in ('stream1', 'stream2'):
        raise ValueError('invalid stream')
    return f'rtsp://{quote(user, safe="")}:{quote(password, safe="")}@{host}:554/{stream}'


def safe_path(root, filename, suffix, existing=False):
    if not filename or Path(filename).name != filename or filename in ('.', '..'):
        raise ValueError('use a filename, not a path')
    if Path(filename).suffix.lower() != suffix:
        raise ValueError(f'filename must end in {suffix}')
    root = Path(root).resolve()
    p = root / filename
    if p.is_symlink() or p.resolve().parent != root:
        raise ValueError('unsafe path')
    if existing and not p.is_file():
        raise FileNotFoundError(filename)
    if not existing and p.exists():
        raise FileExistsError(filename)
    return p


def check_date(value):
    if len(value) != 8 or not value.isascii() or not value.isdigit():
        raise ValueError('date must be YYYYMMDD')
    datetime.strptime(value, '%Y%m%d')
    return value


def positive(value, maximum):
    if not math.isfinite(value) or not 0 < value <= maximum:
        raise ValueError(f'value must be in (0, {maximum}]')
    return value


def credentials(prefix):
    return tuple(os.environ[prefix + '_' + k] for k in ('USER','PASSWORD','CLOUD_PASSWORD'))


def validate_move(pan, tilt):
    # Conservative per-command bounds, not claimed hardware limits.
    if not all(type(v) is int and -30 <= v <= 30 for v in (pan, tilt)):
        raise ValueError('pan and tilt must be integers between -30 and 30')
    if pan == tilt == 0:
        raise ValueError('movement cannot be zero on both axes')
    return pan, tilt
