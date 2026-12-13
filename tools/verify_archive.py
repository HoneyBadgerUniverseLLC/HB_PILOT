"""Verify the published photo subset against the preserved full manifest."""
import hashlib
from pathlib import Path

archive = Path(__file__).resolve().parents[1] / 'freddie' / 'original'
manifest = dict(line.split(maxsplit=1)[::-1] for line in
                (archive / 'PHOTO_SHA256SUMS').read_text().splitlines() if line.strip())
expected = {f'IMG_{i}.jpeg' for i in range(1602, 1631)}
actual = {p.name for p in (archive / 'photos').glob('*.jpeg')}
if actual != expected:
    raise SystemExit(f'Unexpected archive set: missing={expected-actual}, extra={actual-expected}')
for name in sorted(expected):
    digest = hashlib.sha256((archive / 'photos' / name).read_bytes()).hexdigest()
    if manifest.get(name) != digest:
        raise SystemExit(f'Checksum mismatch: {name}')
print(f'Verified {len(expected)} archived photographs; {len(set(manifest)-expected)} other manifest entries are not published.')
