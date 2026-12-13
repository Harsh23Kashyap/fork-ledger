import json
from pathlib import Path
p=Path('website')
d={'trees':json.loads(Path('inputs/trees.json').read_text()),'records':json.loads(Path('results/first/records.json').read_text()),'witnesses':json.loads(Path('results/first/witnesses.json').read_text()),'summary':json.loads(Path('results/first/summary.json').read_text())}
(p/'study.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
