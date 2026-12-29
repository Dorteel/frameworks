"""Isolated process for the synchronous pytapo API and its async downloader."""
import asyncio
import json
import sys
from pathlib import Path
from .core import credentials, validate_move


def main():
    host, prefix, operation, *args = sys.argv[1:]
    from pytapo import Tapo
    user, password, cloud = credentials(prefix)
    camera = Tapo(host, user, password, cloudPassword=cloud)
    if operation == 'list':
        print(json.dumps(camera.getRecordings(args[0])))
    elif operation == 'move':
        pan, tilt = validate_move(*map(int, args))
        response = camera.moveMotor(pan, tilt)
        print(json.dumps(response))
    elif operation == 'download':
        from pytapo.media_stream.downloader import Downloader
        start, end, filename = args
        path = Path(filename)
        downloader = Downloader(camera, int(start), int(end), camera.getTimeCorrection(), str(path.parent) + '/', None, False, 50, fileName=path.name)
        async def run():
            async for status in downloader.download():
                print(str(status), flush=True)
        asyncio.run(run())
    else:
        raise ValueError('unknown operation')

if __name__ == '__main__':
    try:
        main()
    except Exception:
        # Avoid leaking camera credentials through exception strings.
        print('Camera API operation failed', file=sys.stderr)
        sys.exit(1)
