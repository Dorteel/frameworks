"""Optional online step. Keep personal reading copies out of Git."""
from pathlib import Path
from urllib.request import urlopen

PAPERS = {
    "rnn/elman-1990.pdf": "https://people.engr.tamu.edu/rgutier/web_courses/cpsc636_s10/elman1990findStructureTime.pdf",
    "cnn/lecun-1998.pdf": "https://cs.nyu.edu/~yann/2010f-G22-2565-001/diglib/lecun-98.pdf",
    "attention/bahdanau-2014.pdf": "https://arxiv.org/pdf/1409.0473",
    "transformer/vaswani-2017.pdf": "https://arxiv.org/pdf/1706.03762",
}

if __name__ == "__main__":
    failures = 0
    for name, url in PAPERS.items():
        dest = Path(__file__).parent / name
        if dest.exists():
            continue
        try:
            with urlopen(url, timeout=30) as response:
                data = response.read()
            if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
                raise ValueError("Incomplete PDF or unexpected response")
            dest.write_bytes(data)
            print("Saved", name)
        except (OSError, ValueError) as error:
            print("Could not fetch", url, error)
            failures += 1
    raise SystemExit(bool(failures))
