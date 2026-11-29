"""Independent arcade racing simulation (no GUI dependencies)."""
from dataclasses import dataclass
import random

WIDTH, HEIGHT = 620, 660
ROAD_LEFT, ROAD_RIGHT = 76, 544
LANES = (154, 310, 466)
PLAYER_Y = 548
COLORS = ('#f97316', '#a78bfa', '#f43f5e', '#eab308', '#38bdf8')
DIFFICULTY = {'ROOKIE': (210, 1.65), 'PRO': (270, 1.30), 'ELITE': (330, 1.03)}

@dataclass
class Thing:
    x: float
    y: float
    kind: str
    color: str = '#facc15'
    drift: float = 0

class Race:
    def __init__(self, difficulty='ROOKIE', seed=None):
        self.rng = random.Random(seed)
        self.difficulty = difficulty
        self.reset()

    def reset(self):
        self.x = float(LANES[1]); self.speed = 0.; self.distance = 0.
        self.elapsed = 0.; self.coins = 0; self.passed = 0; self.nitro = 100.
        self.objects = []; self.spawn_timer = .65; self.coin_timer = 2.2
        self.alive = True; self.boosting = False; self.scroll = 0.; self.crash = None

    @property
    def score(self): return int(self.distance * 2) + self.coins * 100 + self.passed * 50
    @property
    def level(self): return 1 + int(self.distance // 700)
    @property
    def kmh(self): return int(self.speed * .54)

    def spawn(self):
        # Never spawn multiple opponents in the same row; preserve escape lanes.
        blocked = {min(LANES, key=lambda lane: abs(lane - o.x)) for o in self.objects if o.kind == 'car' and o.y < 115}
        choices = [lane for lane in LANES if lane not in blocked]
        if choices:
            self.objects.append(Thing(self.rng.choice(choices), -65, 'car', self.rng.choice(COLORS), self.rng.uniform(-18, 30)))

    def step(self, dt, keys=()):
        if not self.alive or dt <= 0: return
        dt = min(dt, .05)
        base, interval = DIFFICULTY[self.difficulty]
        self.elapsed += dt
        self.boosting = 'boost' in keys and self.nitro > 1 and 'brake' not in keys
        target = min(535, base + (self.level - 1) * 24)
        if 'up' in keys: target += 65
        if 'brake' in keys: target *= .53
        if self.boosting:
            target += 165; self.nitro = max(0, self.nitro - 35*dt)
        else: self.nitro = min(100, self.nitro + 9*dt)
        self.speed += (target - self.speed) * min(1, dt*2.7)
        steering = int('right' in keys) - int('left' in keys)
        self.x = max(ROAD_LEFT+29, min(ROAD_RIGHT-29, self.x + steering*310*dt))
        self.distance += self.speed*dt*.15
        self.scroll = (self.scroll+self.speed*dt) % 80
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn(); self.spawn_timer = max(.66, interval - (self.level-1)*.08)
        self.coin_timer -= dt
        if self.coin_timer <= 0:
            self.objects.append(Thing(self.rng.choice(LANES), -35, 'coin'))
            self.coin_timer = self.rng.uniform(1.7, 2.7)
        remaining = []
        for o in self.objects:
            o.y += (self.speed*(.76 if o.kind == 'car' else 1.) + o.drift)*dt
            if o.kind == 'car' and abs(o.x-self.x) < 43 and abs(o.y-PLAYER_Y) < 79:
                self.alive = False; self.crash = o
            if o.kind == 'coin' and abs(o.x-self.x) < 39 and abs(o.y-PLAYER_Y) < 52:
                self.coins += 1; self.nitro = min(100, self.nitro+14); continue
            if o.y > HEIGHT+85:
                if o.kind == 'car': self.passed += 1
            else: remaining.append(o)
        self.objects = remaining
