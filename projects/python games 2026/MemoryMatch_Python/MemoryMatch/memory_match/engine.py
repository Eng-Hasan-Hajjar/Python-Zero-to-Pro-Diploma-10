"""Pure game rules: no GUI or system dependencies."""
from dataclasses import dataclass
import random

SYMBOLS = ('diamond','star','moon','bolt','heart','leaf','sun','ring','flower','kite','crown','planet')
DIFFICULTIES = {'Easy': (4, 3), 'Medium': (4, 4), 'Hard': (6, 4)}

@dataclass(frozen=True)
class Move:
    kind: str
    first: int | None = None
    second: int | None = None

class Game:
    def __init__(self, difficulty='Medium', rng=None):
        self.difficulty = difficulty
        self.cols, self.rows = DIFFICULTIES[difficulty]
        self.total_pairs = self.cols * self.rows // 2
        self.cards = list(SYMBOLS[:self.total_pairs]) * 2
        (rng or random.Random()).shuffle(self.cards)
        self.matched = set()
        self.open = []
        self.moves = 0
        self.score = 0
        self.streak = 0
        self.locked = False

    @property
    def pairs(self): return len(self.matched) // 2
    @property
    def won(self): return self.pairs == self.total_pairs
    @property
    def accuracy(self): return round(100 * self.pairs / self.moves) if self.moves else 0

    def flip(self, index):
        if self.locked or self.won or not 0 <= index < len(self.cards) or index in self.matched or index in self.open:
            return Move('ignored')
        self.open.append(index)
        if len(self.open) == 1: return Move('first', index)
        a, b = self.open
        self.moves += 1
        if self.cards[a] == self.cards[b]:
            self.matched.update((a,b))
            self.open.clear()
            self.streak += 1
            self.score += 100 + 25 * (self.streak - 1)
            return Move('win' if self.won else 'match', a, b)
        self.streak = 0
        self.score = max(0, self.score - 10)
        self.locked = True
        return Move('miss', a, b)

    def conceal(self):
        if self.locked:
            self.open.clear()
            self.locked = False
