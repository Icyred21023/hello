"""Hero-proficiency fingerprints and progression tracking for known players."""
import math
from fingerprint_db import Fingerprint_DB, fingerprint_db


class Fingerprint:
    db = fingerprint_db

    def __init__(self, player=None):
        self.bCreated = False
        self.id = None
        self.name = None
        self.proficiency = {}
        self.quality = 0
        if player is not None:
            self.create_fingerprint(player)
    def get_quality_score(self, proficiency=None):
        if proficiency is None:
            proficiency = self.proficiency

        total = 0
        count = 0

        for hero in proficiency.values():
            level = hero["level"]

            if level > 1:
                total += level - 1
                count += 1

        return total * count
    def create_fingerprint(self, player):
        """Extract proficiency and retain a known, unmasked name if supplied."""
        heroes = player.get('proficiency') or []
        result = {}
        for hero in heroes:
            hero_id = str(int(hero['hero_id']))
            level = int(hero['level'])
            points = int(hero.get('points') or 0)
            if level < 0 or points < 0:
                raise ValueError(f'Negative proficiency for hero {hero_id}')
            if hero_id in result:
                raise ValueError(f'Duplicate hero {hero_id}')
            result[hero_id] = {'level': level, 'points': points}
        self.proficiency = result
        self.bCreated = True
        self.quality = self.get_quality_score()
        self.id = None
        name = player.get("name")
        self.name = name.strip() if isinstance(name, str) and name.strip() and "*" not in name else None
        return self.proficiency

    def add_name(self, name):
        if not isinstance(name, str) or not name.strip() or '*' in name:
            raise ValueError('A known, unmasked name is required')
        self.name = name.strip()
        self.id = None
        return self

    def save_fingerprint(self):
        self.id = self.db.save_fingerprint(self)
        
        return self.id

    @staticmethod
    def get_quality_factor(quality, curve="quartic", full_quality=425):
        curves = {
            "linear": 1,
            "quadratic": 2,
            "cubic": 3,
            "quartic": 4,
            "quintic": 5
        }

        if curve not in curves:
            raise ValueError(f"Invalid curve type: {curve}")

        if full_quality <= 0:
            raise ValueError("full_quality must be greater than 0")

        power = curves[curve]
        normalized = max(0.0, min(quality / full_quality, 1.0))

        return 1.0 - (1.0 - normalized) ** power

    @classmethod
    def load_fingerprint(cls, fingerprint_id):
        data = cls.db.load_fingerprint(fingerprint_id)
        if data is None:
            return None
        obj = cls()
        obj.id = data['id']
        obj.name = data['name']
        obj.proficiency = data['proficiency']
        return obj

    @classmethod
    def init_fingerprint_db(cls):
        cls.db.init_fingerprint_db()

    def compare_fingerprints(self, stored, threshold=92.0):
        """Compare two profiles for progression compatibility, not identity."""
        if not 0 <= threshold <= 100:
            raise ValueError('threshold must be between 0 and 100')
        old = stored.proficiency if isinstance(stored, Fingerprint) else stored
        live_quality = self.quality

        stored_quality = (
            stored.quality if isinstance(stored, Fingerprint)
            else self.get_quality_score(old)
        )

        quality = min(live_quality, stored_quality)
        quality_factor = self.get_quality_factor(quality)
        live = self.proficiency
        def fail(reason):
            return {'match': False, 'score': 0.0, 'reason': reason, 'growth': {}, 'new_heroes': []}
        if not old or not live:
            return fail('Empty proficiency profile')
        weighted = total = 0.0
        growth = {}
        cumulative_delta = 0

        for hero, data in old.items():
            if hero not in live:
                return fail(f'Missing hero {hero}')

            delta = live[hero]['level'] - data['level']

            if delta < 0:
                return fail(f'Level decreased for hero {hero}')

            growth[hero] = delta
            weight = 1 + math.log2(1 + data['level'])

            cumulative_delta += delta

            growth_pressure = cumulative_delta / 15
            penalty = math.exp(
                -delta * 0.002 * growth_pressure ** 3.0
            )

            similarity = math.exp(-delta / 50) * penalty

            if delta == 0:
                difference = abs(live[hero]['points'] - data['points'])
                similarity *= 0.9 + 0.1 * math.exp(-difference / 5000)

            weighted += weight * similarity
            total += weight

        score = 100 * weighted / total
        return {
            'match': score >= threshold,
            "score": round(score * quality_factor, 2),
            'unadjusted_score': round(score, 2),
            'quality': quality,
            'quality_factor': round(quality_factor, 4),
            'quality_penalty': round((1 - quality_factor) * 100, 2),
            'live_quality': live_quality,
            'stored_quality': stored_quality,
            'cumulative_delta': cumulative_delta,
            'reason': 'Compatible progression' if score >= threshold else 'Below threshold',
            'growth': growth,
            'new_heroes': sorted(set(live) - set(old), key=int)
        }
        return {'match': score >= threshold, 'score': round(score, 2),
                'reason': 'Compatible progression' if score >= threshold else 'Below threshold',
                'growth': growth, 'new_heroes': sorted(set(live) - set(old), key=int)}

    def compare_history(self, threshold=85.0):
        """Compare current proficiency with the history of its known name."""
        history = self.db.load_player_history(self.name)
        return [dict(self.compare_fingerprints(profile, threshold), id=fp_id)
                for fp_id, profile in history.items() if fp_id != self.id]

    def find_matches(self, threshold=85.0):
        """Return all compatible database profiles, highest score first."""
        return self.db.find_matches(self, threshold)

    def find_match(self, threshold=85.0):
        """Return the highest-scoring candidate, or None."""
        matches = self.find_matches(threshold)
        return matches[0] if matches else None
