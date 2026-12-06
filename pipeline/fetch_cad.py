"""Fetch the pinned Vanguard r00 STL and verify its SHA-256 before saving."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

URL = ('https://raw.githubusercontent.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES/'
       'af5e2a2e5218802a871ff64665b84c5b1ca2a1cd/designs/nni-s02-vanguard/r00/exports/bath_boat_mk2.stl')
SHA256 = 'd0e01583caca52693ff28034cc9ff75bfcb40ef0c8553085ff1b24216e87c062'
MAX_BYTES = 8_000_000


def fetch(output):
    if output.exists():
        if output.stat().st_size <= MAX_BYTES and hashlib.sha256(output.read_bytes()).hexdigest() == SHA256:
            return
        raise ValueError(f'Existing file differs from the pinned CAD: {output}')
    with urlopen(URL, timeout=20) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('Downloaded STL does not match the pinned CAD')
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as destination:
        destination.write(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('build/assets/bath_boat_mk2.stl'))
    path = parser.parse_args().out
    try:
        fetch(path)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
    print(f'Verified {path}')
