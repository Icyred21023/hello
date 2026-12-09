"""Shared SQLite storage for player proficiency fingerprints."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import config


class Fingerprint_DB:
    def __init__(self, path=None):
        self.db_path = Path(path if path is not None else config.FINGERPRINT_PATH).expanduser().resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_fingerprint_db()

    @contextmanager
    def connect(self):
        # Short-lived connections allow use from different GUI worker threads.
        conn = sqlite3.connect(str(self.db_path), timeout=10)
        try:
            conn.execute('PRAGMA foreign_keys = ON')
            with conn:
                yield conn
        finally:
            conn.close()

    def init_fingerprint_db(self):
        with self.connect() as conn:
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('''CREATE TABLE IF NOT EXISTS fingerprints (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS proficiency (
                fingerprint_id INTEGER NOT NULL REFERENCES fingerprints(id) ON DELETE CASCADE,
                hero_id INTEGER NOT NULL, level INTEGER NOT NULL CHECK(level >= 0),
                points INTEGER NOT NULL CHECK(points >= 0),
                PRIMARY KEY(fingerprint_id, hero_id))''')
            # Migrate legacy duplicates, keeping the latest row for each name.
            conn.execute('''DELETE FROM fingerprints WHERE id NOT IN
                (SELECT MAX(id) FROM fingerprints GROUP BY name)''')
            conn.execute('CREATE UNIQUE INDEX IF NOT EXISTS uq_fingerprint_name ON fingerprints(name)')

    def save_fingerprint(self, fingerprint):
        name = fingerprint.name

        if not isinstance(name, str) or not name.strip() or '*' in name:
            raise ValueError('A known, unmasked name is required')

        if not fingerprint.proficiency:
            raise ValueError('Cannot store an empty fingerprint')

        name = name.strip()
        new_quality = fingerprint.get_quality_score(fingerprint.proficiency)

        with self.connect() as conn:
            conn.execute('BEGIN IMMEDIATE')

            existing = conn.execute(
                'SELECT id FROM fingerprints WHERE name = ?',
                (name,)
            ).fetchone()

            if existing:
                fp_id = existing[0]

                rows = conn.execute(
                    '''SELECT hero_id, level, points
                    FROM proficiency WHERE fingerprint_id = ?''',
                    (fp_id,)
                ).fetchall()

                stored_proficiency = {
                    str(h): {'level': level, 'points': points}
                    for h, level, points in rows
                }

                stored_quality = fingerprint.get_quality_score(stored_proficiency)

                # Reject older or identical quality fingerprints.
                if new_quality <= stored_quality:
                    # print(
                    #     f" ~ Skipped fingerprint for {name}: "
                    #     f"New quality {new_quality:.2f} <= "
                    #     f"Stored quality {stored_quality:.2f}"
                    # )
                    return fp_id

                print(
                    f"Updating fingerprint for {name}: "
                    f"Quality {stored_quality:.2f} -> {new_quality:.2f}"
                )

            else:
                cursor = conn.execute(
                    'INSERT INTO fingerprints(name) VALUES (?)',
                    (name,)
                )
                fp_id = cursor.lastrowid
                print(f"Saved fingerprint for {name}")

            conn.execute(
                'DELETE FROM proficiency WHERE fingerprint_id = ?',
                (fp_id,)
            )

            conn.executemany(
                '''INSERT INTO proficiency
                (fingerprint_id, hero_id, level, points)
                VALUES (?, ?, ?, ?)''',
                [
                    (fp_id, int(h), d['level'], d['points'])
                    for h, d in fingerprint.proficiency.items()
                ]
            )
            

        return fp_id

    def load_fingerprint(self, fingerprint_id):
        with self.connect() as conn:
            rows = conn.execute('''SELECT f.id, f.name, p.hero_id, p.level, p.points
                FROM fingerprints f LEFT JOIN proficiency p ON p.fingerprint_id = f.id
                WHERE f.id = ?''', (fingerprint_id,)).fetchall()
        return next(iter(self._group(rows).values()), None)

    @staticmethod
    def _group(rows):
        profiles = {}
        for fp_id, name, hero, level, points in rows:
            profile = profiles.setdefault(fp_id, {'id': fp_id, 'name': name, 'proficiency': {}})
            if hero is not None:
                profile['proficiency'][str(hero)] = {'level': level, 'points': points}
        return profiles

    def load_all_fingerprints(self):
        with self.connect() as conn:
            rows = conn.execute('''SELECT f.id, f.name, p.hero_id, p.level, p.points
                FROM fingerprints f JOIN proficiency p ON p.fingerprint_id = f.id
                ORDER BY f.id''').fetchall()
        return self._group(rows)

    def find_matches(self, fingerprint, threshold=85.0):
        if not 0 <= threshold <= 100:
            raise ValueError('threshold must be between 0 and 100')
        matches = []
        for profile in self.load_all_fingerprints().values():
            result = fingerprint.compare_fingerprints(profile['proficiency'], threshold)
            
            if result['match']:
                matches.append(dict(result, id=profile['id'], name=profile['name']))
        return sorted(matches, key=lambda m: (-m['score'], m['id']))

    def load_player_history(self, name):
        # Compatibility with the old API; now at most one profile per name.
        if not isinstance(name, str) or not name.strip() or '*' in name:
            raise ValueError('A known player name is required')
        with self.connect() as conn:
            rows = conn.execute('''SELECT f.id, f.name, p.hero_id, p.level, p.points
                FROM fingerprints f JOIN proficiency p ON p.fingerprint_id = f.id
                WHERE f.name = ?''', (name.strip(),)).fetchall()
        return {i: p['proficiency'] for i, p in self._group(rows).items()}


# Imported once per Python process and shared by all Fingerprint instances.
fingerprint_db = Fingerprint_DB()
