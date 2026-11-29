import unittest, tempfile
from pathlib import Path
from car_racing.engine import Race, Thing, PLAYER_Y, ROAD_LEFT, ROAD_RIGHT
from car_racing.storage import Records

class TestRace(unittest.TestCase):
    def test_motion(self):
        r=Race(seed=4); r.step(.05); self.assertGreater(r.speed,0); self.assertGreater(r.distance,0)
    def test_steering_limits(self):
        r=Race(); r.spawn_timer=999; r.coin_timer=999
        for _ in range(80):r.step(.05,{'left'})
        self.assertEqual(r.x,ROAD_LEFT+29)
        for _ in range(80):r.step(.05,{'right'})
        self.assertEqual(r.x,ROAD_RIGHT-29)
    def test_collision(self):
        r=Race(); r.objects=[Thing(r.x,PLAYER_Y,'car')]; r.step(.01); self.assertFalse(r.alive)
    def test_coin(self):
        r=Race(); r.objects=[Thing(r.x,PLAYER_Y,'coin')]; r.step(.01); self.assertEqual(r.coins,1); self.assertGreaterEqual(r.score,100); self.assertEqual(r.objects,[])
    def test_nitro(self):
        r=Race(); r.step(.05,{'boost'}); self.assertLess(r.nitro,100); self.assertTrue(r.boosting)
    def test_brake(self):
        a,b=Race(),Race(); a.step(.05); b.step(.05,{'brake'}); self.assertLess(b.speed,a.speed)
    def test_passed(self):
        r=Race(); r.objects=[Thing(154,750,'car')]; r.step(.01); self.assertEqual(r.passed,1)
    def test_record(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.json'; r=Records(p); self.assertTrue(r.save('PRO',100)); self.assertFalse(r.save('PRO',90)); self.assertEqual(Records(p).best('PRO'),100)
    def test_corrupt_storage(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.json'; p.write_text('broken'); self.assertEqual(Records(p).best('PRO'),0)
    def test_level(self):
        r=Race(); r.distance=1400; self.assertEqual(r.level,3)
