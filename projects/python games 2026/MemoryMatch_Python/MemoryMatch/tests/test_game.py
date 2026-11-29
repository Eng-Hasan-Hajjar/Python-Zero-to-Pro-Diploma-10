import random
import tempfile
import unittest
from pathlib import Path
from collections import Counter
from memory_match.engine import Game, DIFFICULTIES
from memory_match.storage import Records

class GameTests(unittest.TestCase):
    def setUp(self): self.g=Game('Easy',random.Random(42))
    def pair(self):
        a=next(i for i in range(len(self.g.cards)) if i not in self.g.matched)
        b=next(i for i,s in enumerate(self.g.cards) if i!=a and s==self.g.cards[a])
        return a,b
    def test_decks(self):
        for level,(cols,rows) in DIFFICULTIES.items():
            g=Game(level)
            self.assertEqual(len(g.cards),cols*rows)
            self.assertEqual(set(Counter(g.cards).values()),{2})
    def test_match_and_streak(self):
        for expected in [100,225]:
            a,b=self.pair(); self.assertEqual(self.g.flip(a).kind,'first'); self.assertEqual(self.g.flip(b).kind,'match'); self.assertEqual(self.g.score,expected)
        self.assertEqual(self.g.accuracy,100)
    def test_miss_and_lock(self):
        b=next(i for i,s in enumerate(self.g.cards) if s!=self.g.cards[0]); self.g.flip(0)
        self.assertEqual(self.g.flip(b).kind,'miss'); self.assertTrue(self.g.locked); self.assertEqual(self.g.flip(2).kind,'ignored')
        self.g.conceal(); self.assertFalse(self.g.locked); self.assertEqual(self.g.open,[]); self.assertEqual(self.g.score,0)
    def test_invalid_moves(self):
        self.assertEqual(self.g.flip(-1).kind,'ignored'); self.assertEqual(self.g.flip(100).kind,'ignored')
        self.g.flip(0); self.assertEqual(self.g.flip(0).kind,'ignored'); self.assertEqual(self.g.moves,0)
    def test_win(self):
        while not self.g.won:
            a,b=self.pair(); self.g.flip(a); result=self.g.flip(b)
        self.assertEqual(result.kind,'win'); self.assertEqual(self.g.moves,6); self.assertEqual(self.g.pairs,6); self.assertEqual(self.g.flip(0).kind,'ignored')
    def test_miss_resets_streak(self):
        a,b=self.pair(); self.g.flip(a); self.g.flip(b)
        remaining=[i for i in range(len(self.g.cards)) if i not in self.g.matched]
        a=remaining[0]; b=next(i for i in remaining if self.g.cards[i]!=self.g.cards[a]); self.g.flip(a); self.g.flip(b)
        self.assertEqual(self.g.streak,0); self.assertEqual(self.g.score,90)

class RecordTests(unittest.TestCase):
    def test_save_reload_and_tiebreak(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'scores.json'; r=Records(path)
            self.assertTrue(r.submit('Easy',100,6,30)); self.assertFalse(r.submit('Easy',90,1,1)); self.assertTrue(r.submit('Easy',100,6,20))
            self.assertEqual(Records(path).best('Easy'),{'score':100,'moves':6,'seconds':20})
            self.assertIsNone(r.best('Hard'))
    def test_corrupted_file(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'scores.json'; path.write_text('broken'); self.assertIsNone(Records(path).best('Easy'))

if __name__=='__main__': unittest.main()
