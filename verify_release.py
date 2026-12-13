import hashlib
import json
from pathlib import Path
root=Path(__file__).parent
for name,digest in json.loads((root/'EVIDENCE_SEAL.json').read_text()).items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
expected={'trees':json.loads((root/'inputs/trees.json').read_text()),'records':json.loads((root/'results/first/records.json').read_text()),'witnesses':json.loads((root/'results/first/witnesses.json').read_text()),'summary':json.loads((root/'results/first/summary.json').read_text())}
assert json.loads((root/'website/study.json').read_text())==expected
manifest=json.loads((root/'WEBSITE_RELEASE.json').read_text())
actual={str(p.relative_to(root/'website')):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'website').rglob('*')) if p.is_file()}
assert actual==manifest
print('10 science seals, full study projection and all runtime file hashes verified')
