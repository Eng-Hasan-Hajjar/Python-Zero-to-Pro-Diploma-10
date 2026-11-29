"""Local, fault-tolerant best scores."""
import json
from pathlib import Path

class Records:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else Path.home() / '.memory_match' / 'records.json'
        self.data = {}
        try:
            raw = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(raw, dict):
                self.data = {k:v for k,v in raw.items() if isinstance(v,dict) and all(type(v.get(x)) is int and v[x]>=0 for x in ('score','moves','seconds'))}
        except (OSError, ValueError): pass

    def best(self, level): return self.data.get(level)

    def submit(self, level, score, moves, seconds):
        new = dict(score=score, moves=moves, seconds=seconds)
        old = self.best(level)
        rank = lambda r: (r['score'], -r['moves'], -r['seconds'])
        if old is not None and rank(new) <= rank(old): return False
        self.data[level] = new
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps(self.data, indent=2), encoding='utf-8')
            temp.replace(self.path)
        except OSError: pass
        return True
