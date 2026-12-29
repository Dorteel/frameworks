"""Read and validate camera inventory and private credentials before launching."""
import ipaddress
import os
import re
from pathlib import Path
import yaml


def load_yaml(path):
    with Path(path).expanduser().open() as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError('Expected YAML mapping')
    return data


def camera_specs(config_path, credentials_path):
    cameras = load_yaml(config_path).get('cameras')
    if not isinstance(cameras, dict) or not cameras:
        raise ValueError('Expected nonempty cameras mapping')
    secrets_path = Path(credentials_path).expanduser()
    if secrets_path.exists():
        if secrets_path.stat().st_mode & 0o077:
            raise ValueError('Credentials file must be private (chmod 600)')
        secrets = load_yaml(secrets_path)
    else:
        secrets = {}
    result, namespaces, hosts, roots = [], set(), set(), set()
    for key, cfg in cameras.items():
        if not isinstance(key, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', key) or not isinstance(cfg, dict):
            raise ValueError('Invalid camera entry')
        enabled = cfg.get('enabled', True)
        if type(enabled) is not bool:
            raise ValueError(f'{key}: enabled must be boolean')
        if not enabled:
            continue
        host = str(ipaddress.IPv4Address(cfg['host']))
        namespace = cfg.get('namespace', '/room/' + key)
        if not isinstance(namespace, str) or not re.fullmatch(r'(?:/[A-Za-z_][A-Za-z0-9_]*)+', namespace):
            raise ValueError(f'{key}: invalid namespace')
        root = str(Path(cfg.get('output_dir', '~/tapo_recordings/' + key)).expanduser().resolve())
        if namespace in namespaces or host in hosts or root in roots:
            raise ValueError(f'{key}: duplicate namespace, host or output directory')
        namespaces.add(namespace); hosts.add(host); roots.add(root)
        stream, transport = cfg.get('stream', 'stream2'), cfg.get('transport', 'tcp')
        if stream not in ('stream1', 'stream2') or transport not in ('tcp', 'udp'):
            raise ValueError(f'{key}: invalid stream or transport')
        prefix = 'TAPO' + key[6:] if re.fullmatch(r'camera[0-9]+', key) else 'TAPO_' + key.upper()
        entry = secrets.get('cameras', {}).get(key, {})
        env = {prefix+'_USER': cfg.get('username'),
               prefix+'_PASSWORD': entry.get('password'),
               prefix+'_CLOUD_PASSWORD': entry.get('cloud_password', secrets.get('cloud_password'))}
        env = {k: os.environ.get(k, v) for k,v in env.items()}
        if not all(isinstance(v, str) and v for v in env.values()):
            raise ValueError(f'{key}: missing credentials; run setup_credentials.py or set {prefix}_* variables')
        params = dict(host=host, credential_prefix=prefix, output_dir=root, stream=stream, transport=transport)
        for field in ('publish_hz', 'history_timeout', 'history_python'):
            if field in cfg:
                params[field] = float(cfg[field]) if field != 'history_python' else str(cfg[field])
        result.append((namespace, params, env))
    return result
