import json
from pathlib import Path

class Records:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path.home()/'.velocity_racing'/'records.json'
        self.data = {}
        try:
            raw = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(raw, dict): self.data = {k:v for k,v in raw.items() if isinstance(v,int) and v>=0}
        except (OSError, ValueError): pass
    def best(self, mode): return self.data.get(mode,0)
    def save(self, mode, score):
        if score <= self.best(mode): return False
        self.data[mode] = score
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix('.tmp'); tmp.write_text(json.dumps(self.data), encoding='utf-8'); tmp.replace(self.path)
        except OSError: pass
        return True
