from __future__ import annotations
import json
import os
import threading
from time import time
import config
from typing import List
import time
import re
from collections import Counter, defaultdict
from statistics import mean

SEASON = 9
UID = config.USER_UID if not config.mobile_mode else "1324925930"

RANK_DATA = {
    23: ("One Above All", "OAA", "S", "#FF4F4D"),
    22: ("Eternity", "E", "S", "#EB46FF"),

    21: ("Celestial", "C1", "S", "#FE5A1D"),
    20: ("Celestial", "C2", "S", "#FE5A1D"),
    19: ("Celestial", "C3", "S", "#FE5A1D"),

    18: ("Grandmaster", "GM1", "S", "#9E4BFF"),
    17: ("Grandmaster", "GM2", "S", "#9E4BFF"),
    16: ("Grandmaster", "GM3", "S", "#9E4BFF"),

    15: ("Diamond", "D1", "S", "#1680FF"),
    14: ("Diamond", "D2", "S", "#1680FF"),
    13: ("Diamond", "D3", "S", "#1680FF"),

    12: ("Platinum", "P1", "S", "#58E1E8"),
    11: ("Platinum", "P2", "S", "#58E1E8"),
    10: ("Platinum", "P3", "S", "#58E1E8"),

    9: ("Gold", "G1", "S", "#FFDA57"),
    8: ("Gold", "G2", "S", "#FFDA57"),
    7: ("Gold", "G3", "S", "#FFDA57"),

    6: ("Silver", "S1", "S", "#7B9196"),
    5: ("Silver", "S2", "S", "#7B9196"),
    4: ("Silver", "S3", "S", "#7B9196"),

    3: ("Bronze", "B1", "S", "#A7693F"),
    2: ("Bronze", "B2", "S", "#A7693F"),
    1: ("Bronze", "B3", "S", "#A7693F"),
}
import math
def round_to_2_5_special(value):
    if value == 0:
        return 0
    if value == 100:
        return 100

    if 0 < value < 2.5:
        return 2.5
    if 97.5 < value < 100:
        return 97.5

    return math.floor((value + 1.25) / 2.5) * 2.5

def round_to_5_special(value):
    if value == 0:
        return 0
    if value == 100:
        return 100

    if 0 < value < 5:
        return 5
    if 95 < value < 100:
        return 95

    return int(math.floor((value + 2.5) / 5) * 5)

def fetch_teammates(uid, season=-1):
    result = 7
    return result

def strip_rank_tier2(rank_str):
    m = re.match(r'^(.*?)(?:\s+(I{1,3}|IV|V))?$', rank_str.strip())
    if not m:
        return rank_str, None
    


    base_rank = m.group(1)
    roman_tier = m.group(2)
    return base_rank, roman_tier

def strip_rank_tier(rank_str):
    # Match everything except the trailing Roman numeral (if present)
    if not rank_str:
        return rank_str
    return re.sub(r'\s+(I{1,3}|IV|V)$', '', rank_str)
        
def getSegmentFromType(data, seg_type):
        segments = data["data"]
        hero_segment = next((segment for segment in segments if segment.get("type") == seg_type),
                                None
                            )
        return hero_segment

def hero_id_to_info(hero_id):
    hero_data = config.HERO_KEYS.get(str(hero_id), {})

    name = hero_data.get("name", "Unknown")
    role = (hero_data.get("roles") or ["Unknown"])[0]

    return name, role
    
class Stats:
    __slots__ = (
        # Context
        "role",

        # Raw totals
        "time_played",
        "matches_played",
        "matches_won",
        "kills",
        "assists",
        "deaths",
        "total_damage",
        "total_healing",
        "total_damage_taken",
        "last_kills",
        "head_kills",
        "solo_kills",
        "main_attacks",
        "main_attack_hits",
        "shield_hits",
        "critical_hits",
        "critical_hits2",
        "summoner_hits",
        "chaos_hits",
        "total_mvp",
        "total_svp",
        "time_played_won",

        # Derived
        "accuracy",
        "headshot_accuracy",
        "mvp_pct_raw",
        "mvp_pct",
        "svp_pct_raw",
        "svp_pct",
        "win_pct_raw",
        "win_pct",

        "damage_per_minute",
        "healing_per_minute",
        "total_damage_taken_per_minute",

        "kd_ratio",
        "kda_ratio",

        "avg_kills_per_match",
        "avg_assists_per_match",
        "avg_deaths_per_match",
        "avg_damage_per_match",
        "avg_healing_per_match",
        "avg_damage_taken_per_match",

        "kills_per_10",
        "assists_per_10",
        "last_kills_per_10",
        "head_kills_per_10",

        "average_lifespan",
        "avg_match_duration_minutes",

        "kills_per_game_10",
        "kills_per_game_10_raw",
        "assists_per_game_10",
        "assists_per_game_10_raw",
        "deaths_per_game_10",
        "deaths_per_game_10_raw",
        "damage_per_game_10",
        "damage_per_game_10_raw",
        "healing_per_game_10",
        "healing_per_game_10_raw",
        "damage_taken_per_game_10",
        "damage_taken_per_game_10_raw",
        "last_kills_per_game_10",
        "last_kills_per_game_10_raw",
        "head_kills_per_game_10",
        "head_kills_per_game_10_raw",

        "string",
        "dpm",
    )

    def __init__(self, stats=None, role=None):
        self.role = role

        # =====================================================
        # RAW TOTALS
        # =====================================================

        self.time_played = 0
        self.matches_played = 0
        self.matches_won = 0

        self.kills = 0
        self.assists = 0
        self.deaths = 0

        self.total_damage = 0
        self.total_healing = 0
        self.total_damage_taken = 0

        self.last_kills = 0
        self.head_kills = 0
        self.solo_kills = 0

        self.main_attacks = 0
        self.main_attack_hits = 0
        self.shield_hits = 0

        self.critical_hits = 0
        self.critical_hits2 = 0

        self.summoner_hits = 0
        self.chaos_hits = 0

        self.total_mvp = 0
        self.total_svp = 0

        self.time_played_won = 0

        # =====================================================
        # DERIVED DEFAULTS
        # =====================================================

        self.accuracy = "0%"
        self.headshot_accuracy = "0%"

        self.mvp_pct_raw = 0
        self.mvp_pct = "0%"

        self.svp_pct_raw = 0
        self.svp_pct = "0%"

        self.win_pct_raw = 0
        self.win_pct = "0%"

        self.damage_per_minute = 0
        self.healing_per_minute = 0
        self.total_damage_taken_per_minute = 0

        self.kd_ratio = 0
        self.kda_ratio = 0

        self.avg_kills_per_match = 0
        self.avg_assists_per_match = 0
        self.avg_deaths_per_match = 0
        self.avg_damage_per_match = 0
        self.avg_healing_per_match = 0
        self.avg_damage_taken_per_match = 0

        self.kills_per_10 = 0
        self.assists_per_10 = 0
        self.last_kills_per_10 = 0
        self.head_kills_per_10 = 0

        self.average_lifespan = 0
        self.avg_match_duration_minutes = 0

        self.kills_per_game_10 = 0
        self.kills_per_game_10_raw = 0

        self.assists_per_game_10 = 0
        self.assists_per_game_10_raw = 0

        self.deaths_per_game_10 = 0
        self.deaths_per_game_10_raw = 0

        self.damage_per_game_10 = 0
        self.damage_per_game_10_raw = 0

        self.healing_per_game_10 = 0
        self.healing_per_game_10_raw = 0

        self.damage_taken_per_game_10 = 0
        self.damage_taken_per_game_10_raw = 0

        self.last_kills_per_game_10 = 0
        self.last_kills_per_game_10_raw = 0

        self.head_kills_per_game_10 = 0
        self.head_kills_per_game_10_raw = 0

        self.string = "Damage"
        self.dpm = 0

        # Optional immediate parsing
        if stats:
            self.add(stats)

    # =========================================================
    # JSON HELPERS
    # =========================================================

    @staticmethod
    def _value(stats, key):
        """
        Safely extracts:
            stats[key]["value"]

        Returns 0 for None, missing keys, or invalid values.
        """
        value = stats.get(key, {}).get("value", 0)

        if isinstance(value, (int, float)):
            return value

        return 0

    # =========================================================
    # ADD / ACCUMULATE STATS
    # =========================================================

    def add(self, stats):

        value = self._value

        self.time_played += value(stats, "timePlayed")
        #self.matches_played += value(stats, "matchesPlayed")
        #self.matches_won += value(stats, "matchesWon")
        season_matches = value(stats, "matchesPlayed")
        season_win_pct = value(stats, "matchesWinPct")

        self.matches_played += season_matches
        self.matches_won += season_matches * (season_win_pct / 100)
        self.kills += value(stats, "kills")
        self.assists += value(stats, "assists")
        self.deaths += value(stats, "deaths")

        self.total_damage += value(stats, "totalHeroDamage")
        self.total_healing += value(stats, "totalHeroHeal")
        self.total_damage_taken += value(stats, "totalDamageTaken")

        self.last_kills += value(stats, "lastKills")
        self.head_kills += value(stats, "headKills")
        self.solo_kills += value(stats, "soloKills")

        self.main_attacks += value(stats, "mainAttacks")
        self.main_attack_hits += value(stats, "mainAttackHits")
        self.shield_hits += value(stats, "shieldHits")

        self.critical_hits += value(
            stats,
            "featureCriticalRate1CritHits"
        )

        self.critical_hits2 += value(
            stats,
            "featureCriticalRate1Hits"
        )

        self.summoner_hits += value(stats, "summonerHits")
        self.chaos_hits += value(stats, "chaosHits")

        self.total_mvp += value(stats, "totalMvp")
        self.total_svp += value(stats, "totalSvp")

        self.time_played_won += value(stats, "timePlayedWon")

        self._calculate()

        return self

    # =========================================================
    # DERIVED STATS
    # =========================================================

    def _calculate(self):
        # -----------------------------------------------------
        # Percentages
        # -----------------------------------------------------
        if self.matches_played > 0:
            self.win_pct_raw = (
                self.matches_won / self.matches_played * 100
            )
            self.win_pct = f"{self.win_pct_raw:.1f}%"
        else:
            self.win_pct_raw = 0
            self.win_pct = "0%"
        if self.matches_played > 0:

            matches_lost = max(0.0, self.matches_played - self.matches_won)

            self.mvp_pct_raw = min(
                100.0,
                (
                    self.total_mvp / self.matches_won * 100
                    if self.matches_won > 0
                    else 0
                )
            )

            self.svp_pct_raw = min(
                100.0,
                (
                    self.total_svp / matches_lost * 100
                    if matches_lost > 0
                    else 0
                )
            )

            self.mvp_pct = f"{int(self.mvp_pct_raw)}%"
            self.svp_pct = f"{int(self.svp_pct_raw)}%"
        else:
            self.mvp_pct_raw = 0
            self.svp_pct_raw = 0
            self.mvp_pct = "0%"
            self.svp_pct = "0%"

        # -----------------------------------------------------
        # Per minute
        # -----------------------------------------------------

        if self.time_played > 0:
            minutes = self.time_played / 60

            self.damage_per_minute = (
                self.total_damage / minutes
            )

            self.healing_per_minute = (
                self.total_healing / minutes
            )

            self.total_damage_taken_per_minute = (
                self.total_damage_taken / minutes
            )

            

        else:
            self.damage_per_minute = 0
            self.healing_per_minute = 0
            self.total_damage_taken_per_minute = 0

            

        # -----------------------------------------------------
        # KD / KDA
        # -----------------------------------------------------

        if self.deaths > 0:
            self.kd_ratio = self.kills / self.deaths

            self.kda_ratio = (
                self.kills + self.assists
            ) / self.deaths

        else:
            self.kd_ratio = self.kills
            self.kda_ratio = self.kills + self.assists

        # -----------------------------------------------------
        # Match averages
        # -----------------------------------------------------

        if self.matches_played > 0:
            matches = self.matches_played

            self.avg_kills_per_match = (
                self.kills / matches
            )

            self.avg_assists_per_match = (
                self.assists / matches
            )

            self.avg_deaths_per_match = (
                self.deaths / matches
            )

            self.avg_damage_per_match = (
                self.total_damage / matches
            )

            self.avg_healing_per_match = (
                self.total_healing / matches
            )

            self.avg_damage_taken_per_match = (
                self.total_damage_taken / matches
            )

            self.avg_match_duration_minutes = (
                self.time_played / 60 / matches
            )

        else:
            self.avg_kills_per_match = 0
            self.avg_assists_per_match = 0
            self.avg_deaths_per_match = 0
            self.avg_damage_per_match = 0
            self.avg_healing_per_match = 0
            self.avg_damage_taken_per_match = 0
            self.avg_match_duration_minutes = 0

        # -----------------------------------------------------
        # Lifespan
        # -----------------------------------------------------

        if self.deaths > 0:
            self.average_lifespan = (
                self.time_played / self.deaths
            )
        else:
            self.average_lifespan = self.time_played

        # -----------------------------------------------------
        # Accuracy
        # -----------------------------------------------------

        self.accuracy = self.get_accuracy()
        self.headshot_accuracy = self.get_headshot_accuracy()

        # -----------------------------------------------------
        # Per 10 minutes
        # -----------------------------------------------------

        self.kills_per_10 = self.get_rate(
            self.kills,
            10
        )

        self.assists_per_10 = self.get_rate(
            self.assists,
            10
        )

        self.last_kills_per_10 = self.get_rate(
            self.last_kills,
            10
        )

        self.head_kills_per_10 = self.get_rate(
            self.head_kills,
            10
        )

        # -----------------------------------------------------
        # Match normalized to 10 minutes
        # -----------------------------------------------------

        (
            self.kills_per_game_10,
            self.kills_per_game_10_raw
        ) = self.get_match_avg(self.kills)

        (
            self.assists_per_game_10,
            self.assists_per_game_10_raw
        ) = self.get_match_avg(self.assists)

        (
            self.deaths_per_game_10,
            self.deaths_per_game_10_raw
        ) = self.get_match_avg(self.deaths)

        (
            self.damage_per_game_10,
            self.damage_per_game_10_raw
        ) = self.get_match_avg(self.total_damage)

        (
            self.healing_per_game_10,
            self.healing_per_game_10_raw
        ) = self.get_match_avg(self.total_healing)

        (
            self.damage_taken_per_game_10,
            self.damage_taken_per_game_10_raw
        ) = self.get_match_avg(
            self.total_damage_taken
        )

        (
            self.last_kills_per_game_10,
            self.last_kills_per_game_10_raw
        ) = self.get_match_avg(self.last_kills)

        (
            self.head_kills_per_game_10,
            self.head_kills_per_game_10_raw
        ) = self.get_match_avg(self.head_kills)

        # -----------------------------------------------------
        # Role-specific display value
        # -----------------------------------------------------

        if self.role == "Strategist":
            self.string = "Healing"
            self.dpm = self.healing_per_minute
        else:
            self.string = "Damage"
            self.dpm = self.damage_per_minute

    # =========================================================
    # UTILITY METHODS
    # =========================================================

    def get_rate(
        self,
        stat_value: int | float = 0,
        minutes: int = 10
    ):
        if not isinstance(stat_value, (int, float)):
            return 0

        if self.time_played <= 0:
            return 0

        played_minutes = self.time_played / 60

        segments = played_minutes / minutes

        if segments <= 0:
            return 0

        return round(stat_value / segments, 1)

    def get_match_avg(
        self,
        stat_value: int | float = 0
    ):
        if not isinstance(stat_value, (int, float)):
            return 0, 0

        if (
            self.matches_played <= 0
            or self.avg_match_duration_minutes <= 0
        ):
            return 0, 0

        stat_per_match = (
            stat_value / self.matches_played
        )

        normalized = (
            stat_per_match *
            10 /
            self.avg_match_duration_minutes
        )

        return round(normalized, 1), normalized

    def get_accuracy(self):
        if self.main_attacks <= 0:
            return "0%"

        hits = (
            self.main_attack_hits
            + self.summoner_hits
            + self.chaos_hits
            + self.critical_hits
        )

        return f"{round(hits / self.main_attacks * 100)}%"

    def get_headshot_accuracy(self):
        if self.critical_hits2 <= 0:
            return "0%"

        return (
            f"{round(self.critical_hits / self.critical_hits2 * 100)}%"
        )

    def get_time_hours(self):
        if self.time_played <= 0:
            return "N/A"

        return round(
            self.time_played / 3600,
            1
        )

    def get_match_duration(self):
        if self.avg_match_duration_minutes <= 0:
            return "N/A"

        return self.avg_match_duration_minutes
        
class RivalsData_Stats:
    def __init__(self):
        self.matches_played = 0
        self.matches_won = 0
        self.matches_lost = 0
        self.matches_win_pct = "0%"
        self.kills = 0
        self.kills_per_10 = 0
        self.assists = 0
        self.assists_per_10 = 0
        self.deaths = 0
        self.deaths_per_10 = 0

        self.total_damage = 0
        self.total_damage_per_10 = 0
        self.total_healing = 0
        self.total_healing_per_10 = 0
        self.total_damage_taken = 0
        self.total_damage_taken_per_10 = 0
        self.last_kills_per_10 = 0
        self.solo_kills_per_10 = 0

        self.last_kills = 0
        self.head_kills = 0
        self.head_kills_per_10 = 0
        self.solo_kills = 0
        self.total_mvp = 0
        self.total_svp = 0
        self.total_svp_pct = "0%"
        self.total_mvp_pct = "0%"
        self.time_played = 0
        self.time_played_won = 0

        self.kd_ratio = 0
        self.kda_ratio = 0
        self.accuracy = "0%"
        self.headshot_accuracy = "0%"
        self.rank = None

    def calc_stat_total(self, stat):

        return int(round(self.per_game.get(stat, 0) * self.matches_played))
    
    def getStatPer10(self, stat):
        return self.per_10.get(stat, 0)
        
    def add(self, stats, rank):
        self.per_game = stats.get("per_game", {})
        self.per_10 = stats.get("per_10", {})
        self.matches_played = stats.get("games", 0)
        self.matches_won = stats.get("wins", 0)
        self.matches_lost = stats.get("losses", 0)
        self.matches_win_pct = str(int(round(stats.get("winrate", 0))))+"%"
        self.total_svp = stats.get("svps", 0)
        self.total_mvp = stats.get("mvps", 0)
        self.rank = rank
        self.total_svp_pct = str(int(round(self.total_svp / self.matches_lost * 100 if self.matches_lost > 0 else 0 )))+"%"
        self.total_mvp_pct = str(int(round(self.total_mvp / self.matches_won * 100 if self.matches_won > 0 else 0)))+"%"

        self.kills = self.calc_stat_total("kills")
        self.deaths = self.calc_stat_total("deaths")
        self.assists = self.calc_stat_total("assists")
        self.last_kills = self.calc_stat_total("finals")
        self.solo_kills = self.calc_stat_total("solo_kills")
        self.total_damage = self.calc_stat_total("damage")
        self.total_healing = self.calc_stat_total("healing")
        self.total_damage_taken = self.calc_stat_total("damage_blocked")

        self.kills_per_10 = self.getStatPer10("kills")
        self.deaths_per_10 = self.getStatPer10("deaths")
        self.assists_per_10 = self.getStatPer10("assists")
        self.total_damage_per_10 = self.getStatPer10("damage")
        self.total_healing_per_10 = self.getStatPer10("healing")
        self.total_damage_taken_per_10 = self.getStatPer10("damage_blocked")
        self.last_kills_per_10 = self.getStatPer10("finals")
        self.solo_kills_per_10 = self.getStatPer10("solo_kills")

        self.kd_ratio = round(self.kills / self.deaths, 1) if self.deaths > 0 else round(self.kills, 1)
        self.kda_ratio = round(stats.get("kda", 0), 1)

        self.accuracy  = str(int(round(stats.get("accuracy", 0))))+"%"

        self.time_played  = round(self.kills * 10 / self.kills_per_10) if self.kills_per_10 > 0 else 0
        self.time_played_won  = round(self.matches_won / self. matches_played * self.time_played) if self.matches_played > 0 else 0
        
        return self.time_played

class RivalsData_Overview:
    

    def __init__(self):
        self.matches_played = 0
        self.matches_won = 0
        self.matches_lost = 0
        self.matches_win_pct = "0%"
        self.kills = 0
        self.kills_per_10 = 0
        self.assists = 0
        self.assists_per_10 = 0
        self.deaths = 0
        self.deaths_per_10 = 0

        self.total_damage = 0
        self.total_damage_per_10 = 0
        self.total_healing = 0
        self.total_healing_per_10 = 0
        self.total_damage_taken = 0
        self.total_damage_taken_per_10 = 0
        self.last_kills_per_10 = 0
        self.solo_kills_per_10 = 0

        self.last_kills = 0
        self.head_kills = 0
        self.head_kills_per_10 = 0
        self.solo_kills = 0
        self.total_mvp = 0
        self.total_svp = 0
        self.total_svp_pct = "0%"
        self.total_mvp_pct = "0%"
        self.time_played = 0
        self.time_played_won = 0

        self.kd_ratio = 0
        self.kda_ratio = 0
        self.accuracy = "0%"
        self.headshot_accuracy = "0%"
        self.bInitialized = False
    
    def add_Heroes(self, Heroes: dict[str, Hero] | None = None):
        if Heroes is None:
            return
        for Hero in Heroes.values():
            stats = Hero.RivalsDataStats
            self.time_played += stats.time_played
            self.time_played_won += stats.time_played_won
            self.matches_played += stats.matches_played
            self.matches_won += stats.matches_won
            self.matches_lost += stats.matches_lost
            self.kills += stats.kills
            self.assists += stats.assists
            self.deaths += stats.deaths
            self.total_damage += stats.total_damage
            self.total_healing += stats.total_healing
            self.total_damage_taken += stats.total_damage_taken
            self.last_kills += stats.last_kills
            self.head_kills += stats.head_kills
            self.solo_kills += stats.solo_kills
            self.total_mvp += stats.total_mvp
            self.total_svp += stats.total_svp
        self.calculate_dynamic_stats()
        self.bInitialized = True



    def calculate_dynamic_stats(self):
        
        self.kills_per_10 = self.calc_stat_per_10(self.kills)
        self.assists_per_10 = self.calc_stat_per_10(self.assists)
        self.deaths_per_10 = self.calc_stat_per_10(self.deaths)
        self.total_damage_per_10 = self.calc_stat_per_10(self.total_damage)
        self.total_healing_per_10 = self.calc_stat_per_10(self.total_healing)
        self.total_damage_taken_per_10 = self.calc_stat_per_10(self.total_damage_taken)
        self.last_kills_per_10 = self.calc_stat_per_10(self.last_kills)
        self.solo_kills_per_10 = self.calc_stat_per_10(self.solo_kills)
        self.head_kills_per_10 = self.calc_stat_per_10(self.head_kills)
        self.total_svp_pct = str(int(round(self.total_svp / self.matches_lost * 100 if self.matches_lost > 0 else 0 )))+"%"
        self.total_mvp_pct = str(int(round(self.total_mvp / self.matches_won * 100 if self.matches_won > 0 else 0)))+"%"
        self.matches_win_pct = str(int(round(self.matches_won / self.matches_played * 100 if self.matches_played > 0 else 0)))+"%"
        self.kd_ratio = round(self.kills / self.deaths, 1) if self.deaths > 0 else round(self.kills, 1)
        self.kda_ratio = round((self.kills + self.assists) / self.deaths, 1) if self.deaths > 0 else round(self.kills + self.assists, 1)
    def calc_stat_per_10(self, stat):
        return int(round(stat * 10 / self.time_played, 0)) if self.time_played > 0 else 0
        
class Role:
    def __init__(self):
        self.roles = None
        self.Stats = Stats()
        self.Season = ""
        self.Name = None
        self.Usage = None
        self.Usage_raw = None
        self.Usage_pie = None
        

    def add_role(self, data):
        self.Name = data.get("metadata", {}).get("name", "Unknown") if self.Name is None else self.Name
        self.Season += str(data.get("attributes", {}).get("season", 0))
        self.Stats.add(data.get("stats", {}))

    def calculate_usage(self, total_matches):
        self.Usage_raw = self.Stats.matches_played / total_matches * 100 if total_matches > 0 else 0
        self.Usage = str(int(round(self.Usage_raw))) + '%'
        self.Usage_pie = round_to_2_5_special(self.Usage_raw)
        




    def add_stats(self, stats):

        self.Stats.add(stats)

class Overview:
    def __init__(self):
        
        
        self.kills = 0
        self.assists = 0
        self.deaths = 0
        self.kd_ratio = 0
        self.kda_ratio = 0
        self.total_damage = 0
        self.total_healing = 0
        self.mvps = 0
        self.mvp_pct = '0%'
        self.damage_per_minute = 0
        self.svps = 0
        self.svp_pct = '0%'
        self.healing_per_minute = 0
        self.total_damage_taken = 0
        self.total_damage_taken_per_minute = 0
        self.last_kills = 0
        self.head_kills = 0
        self.solo_kills = 0
        self.matches_played = 0
        self.matches_won = 0
        self.win_pct = '0%'
        self.time_played = 0
        self.bPrivate = False

    def addOverviewData(self, overview_data):
        overview_stats = overview_data['stats']
        self.kills += overview_stats['kills']['value']
        self.assists += overview_stats['assists']['value']
        self.deaths += overview_stats['deaths']['value']
        #self.kd_ratio = overview_stats['kdRatio']['value']
        #self.kda_ratio = overview_stats['kdaRatio']['value']
        self.total_damage += overview_stats['totalHeroDamage']['value']
        self.total_healing += overview_stats['totalHeroHeal']['value']
        self.mvps += overview_stats['totalMvp']['value']
        #self.mvp_pct = str(int(round(overview_stats['totalMvpPct']['value']))) + '%'
        #self.damage_per_minute = int(round(overview_stats['totalHeroDamagePerMinute']['value']))
        self.svps += overview_stats['totalSvp']['value']
        #self.svp_pct = str(int(round(overview_stats['totalSvpPct']['value']))) + '%'
        #self.healing_per_minute = int(round(overview_stats['totalHeroHealPerMinute']['value']))
        self.total_damage_taken += overview_stats['totalDamageTaken']['value']
        #self.total_damage_taken_per_minute = int(round(overview_stats['totalDamageTakenPerMinute']['value']))
        self.last_kills += overview_stats['lastKills']['value']
        self.head_kills += overview_stats['headKills']['value']
        self.solo_kills += overview_stats['soloKills']['value']
        self.matches_played += overview_stats['matchesPlayed']['value']
        self.matches_won += overview_stats['matchesWon']['value']
        #self.win_pct = str(int(round(overview_stats['matchesWinPct']['value']))) + '%'
        self.time_played += overview_stats['timePlayed']['value']
        self.calculateValues()

    def calculateValues(self):
        matches = max(self.matches_played, 1)
        
        matches_won = max(self.matches_won, 1) if self.matches_won > 0 else 0
        # KD
        self.kd_ratio = (
            round(self.kills / self.deaths, 2)
            if self.deaths > 0
            else float(self.kills)
        )

        # KDA
        self.kda_ratio = (
            round((self.kills + self.assists) / self.deaths, 2)
            if self.deaths > 0
            else float(self.kills + self.assists)
        )

        # MVP %
        self.mvp_pct = (
            str(int(round((self.mvps / matches_won) * 100))) + '%'
            if matches_won > 0
            else '0%'
        )

        # SVP %

        self.svp_pct = (
            str(int(round((self.svps / (matches - matches_won)) * 100))) + '%'
            if matches - matches_won > 0
            else '0%'
        )

        # Win %
        self.win_pct = (
            str(int(round((self.matches_won / self.matches_played) * 100))) + '%'
            if self.matches_played > 0
            else '0%'
        )

        # Convert time played from seconds -> minutes
        minutes_played = self.time_played / 60

        # Damage per minute
        self.damage_per_minute = (
            int(round(self.total_damage / minutes_played))
            if minutes_played > 0
            else 0
        )

        # Healing per minute
        self.healing_per_minute = (
            int(round(self.total_healing / minutes_played))
            if minutes_played > 0
            else 0
        )

        # Damage taken per minute
        self.total_damage_taken_per_minute = (
            int(round(self.total_damage_taken / minutes_played))
            if minutes_played > 0
            else 0
        )
    def getOverviewMatchesPlayed(self):
        return self.matches_played
    def getOverviewMatchesWon(self):
        return self.matches_won
    def getOverviewKills(self):
        return self.kills
    def getOverviewAssists(self):
        return self.assists
    def getOverviewDeaths(self):
        return self.deaths
    def getOverviewKDRatio(self):
        return self.kd_ratio
    def getOverviewKDARatio(self):
        return self.kda_ratio
    def getOverviewTotalDamage(self):
        return self.total_damage
    def getOverviewTotalHealing(self):
        return self.total_healing
    def getOverviewDamagePerMinute(self):
        return self.damage_per_minute
    def getOverviewHealingPerMinute(self):
        return self.healing_per_minute
    def getOverviewTotalDamageTaken(self):
        return self.total_damage_taken
    def getOverviewTotalDamageTakenPerMinute(self):
        return self.total_damage_taken_per_minute
    def getOverviewLastKills(self):
        return self.last_kills
    def getOverviewHeadKills(self):
        return self.head_kills
    def getOverviewSoloKills(self):
        return self.solo_kills
    def getOverviewTotalMVP(self):
        return self.mvps
    def getOverviewMvpPct(self):
        return self.mvp_pct
    def getOverviewTotalSVP(self):
        return self.svps
    def getOverviewSvpPct(self):
        return self.svp_pct
    def getOverviewTimePlayed(self):
        return self.time_played
    def getOverviewWinPct(self):
        return self.win_pct
    def getOverviewStatRate(self, stat_value: int | float = 0, minutes: int = 10):
        if isinstance(stat_value, (int, float)):
            time = self.getOverviewTimePlayed()
            minutes = time / 60
            ten_minute_segments = minutes / minutes
            return round(stat_value / ten_minute_segments,1) if ten_minute_segments > 0 else 0
        return 0
    
    def getOverviewAvgLifespan(self, stat_value: int | float = None):
        if stat_value is None:
            stat_value = self.deaths
        if isinstance(stat_value, (int, float)) and stat_value > 0:
            seconds = self.getOverviewTimePlayed()
            minutes = seconds / 60
            lifespan = minutes / stat_value
            if lifespan < 1:
                return round(lifespan,2)
            return round(lifespan,1)

        return 0


class RoleOld:
    def __init__(self, role_data=None, full_ov: Overview = None):
        try:

            stats = role_data.get('stats', {})
            meta = role_data.get('metadata', {})
            self.usage = None
            self.parent_full_ov = None
            self.role_name = meta.get("name", "Unknown")

            self.kills = stats.get('kills', {}).get('value', 0)
            self.assists = stats.get('assists', {}).get('value', 0)
            self.deaths = stats.get('deaths', {}).get('value', 0)
            self.kd_ratio = stats.get('kdRatio', {}).get('value', 0)
            self.kda_ratio = stats.get('kdaRatio', {}).get('value', 0)
            self.total_damage = stats.get('totalHeroDamage', {}).get('value', 0)
            self.total_healing = stats.get('totalHeroHeal', {}).get('value', 0)

            self.damage_per_minute = int(round(stats.get('totalHeroDamagePerMinute', {}).get('value', 0)))
            self.healing_per_minute = int(round(stats.get('totalHeroHealPerMinute', {}).get('value', 0)))

            self.total_damage_taken = stats.get('totalDamageTaken', {}).get('value', 0)
            self.total_damage_taken_per_minute = int(round(stats.get('totalDamageTakenPerMinute', {}).get('value', 0)))

            self.last_kills = stats.get('lastKills', {}).get('value', 0)
            self.head_kills = stats.get('headKills', {}).get('value', 0)

            self.total_mvp = stats.get('totalMvp', {}).get('value', 0)
            self.total_svp = stats.get('totalSvp', {}).get('value', 0)

            self.matches_played = stats.get('matchesPlayed', {}).get('value', 0)
            self.matches_won = stats.get('matchesWon', {}).get('value', 0)

            self.time_played = stats.get('timePlayed', {}).get('value', 0)
            self.time_played_won = stats.get('timePlayedWon', {}).get('value', 0)

            self.time_played_hours = self.convertSecondstoHours(self.time_played)
            self.time_played_won_hours = self.convertSecondstoHours(self.time_played_won)
            if full_ov:
                self.parent_full_ov = full_ov
                self.calculateUsage(role_time=self.time_played, total_time=full_ov.time_played)
                



            self.win_pct = str(int(round(stats.get('matchesWinPct', {}).get('value', 0)))) + '%'
            self.mvp_pct =self.calculatePct(self.total_mvp, self.matches_won)
            self.svp_pct = self.calculatePct(self.total_svp, self.matches_played - self.matches_won)
            self.ace_pct = self.calculatePct(self.total_mvp + self.total_svp, self.matches_played)
            #self.matches_played = stats.get('matchesPlayed', {}).get('value', 0)
        except Exception as e:
            print(f"Error initializing Role: {e}")
    def calculateUsage(self, role_time, total_time):
        if total_time > 0:
            self.usage = str(int(round((role_time / total_time) * 100))) + '%'
        else:
            self.usage = '0%'
        print(f"{self.parent_full_ov.player.name}: {self.role_name} usage: {self.usage}")
    def calculatePct(self, value, total):
        if total > 0:
            return str(int(round((value / total) * 100))) + '%'
        return '0%'

    def convertSecondstoHours(self, seconds):
        if not seconds:
            return 0
        if seconds <= 30:
            return 0
        if isinstance(seconds, (int, float)):
            hours = seconds / 3600
            return round(hours, 1)
from fGui_Ui import SuperFrame

class MatchHero:
    def __init__(self, d):
        self.hero_id = d.get('hero_id', "Unknown")
        self.Name, self.Role = hero_id_to_info(self.hero_id) if self.hero_id != "Unknown" else ("Unknown", None)
        self.time_played = d.get('play_time', 0)
        self.accuracy = str(int(round(100 * d.get('accuracy', 0)))) + '%'
        self.headshot_accuracy = str(d.get('crit_accuracy')) + '%'


class RivalsDataMatchHistory:
    
    def __init__(self, uid, match_data):
        #match_data = match_data.get("data", None)
        self.x = None
        self.y = None
        self.Uid = uid
        self.skipped = False
        self.download_widget = None
        self.superframe_object: SuperFrame = None
        self.imagesRendered = {}
        self.Hero_Icon = None
        self.fullMatchFetched = match_data.get('metadata', {}).get('fullMatchFetched', False)
        self.mid = match_data.get("match_uid", None)
        
        self.duration = 600
        self.bWon = match_data.get('is_win', False)
        self.timestamp = self.convert_timestamp(match_data.get('timestamp', None))
        self.winning_team = match_data.get('winner_camp', None)
        
        self.player_accountId = match_data.get('Doesnt Exist', None)
        
        self.result = "win" if self.bWon else "loss"

        self.isMvp = match_data.get('is_mvp', False)
        self.isSvp = match_data.get('is_svp', False)
        self.scores = [
                match_data.get('team_score',{}).get('player', 0),
                match_data.get('team_score',{}).get('opponent', 0),
        ]
        if self.bWon:
            self.player_team = self.winning_team
        else:
            self.player_team = 0 if self.winning_team == 1 else 1


        self.hero_id = match_data.get('hero_id', "Unknown")
        self.hero_name, _ = hero_id_to_info(self.hero_id) if self.hero_id != "Unknown" else ("Unknown", None)
        self.heroes_used = [
                self.hero_name
            ]
        #self.heroes_used = []
        self.full_heroes: List[MatchHero] = []
        #self.check_if_hero_stats(match_data['segments'])
        self.bIncomplete = True
        self.time_played = 600
        self.kills = match_data.get('kills', 0)
        self.assists = match_data.get('assists', 0)
        self.deaths = match_data.get('deaths', 0)
        self.kd_ratio = round(self.kills / self.deaths if self.deaths != 0 else self.kills, 1)
        self.kda_ratio = round((self.kills + self.assists) / self.deaths if self.deaths != 0 else (self.kills + self.assists), 1)
        self.total_damage = "null"
        self.total_healing = "null"
        self.damage_per_minute = 'null'
        self.healing_per_minute = 'null'
        self.total_damage_taken = 'null'
        self.total_damage_taken_per_minute = 'null'
        self.accuracy = 'null'
        self.final_hits = 'null'
        self.last_kills = 'null'
        rank_lv = match_data.get('rank_level', 1)
        self.rank = RANK_DATA.get(rank_lv, (None, None, None, None)) if rank_lv is not None else (None, None, None, None)
        self.rank = self.rank[0] if self.rank else None
        self.rank_delta = match_data.get('score_change', '-')
        self.placement = match_data.get('placement', 12)





    def get_stat_per_min(self, stat_value: int | float) -> int:
        if self.duration <= 0:
            return 0

        return round(stat_value * 60 / self.duration)

    def addFullMatch(self, data):
        if not data:
            return print(f"No data. Failed at Match.parseFullMatch method: MatchId - {self.mid}")
        teams = data.get("teams", [])
        self.duration = data.get("duration_seconds", 600)
        for team in teams:
            if team.get("camp", 3) == self.player_team:
                players = team.get("players", [])
                for player in players:
                    if player.get("player_uid", "0") == str(self.Uid):
                        self.total_damage = player.get("damage", 0)
                        self.total_damage_taken = player.get("blocked", 0)
                        self.total_healing = player.get("healing", 0)
                        self.accuracy = player.get("accuracy", 0)
                        self.final_hits = player.get("final_hits", 0)
                        
                        self.damage_per_minute = self.get_stat_per_min(self.total_damage)
                        self.total_damage_taken_per_minute = self.get_stat_per_min(self.total_damage_taken)
                        self.healing_per_minute = self.get_stat_per_min(self.total_healing)
                        heroes = player.get("heroes", [])
                        for hero_data in heroes:
                            obj = MatchHero(hero_data)
                            self.full_heroes.append(obj)

                        self.full_heroes.sort(key=lambda hero: hero.time_played, reverse=True)


                        
                    
    def getFullMatch(self, event=None):
        from tracker_trim import getFullMatchRivalsData
        if not self.bIncomplete:
            return None
        data = getFullMatchRivalsData(self.mid)
        if data:
            self.addFullMatch(data)
            self.bIncomplete = False
            return "Success"



    def convert_timestamp(self, timestamp):
        from datetime import datetime, timezone

        try:
        
            then = datetime.fromtimestamp(timestamp, timezone.utc)
            now = datetime.now(timezone.utc)

            seconds = max(0, (now - then).total_seconds())

            minutes = seconds / 60
            hours = seconds / 3600
            days = seconds / 86400

            if minutes < 60:
                return f"{round(minutes)}m"

            elif hours < 24:
                return f"{int(hours)}h"

            elif days < 30:
                return f"{int(days)}d"

            elif days < 365:
                return f"{int(days / 30)}mo"

            else:
                return f"{int(days / 365)}y"
        except Exception:
            return "-"
    def getSegmentFromType(self, data, seg_type):
        segments = data["data"]["segments"]
        hero_segment = next((segment for segment in segments if segment.get("type") == seg_type),
                                None
                            )
        return hero_segment

class MatchHistory:
    
    def __init__(self, match_data):
        #match_data = match_data.get("data", None)
        self.skipped = False
        self.download_widget = None
        self.superframe_object: SuperFrame = None
        self.imagesRendered = {}
        self.fullMatchFetched = match_data.get('metadata', {}).get('fullMatchFetched', False)
        match_stats = match_data['segments'][0]['stats']
        self.duration = match_data['metadata']['duration']
        self.winning_team = match_data['metadata']['winningTeamId']
        self.mid = match_data['attributes']['id']
        self.player_accountId = match_data['segments'][0]['attributes']['accountId']    
        self.timestamp = self.convert_timestamp(match_data.get('metadata', {}).get('timestamp', None))
        self.result = match_data['segments'][0]['metadata']['result']
        self.isMvp = match_data['segments'][0]['metadata']['isMvp']
        self.isSvp = match_data['segments'][0]['metadata']['isSvp']
        self.scores = match_data['metadata']['scores']
        self.player_team = match_data['segments'][0]['metadata']['teamId']
        self.heroes_used = [
                hero['name']
                for hero in (match_data['segments'][0]['metadata'].get('heroes') or [])
            ]
        #self.heroes_used = []
        self.full_heroes: dict[str, Hero] = {}
        self.check_if_hero_stats(match_data['segments'])
        self.bIncomplete = True if not self.full_heroes else False
        self.time_played = match_stats['timePlayed']['value']
        self.kills = match_stats['kills']['value']
        self.assists = match_stats['assists']['value']
        self.deaths = match_stats['deaths']['value']
        self.kd_ratio = match_stats['kdRatio']['value']
        self.kda_ratio = match_stats['kdaRatio']['value']
        self.total_damage = match_stats['totalHeroDamage']['value']
        self.total_healing = match_stats['totalHeroHeal']['value']
        self.damage_per_minute = int(round(match_stats['totalHeroDamagePerMinute']['value']))
        self.healing_per_minute = int(round(match_stats['totalHeroHealPerMinute']['value']))
        self.total_damage_taken = match_stats['totalDamageTaken']['value']
        self.total_damage_taken_per_minute = int(round(match_stats['totalDamageTakenPerMinute']['value']))
        self.last_kills = match_stats['lastKills']['value']
        self.rank, self.rank_tier = strip_rank_tier2(match_stats['ranked']['metadata']['tierName'])
        self.rank_delta = match_stats.get('rankedDelta', {}).get('displayValue', "-")

    def check_if_hero_stats(self, segments):
        for segment in segments:
            if segment.get("type") == "hero":
                player_account = segment.get("attributes", {}).get("accountId", "Null")
                if player_account == self.player_accountId:
                    hero_id = segment.get("attributes", {}).get("heroId", "Unknown")
                    mock_rivalsdata = {"hero_id": hero_id,"level": 0, "points": 0}
                    hero = Hero(mock_rivalsdata)

                    #hero_name, hero_role = hero_id_to_info(hero_id)
                    hero_stats = segment.get("stats", {})
                    hero.add_stats(hero_stats)
                    self.full_heroes[hero.Name] = hero
                    self.bIncomplete = False
                    self.fullMatchFetched = True

    def add_detailedmatch(self, detailed_match_data):
        data = detailed_match_data.get("data", {})
        if not data:
            return print(f"No data. Failed at Match.add_detailedmatch method: MatchId - {self.mid}")
        segments = data.get("segments", [])
        self.check_if_hero_stats(segments)
                    
    def getFullMatch(self, event=None):
        from tracker_trim import getFullMatchGG
        if not self.bIncomplete:
            return 
        status = getFullMatchGG(self, self.mid)
        if status == "Success":
            self.bIncomplete = False
            print(f"Full match data fetched successfully for MatchId - {self.mid}")
            return status


        else:
            self.bIncomplete = True
            return "Error"



    def convert_timestamp(self, timestamp):
        from datetime import datetime, timezone

        try:
        
            then = datetime.fromisoformat(timestamp)
            now = datetime.now(timezone.utc)

            seconds = max(0, (now - then).total_seconds())

            minutes = seconds / 60
            hours = seconds / 3600
            days = seconds / 86400

            if minutes < 50:
                return f"{round(minutes)}m"

            elif hours < 16:
                return f"{int(hours)}h"

            elif days < 30:
                return f"{int(days)}d"

            elif days < 365:
                return f"{int(days / 30)}mo"

            else:
                return f"{int(days / 365)}y"
        except Exception:
            return "-"
    def getSegmentFromType(self, data, seg_type):
        segments = data["data"]["segments"]
        hero_segment = next((segment for segment in segments if segment.get("type") == seg_type),
                                None
                            )
        return hero_segment

class Hero:
    def __init__(self, data, ):
        self.Id = str(data.get("hero_id", "Unknown"))
        
        self.bRivalsData = False
        self.Name, self.Role = hero_id_to_info(self.Id)

        self.ProficiencyLevel = data.get("level", 0)
        self.Wins = 0
        self.Losses = 0
        self.WinRate = "0%"
        self.WinRateRaw = 0.0
        self.Matches = 0
        self.Stats = Stats(
            role=self.Role
        )
        self.RivalsDataStats = RivalsData_Stats()
        self.bRivalsHeroes = False
        
    def add_stats(self, stats):
        self.Stats.add(stats)
    
    def add_RivalsData_stats(self, stats, rank):
        if not stats:
            return
        
        time = self.RivalsDataStats.add(stats, rank)
        #self.Stats = self.RivalsDataStats
        return time

from fingerprint import Fingerprint
FP = Fingerprint()
class Player:
    team_counts = Counter()
    def __init__(self, data, bGG=False):
        self.SeasonAPI = config.season
        self.season_string_fetched = None
        self.Name = data.get("name", "Unknown")
        self.StarName = False
        self.bRivalsMatchHistoryVisible = False
        self.avg_placement = None
        self.RivalsDataTotalTime = 0
        self.Uid = str(data.get("uid", "Unknown"))
        #self.UidInt = int(data.get("uid", 0))
        self.best_rank = None
        self.season_rank = None
        self.lifetimePeakRanked = None
        self.currentRank = None
        self.seasonPeak = None
        self.short_season = None
        self.Team = data.get("side")
        self.TeamId = data.get("team_id", None)
        if self.TeamId is not None:
            Player.team_counts[self.TeamId] += 1
        self.TeamId_Img = None
        self.seasons_string = ""
        self.Mood = data.get("mood", None)
        self.Icon = data.get("icon", "Unknown")
        self.PlayerImgId = self.Icon
        self.bRivalsData = False  
        self.bRivalsOV = False
        self.bRivalsHeroes = False
        self.bRivalsTopHeroes = False
        self.bRivalsProficiency = False
        self.bDiscoveredIdentity = False
        self.bDiscoveredIdentity_Db = False
        #self.bPrivate = "**" in self.Name
        self.bProfile = False
        self.bMatchHistory = False
        self.bHeroes = False
        self.Fingerprint = None
        self.bFingerprintName = None
        self.Heroes: dict[str, Hero] = {}
        self.Roles: dict[str, Role] = {}
        self.bPrivate =  False
        self.bRoles = False
        self.seasonal_overview = None
        self.full_overview = None
        self.matches: List[MatchHistory] = []
        self.RivalsDataOverview: RivalsData_Overview = RivalsData_Overview()
        self.Losses = data.get("losses", None)
        self.Wins = data.get("wins", None)

        rank_lv = data.get("rank", {}).get("level", None)
        self.Rank = rank_lv
        match = CachedTeams.find_player(self)
        if match:
            self.bCached = True
            print(f"Player {self.Name} is cached.")
        else:
            self.bCached = False
        

        self.RivalsDataRankedInfo = RANK_DATA.get(rank_lv, (None, None, None, None)) if rank_lv is not None else (None, None, None, None)
        fingerprint = {
            "name": None if "**" in (data.get("name") or "") else data.get("name"),
            "icon": data.get("icon"),
            "proficiency": data["proficiency"]
        } if data.get("proficiency") else None

        if fingerprint:
            self.Fingerprint = Fingerprint()
            self.Fingerprint.create_fingerprint(fingerprint)
            if self.Fingerprint.name:
                self.Fingerprint.save_fingerprint()
                #print(f"Saved fingerprint for {self.Fingerprint.name}")
                self.bFingerprintName = True
            else:
                self.bFingerprintName = False
                result = self.Fingerprint.find_match()
                name = result.get("name") if result else None
                if name and "**" not in name:
                    if name == "Unknown":
                        name = None
                    else:
                        best_score = result["score"]
                        base_score = result["unadjusted_score"]
                        q = result["quality"]
                        self.Fingerprint.name = name
                        self.bFingerprintName = True
                        #self.Fingerprint.save_fingerprint()
                        old_name = self.Name if hasattr(self, "Name") else None

                        Name = name


                        


                        if not self.Uid or self.Uid == "None":
                            import tracker_trim
                            uid_data, result = tracker_trim.getRivalsDataUID(tracker_trim.safe_ign(Name))
                            if result:
                                if uid_data:
                                    Uid = uid_data.get('uid', None)
                                    icon = uid_data.get('icon', None)
                                    self.Uid = str(Uid) if Uid else "Unknown"
                                    self.Icon = str(icon) if icon else "Unknown"
                                    self.Name = Name
                                    print(
                                        f" ~ \033[92m - Player identified via fingerprint database: "
                                        f" {old_name} -> {self.Name} "
                                        f" Uid -> {self.Uid} | "
                                        f" Base Score: {base_score}% | Adjusted Score: ({best_score}%)\033[0m"
                                    )
                                    self.bDiscoveredIdentity_Db = True
                                    self.StarName = old_name

                            




        if self.Losses is not None and self.Wins is not None:
            total_matches = self.Wins + self.Losses
            self.OVWinRate = f"{int(self.Wins / total_matches * 100)}%" if total_matches > 0 else "0%"
            self.OVMatches = total_matches
            self.bRivalsData = True
            self.bRivalsOV = True

        flag = False
        for hero_data in data.get("proficiency") or []:
            id = hero_data.get("hero_id", "Unknown")
            if id == 1057:
                for i in range(1, 4):
                    dead = {"hero_id": id *10 + i, "level": hero_data.get("level", 0), "points": hero_data.get("points", 0)}
                    flag = True
                    hero = Hero(dead)
                    hero.bRivalsData = True
                    self.Heroes[hero.Name] = hero
            else:
                flag = True
                hero = Hero(hero_data)
                hero.bRivalsData = True
                self.Heroes[hero.Name] = hero
        if flag:
            self.bRivalsProficiency = True
            self.bRivalsHeroes = True
            self.bRivalsData = True

        flag = False
        for hero_data in data.get("top_heroes") or []:
            flag = True
            id = str(hero_data.get("hero_id", "Unknown"))
            name, role = hero_id_to_info(id)
            if not name in self.Heroes:
                continue
            hero = self.Heroes[name]
            hero.bRivalsData = True


            hero.Wins = hero_data.get("wins", 0)
            hero.Losses = hero_data.get("losses", 0)
            hero.Matches = hero.Wins + hero.Losses
            wp_raw = hero.Wins / (hero.Wins + hero.Losses) * 100 if (hero.Wins + hero.Losses) > 0 else 0
            hero.WinRateRaw = wp_raw
            hero.WinRate = f"{int(wp_raw)}%"
            
        if flag:
            self.bRivalsTopHeroes = True
            self.bRivalsHeroes = True
            self.bRivalsData = True

        if self.bRivalsProficiency and not self.bRivalsTopHeroes:
            self.Heroes = dict(
                sorted(
                    self.Heroes.items(),
                    key=lambda item: item[1].ProficiencyLevel,
                    reverse=True
                )
            )
        else: 
            self.Heroes = dict(
                    sorted(
                        self.Heroes.items(),
                        key=lambda item: item[1].Matches,
                        reverse=True
                    )
                )

        
    def add_RivalsData_profile(self, data):
        

        if not data:
            return
        history_visible = data.get("match_history_is_visible", 1)
        print(history_visible)
        self.bRivalsMatchHistoryVisible = True if history_visible < 1 else False
        #overwrite
        self.bRivalsMatchHistoryVisible = False
        self.Mood = data.get("mood", None)
        rank_data = data.get("rank_game_season", {})
        best_info = max(
        (info for season, info in rank_data.items() if str(season).startswith("1")),
        key=lambda info: info["max_rank_score"],
        default=None,
        )

        current_season_data = next(
            (v for k, v in rank_data.items()
            if k.startswith("1") and k.endswith(str(config.season))),
            None
        )
        matches = current_season_data.get("battle_count", 0) if current_season_data else 0
        self.SeasonAPI -= 1 if matches < 10 else 0
        #print(f" ~ ⚠️ Player {self.Name} only played {matches} matches this season. Grabbing stats from \033[96m S{self.SeasonAPI} \033[0m instead.")
        best_lv = best_info.get("max_level", 0) if best_info else 0
        self.RivalsDataRankedInfo = RANK_DATA.get(best_lv, (None, None, None, None)) if best_lv is not None else (None, None, None, None)
        self.lifetimePeakRanked = self.RivalsDataRankedInfo
        best_season = best_info.get("rank_game_id", 0) / 2 if best_info else 0
        self.short_season = "S" + str(best_season)
        self.seasons_string = "S" + str(best_season)

        season_fetched = self.SeasonAPI / 2 
        self.season_string_fetched = "S" + str(season_fetched) 


        #self.bPrivate = True if not self.seasonal_overview else False
    def build_RivalsData_Overview(self):
            
            self.RivalsDataOverview.add_Heroes(self.Heroes)
            self.bProfile = True
    def add_proficiency_late(self, data, return_fp=False):
        flag = False

        fingerprint_data = {
            "name": self.Name,
            "proficiency": []
        } if return_fp else None

        prof_data = next(iter(data.values()), {}).get(
            "hero_proficiency_infos", {}
        )

        for hero_id, proficiency in prof_data.items():
            hero_data = {
                "hero_id": int(hero_id),
                "level": int(proficiency.get("proficiency_level", 0)),
                "points": int(proficiency.get("proficiency_points", 0))
            }

            # Append hero data to fingerprint dictionary
            if fingerprint_data is not None:
                fingerprint_data["proficiency"].append(hero_data) 

            name, role = hero_id_to_info(str(hero_id))

            if name in self.Heroes:
                hero = self.Heroes[name]
                hero.ProficiencyLevel = hero_data["level"]
            else:
                hero = Hero(hero_data)
                self.Heroes[name] = hero

            hero.bRivalsData = True
            flag = True

        return fingerprint_data if flag else None

    def getRolesData(self, data):
        roles = []
        for segment in data["data"]:
            if segment["type"] == "hero-role":
                roles.append(segment)
        return roles
    def sort_by_time(self, data):
        segments = data["data"]
        hero_segments = [segment for segment in segments if segment.get("type") == "hero"]
        sorted_heroes = sorted(hero_segments, key=lambda x: x["stats"]["timePlayed"]["value"], reverse=True)
        return sorted_heroes  
    
    def add_matches(self, matches):
        matchhistory = matches['data']['matches']
        if matchhistory:
            
            self.matches: List[MatchHistory] = [MatchHistory(match) for match in matchhistory]

    def add_RivalsData_heroes(self, data):
        if data:
            time = 0
            for entry in data:
                hero_name, Role = hero_id_to_info(entry.get("hero_id", 0))
                HeroObj = self.Heroes.get(hero_name, None)
                if HeroObj:
                    time_ = HeroObj.add_RivalsData_stats(entry.get("competitive", {}), entry.get("rank", None))
                    HeroObj.bRivalsHeroes = True
                    if isinstance(time_, (int, float)) and time_ is not None:
                        time += time_
            self.RivalsDataTotalTime = time
            
            self.Heroes = dict(
                                sorted(
                                    self.Heroes.items(),
                                    key=lambda item: item[1].RivalsDataStats.matches_played,
                                    reverse=True
                                )
                            )
            self.build_RivalsData_Overview()

    def add_RivalsData_MatchHistory(self, data):
        if data:
            matches = data.get("matches", [])

            
        self.matches: List[RivalsDataMatchHistory] = [RivalsDataMatchHistory(self.Uid,match) for match in matches]
        placements = [m.placement for m in self.matches if m.placement is not None]
        self.avg_placement = mean(placements) if placements else 0
        #print(f"Average placement: {self.avg_placement} - {self.Name}")
    def add_profile(self, profile_data):
        
        if profile_data:
            overview_data = getSegmentFromType(profile_data, "overview")
            rank_data = getSegmentFromType(profile_data, "ranked-peaks")

            s = overview_data.get("attributes", {}).get("season", config.season) / 2
            
            short_season = f"S{int(s)}" if s.is_integer() else f"S{s}"
            

            # Rank data : stored as a tuple of (tierName, tierShortName, seasonShortName, color hex)


            if not self.lifetimePeakRanked:
                self.lifetimePeakRanked = (strip_rank_tier(rank_data.get('stats', {}).get('lifetimePeakRanked', {}).get('metadata', {}).get('tierName', None)),rank_data.get('stats', {}).get('lifetimePeakRanked', {}).get('metadata', {}).get('tierShortName', None),rank_data.get('stats', {}).get('lifetimePeakRanked', {}).get('metadata', {}).get('seasonShortName', None),rank_data.get('stats', {}).get('lifetimePeakRanked', {}).get('metadata', {}).get('color', "#a592e2"))
            if not self.currentRank:
                self.currentRank = (strip_rank_tier(overview_data.get('stats', {}).get('ranked', {}).get('metadata', {}).get('tierName', None)),overview_data.get('stats', {}).get('ranked', {}).get('metadata', {}).get('tierShortName', None), short_season if short_season else "S?", overview_data.get('stats', {}).get('ranked', {}).get('metadata', {}).get('color', "#a592e2"))
            if not self.seasonPeak:
                self.seasonPeak = (strip_rank_tier(overview_data.get('stats', {}).get('peakRanked', {}).get('metadata', {}).get('tierName', None)),overview_data.get('stats', {}).get('peakRanked', {}).get('metadata', {}).get('tierShortName', None),short_season if short_season else "S?", overview_data.get('stats', {}).get('peakRanked', {}).get('metadata', {}).get('color', "#a592e2"))



            if not self.best_rank:
                self.best_rank = self.lifetimePeakRanked[0] if self.lifetimePeakRanked[0] else self.seasonPeak[0] if self.seasonPeak[0] else self.currentRank[0] if self.currentRank[0] else  None
            if not self.season_rank:
                self.season_rank = self.seasonPeak[0] if self.seasonPeak[0] else self.currentRank[0] if self.currentRank[0] else None

            
            self.seasons_string += " + " + short_season if self.seasons_string != "" else short_season
            if self.seasonal_overview is None:
                self.seasonal_overview = Overview()
            self.seasonal_overview.addOverviewData(overview_data)
            self.full_overview = self.seasonal_overview
            sorted_heros = self.sort_by_time(profile_data)
            


            
            roles_data = self.getRolesData(profile_data)
            #total_matches = self.seasonal_overview.getOverviewMatchesPlayed() if self.seasonal_overview else 0
            for role in roles_data:
                role_name = role.get("metadata", {}).get("name", "Unknown")
                if role_name not in self.Roles:
                    self.Roles[role_name] = Role()
                    self.Roles[role_name].add_role(role)
                    self.bRoles = True
                else:
                    self.Roles[role_name].add_role(role)

            


            # if roles_data:
            #         self.roles: List[Role] = [Role(role_seg) for role_seg in roles_data]
            #         self.roles.sort(key=lambda r: r.time_played, reverse=True)
                    
            for h in sorted_heros:
                hname = h.get("metadata", {}).get("name", None)
                stats = h.get("stats", {})
                HERO = self.Heroes.get(hname)

                if HERO is None:
                    continue
                if HERO == "Winter Solider":
                    print("Winter Solider found")
                HERO.add_stats(stats)

                self.bHeroes = True

            # Rebuild dict in descending matches-played order
            self.Roles = dict(
                sorted(
                    self.Roles.items(),
                    key=lambda item: item[1].Stats.matches_played,
                    reverse=True
                )
            )

            self.Heroes = dict(
                sorted(
                    self.Heroes.items(),
                    key=lambda item: item[1].RivalsDataStats.matches_played,
                    reverse=True
                )
            )

            self.bPrivate = False 



import helpers  



    
def getDefaultProficiency():
    import time

    timestamp = int(time.time())
    if config.BLANK_PROFICIENCY is None:
        if config.HEROES_METADATA is None:
            config.updateHeroesMetadata()

        else:
            s = config.HEROES_METADATA.get("data", {}).get("date", {}).get("season", None)
            if s is None or s != config.season:
                config.updateHeroesMetadata()

        

    else:
        s = config.HEROES_METADATA.get("data", {}).get("date", {}).get("season", None)
        if s is None or s != config.season:
            config.updateHeroesMetadata()

    return config.BLANK_PROFICIENCY






class MatchGG:
    def __init__(self, data, enemy_team=None):
        if not data:
            raise ValueError("Match data is empty or None.")
            return None
        self.UserId = str(UID)
        self.Teammates = defaultdict(list)
        self.UserTeam = None
        self.EnemyTeam = None

        if enemy_team is not None:
            self.EnemyTeam = enemy_team
            self.UserTeam = 1 if self.EnemyTeam == 0 else 0

        self.players: list[Player] = []
        if not isinstance(data, dict):
            data = data[0]
        players_data = self.getPlayerSegments(data)


        

        # Find user's team
        if self.UserTeam is None or self.EnemyTeam is None:
            for player in players_data:
                if str(player.get("attributes", {}).get("playerUid", {})) == self.UserId:
                    self.UserTeam = player.get("side")
                    self.EnemyTeam = 1 if self.UserTeam == 0 else 0
                    break

        self.blank_proficiency = getDefaultProficiency()
            

        


        players_rd_data = [self.buildPlayerDict(player) for player in players_data if player.get("metadata", {}).get("teamId", None) == self.EnemyTeam]

        


        # Build enemy players
        self.players = [
            Player(data, bGG=True)
            for data in players_rd_data
            if data.get("side") == self.EnemyTeam
        ]

        

         
        #print("Done")

    

    def getPlayerSegments(self, data):
        try:
            segments = data.get("data", {}).get("segments", [])
            player_segments = [segment for segment in segments if segment.get("type") == "player"]
            return player_segments
        except Exception as e:
            print(f"Error getting player segments: {e}")
            return []
    
    def buildTopHeroes(self, top):
        top_heroes = []
        for hero in top:

            hero_id = hero.get("heroId", "Unknown")
            matches_played = hero.get("matchesPlayed", 0)
            top_heroes.append({
                "hero_id": hero_id,
                "losses": round(matches_played/2, 1),
                "wins": round(matches_played/2, 1),
            })
        return top_heroes
    
    
    def getProficiency(self, name, uid):
        if "**" in name or uid is None:

            
            return self.blank_proficiency
        from tracker_trim import getRivalsDataProficiency
        pdata = getRivalsDataProficiency(uid)
        if pdata is None:
            return self.blank_proficiency
        proficiency = []
        try:
            prof_dict = next(iter(pdata.values()))["hero_proficiency_infos"]
            prof_dict = dict(sorted(
            prof_dict.items(),
            key=lambda item: item[1].get("proficiency_level", 0),
            reverse=True
        ))
            for hero_id in prof_dict:
                hero_data = prof_dict[hero_id]
                proficiency.append({
                    "hero_id": int(hero_id),
                    "level": int(hero_data.get("proficiency_level", 0)),
                    "points": int(hero_data.get("proficiency_points", 0))
                })
            return proficiency
        except Exception as e:
            print(f"Error processing proficiency data: {e}")
            return self.blank_proficiency
    
    def buildPlayerDict(self, pdata):
        stats = pdata.get("stats", {})

        games = stats.get("seasonMatchesPlayed", {}).get("value") or 0

        win_ratio = (stats.get("seasonWinPct", {}).get("value") or 0) / 100

        losses = int(round(games * (1 - win_ratio)))

        wins = int(round(games * win_ratio))

        level = stats.get("level", {}).get("value") or 0

        score = stats.get("peakRank", {}).get("value") or 0

        uid = pdata.get("attributes", {}).get("playerUid")
        uid = str(uid) if uid is not None else None

        md = pdata.get("metadata", {})

        side = md.get("teamId", None)

        partyid = md.get("partyId", None)

        top_heroes = md.get("topHeroes", [])

        top_heroes_list = self.buildTopHeroes(top_heroes)

        name = md.get("platformInfo", {}).get("platformUserHandle", "******69")

        proficiency = self.getProficiency(name, uid) 





        player_dict = {
            "ai": False,
            "games": games,
            "icon": "3TRACKERGG",
            "losses": losses,
            "name": name,
            "proficiency": proficiency,
            "rank": {
                "level": level,
                "score": score
            },
            "side": side,
            "team_id": partyid,
            "top_heroes": top_heroes_list,
            "uid": uid,
            "wins": wins
        }
        return player_dict
        
    def check_for_teammates(self):
        from collections import defaultdict
        print("Cchecking teammates...")
        

        for player in self.players:
            if player.TeamId is not None and Player.team_counts[player.TeamId] > 1:
                self.Teammates[player.TeamId].append(player)

        for team in self.Teammates:
            players = self.Teammates[team]
            if len(players) > 1:
                private_players = {}
                public_players = []
                for player in players:
                    if "**" in player.Name:
                        private_players[player.Icon] = player
                    elif player.bRivalsData:
                        public_players.append(player)

                    

                if private_players and public_players:
                    import tracker_trim
                    for pub in public_players:
                        data = tracker_trim.getRivalsDataTeammates(pub)
                        if data is None:
                            continue
                        if data:
                            for teammate in data:
                                t_icon = str(teammate.get("icon", "null"))
                                
                                if t_icon in private_players:
                                    t_name = teammate.get("name", None)
                                    t_uid = teammate.get("teammate_uid", None)
                                    if t_name is not None and t_uid is not None:
                                        found_player = private_players.pop(t_icon)
                                        print(f"🕵️ Discovered identity! '{found_player.Name}' -> '{t_name}' via teammate '{pub.Name}'")
                                        found_player.StarName = found_player.Name
                                        found_player.Name = t_name
                                        
                                        found_player.Uid = t_uid
                                        found_player.bPrivate = False
                                        
                                        found_player.bDiscoveredIdentity = True
                                        proficiency = tracker_trim.getRivalsDataProficiency(found_player)
                                        if proficiency is None:
                                            continue
                                        found_player.add_proficiency_late(proficiency)

                                        if not private_players:
                                            break
                            if not private_players:
                                break

class Lobby2:
    def __init__(self, time, player_dict, party_id=None):
        self.time = time
        self.players: list[dict] = [player_dict]
        self.party_id = party_id

    def add_player(self, player_dict: dict):
        self.players.append(player_dict)

        # Implement the logic to refresh the live match here

class Lobby3:
    def __init__(
        self,
        time,
        player_dict: dict | list[dict],
        party_id=None
    ):
        self.time = time
        self.party_id = party_id

        if isinstance(player_dict, list):
            self.players: list[dict] = player_dict.copy()
        else:
            self.players: list[dict] = [player_dict]

    def add_player(self, player_dict: dict):
        self.players.append(player_dict)

class Lobby:
    def __init__(
        self,
        time,
        player: Player | dict | list[Player | dict],
        party_id=None
    ):
        self.time = time
        self.party_id = party_id

        self.players: list[Player | dict] = (
            player.copy() if isinstance(player, list) else [player]
        )

    def add_player(self, player: Player | dict):
        self.players.append(player)

    def to_dict(self):
        return {
            "time": self.time,
            "players": [
                {
                    "name": p.Name,
                    "uid": p.Uid,
                    "icon": p.Icon,
                    "wins": p.Wins,
                    "rank": p.Rank
                } if isinstance(p, Player) else p
                for p in self.players
            ]
        }


class Match:
    def __init__(self, data, enemy_team=None, path = None):
        if not data:
            raise ValueError("Match data is empty or None.")
            return None
        self.UserId = str(UID)
        self.Teammates = defaultdict(list)
        self.UserTeam = None
        self.EnemyTeam = None
        self.bDebug = False
        self.bCached = True if not enemy_team else False
        self.path_2 = None
        self.path = path if path is not None else None
        
        if enemy_team is not None:
            self.EnemyTeam = enemy_team
            self.UserTeam = 1 if self.EnemyTeam == 2 else 2
            self.bDebug = True

        self.players: list[Player] = []
        self.players_teammates: list[Player] = []


        players_data = data.get("players", {}).values()
        self.start_time = data.get("start_time")
        self.refresh_time = self.start_time + 150
        self.elapsed_time = self.get_elapsed_time()

        if enemy_team is None:
            if self.elapsed_time < 150:
                print(f"Scheduling live match refresh in 150 seconds for match starting at {self.start_time}")

                self.schedule_callback(150, lambda: self.refresh_live_match(note="Scheduled refresh"))
            elif self.elapsed_time >= 150:
                print(f"Match has already been running for {self.elapsed_time} seconds, no need to schedule a refresh.")

        # Convert once because we'll need to traverse twice
        players_data = list(players_data)

        # Find user's team
        if self.UserTeam is None or self.EnemyTeam is None:
            for data in players_data:
                if str(data.get("uid")) == self.UserId:
                    self.UserTeam = data.get("side")
                    self.EnemyTeam = 1 if self.UserTeam == 2 else 2
                    break

        # Build enemy players
        self.players = [
            Player(data)
            for data in players_data
            if data.get("side") == self.EnemyTeam
        ]

        self.players_teammates = [
                    Player(data)
                    for data in players_data
                    if data.get("side") == self.UserTeam
                ]
        
        self.Parties: dict[str, Lobby] = {}
        if self.bCached:
            for player in self.players + self.players_teammates:
                party = player.TeamId

                if party is None:
                    continue

                if party not in self.Parties:
                    self.Parties[party] = Lobby(
                        self.start_time,
                        player,
                        party
                    )
                else:
                    self.Parties[party].add_player(player)

        

        # self.Parties: dict[str, Lobby] = {}
        # def build_lobby_player_dict(player: Player):
        #     return {"name": player.Name, "uid": player.Uid, "icon": player.Icon, "wins": player.Wins, "rank": player.Rank}
        # for player in self.players + self.players_teammates:
        #     party = player.TeamId
        #     if party is None:
        #         continue
        #     if party not in self.Parties:
        #         player_lobby_data = build_lobby_player_dict(player)
        #         self.Parties[party] = Lobby(self.start_time, player_lobby_data, party)
                

        #     else:
        #         lobby = self.Parties[party]
        #         player_lobby_data = build_lobby_player_dict(player)
        #         lobby.add_player(player_lobby_data)


            

        #print("Done")
    def get_elapsed_time(self):
        return int(time.time() - self.start_time)
    def schedule_callback(self, seconds, callback):
        elapsed = time.time() - self.start_time
        remaining = max(0, seconds - elapsed)

        timer = threading.Timer(remaining, callback)
        timer.daemon = True
        timer.start()

        return timer

    def database_parties(self):
        lobby: Lobby
        for lobby in self.Parties.values():

            for player in lobby.players:
                print(player.Name)
    
    def refresh_live_match(self, path=None, note=None):
        #self.bDebug = True
        

        if self.path:
            self.path_2 = self.path.removesuffix(".json") + "_2.json"
        
        if self.bDebug:
            
            live_match_data = helpers.load_json(self.path_2)

        else:


            
            import tracker_trim
            live_match_data, mid = tracker_trim.getLive()
        if note:
            print("AUTO REFRESH")
        if not live_match_data:
            return
        if self.path and self.path_2:
            helpers.save_json(self.path_2, live_match_data) if not self.bDebug and self.path_2 else None

        # Filter to user's team
        enemy_players = {
            k: v for k, v in live_match_data["players"].items()
            if v.get("side") != self.UserTeam
        }

        teammate_players = {
                    k: v for k, v in live_match_data["players"].items()
                    if v.get("side") == self.UserTeam
                }

        # Create new fingerprints
        self.find_full_matches(self.players, enemy_players)
        self.find_full_matches(self.players_teammates, teammate_players)
        
        CachedTeams.add_lobbies(self.Parties)
        CachedTeams.save()

        # new_fingerprints = []

        # for data in live_match_data["players"].values():
        #     if not data.get("proficiency"):
        #         continue

        #     fp = Fingerprint()
        #     fp.create_fingerprint(data)

        #     if fp.name:
                
        #         new_fingerprints.append(fp)

        # # Compare against existing Player objects
        # for player in self.players:

        #     if player.bFingerprintName or player.Fingerprint is None:
        #         continue

        #     best_match = None
        #     best_score = 0

        #     for new_fp in new_fingerprints:

        #         result = new_fp.compare_fingerprints(
        #             player.Fingerprint,
        #             threshold=95.0
        #         )

        #         if result["match"] and result["score"] > best_score:
        #             best_match = new_fp
        #             best_score = result["score"]

        #     if best_match is not None:
        #         old_name = player.Name

        #         player.Name = best_match.name
        #         player.Fingerprint = best_match
        #         player.bFingerprintName = True
        #         player.Fingerprint.save_fingerprint()

        #         print(
        #             f" ~ \033[92mPrivate player matched. Saving fingerprint: "
        #             f"{old_name} -> {player.Name} "
        #             f"({best_score}%)\033[0m"
        #         )

        #         # Prevent matching the same refreshed player twice
        #         new_fingerprints.remove(best_match)

    def find_full_matches(self, players, live_match_data):
        new_fingerprints = []
        for data in live_match_data.values():
            if not data.get("proficiency"):
                continue

            fp = Fingerprint()
            fp.create_fingerprint(data)

            if fp.name:
                
                new_fingerprints.append(fp)

        # Compare against existing Player objects
        for player in players:

            if player.bFingerprintName or player.Fingerprint is None:
                continue

            best_match = None
            best_score = 0

            for new_fp in new_fingerprints:

                result = new_fp.compare_fingerprints(
                    player.Fingerprint,
                    threshold=95.0
                )

                if result["match"] and result["score"] > best_score:
                    best_match = new_fp
                    best_score = result["score"]

            if best_match is not None:
                old_name = player.Name

                player.Name = best_match.name
                import tracker_trim
                uid_data, result = tracker_trim.getRivalsDataUID(tracker_trim.safe_ign(player.Name))
                if result:
                    player.Uid = uid_data.get("uid", None)
                player.Fingerprint = best_match
                player.bFingerprintName = True
                player.Fingerprint.save_fingerprint()

                print(
                    f" ~ \033[92mPrivate player matched. Saving fingerprint: "
                    f"{old_name} -> {player.Name} "
                    f"({best_score}%)\033[0m"
                )

                # Prevent matching the same refreshed player twice
                new_fingerprints.remove(best_match)

        
                
    
    def refresh_live_matchOld(self):
        def filter_team(self, data):
            data["players"] = {
                k: v for k, v in data["players"].items()
                if v.get("side") == self.UserTeam
            }
            return data

        
        if not self.bDebug:
            return
        import tracker_trim
        live_match_data, mid = tracker_trim.getLive()
        live_match_data = filter_team(self, live_match_data)

    def check_for_teammates(self):
        from collections import defaultdict
        return_fp = False
        
        print("Checking for teammates...")
        for player in self.players:
            if player.TeamId is not None and Player.team_counts[player.TeamId] > 1:
                self.Teammates[player.TeamId].append(player)

        for team in self.Teammates:
            players = self.Teammates[team]
            if len(players) > 1:
                private_players = {}
                public_players = []
                for player in players:
                    if "**" in player.Name:
                        private_players[player.Icon] = player
                    elif player.bRivalsData:
                        public_players.append(player)

                    

                if private_players and public_players:
                    import tracker_trim
                    for pub in public_players:
                        data = tracker_trim.getRivalsDataTeammates(pub)
                        if data is None:
                            continue
                        if data:
                            for teammate in data:
                                t_icon = str(teammate.get("icon", "null"))
                                
                                if t_icon in private_players:
                                    t_name = teammate.get("name", None)
                                    t_uid = teammate.get("teammate_uid", None)
                                    if t_name is not None and t_uid is not None:
                                        found_player: Player = private_players.pop(t_icon)
                                        print(f"🕵️ Discovered identity! '{found_player.Name}' -> '{t_name}' via teammate '{pub.Name}'")
                                        found_player.StarName = found_player.Name
                                        found_player.Name = t_name
                                        
                                        found_player.Uid = t_uid
                                        found_player.bPrivate = False
                                        
                                        found_player.bDiscoveredIdentity = True
                                        return_fp = True if not found_player.Fingerprint else False
                                            
                                        proficiency = tracker_trim.getRivalsDataProficiency(found_player.Uid)
                                        if proficiency is None:
                                            continue
                                        prof_fingerprint = found_player.add_proficiency_late(proficiency, return_fp)
                                        if found_player.Fingerprint and not found_player.bFingerprintName:
                                            found_player.Fingerprint.add_name(found_player.Name)
                                            found_player.bFingerprintName = True
                                            found_player.Fingerprint.save_fingerprint()

                                        elif not found_player.Fingerprint and prof_fingerprint:
                                            found_player.Fingerprint = Fingerprint()
                                            fp = found_player.Fingerprint
                                            fp.create_fingerprint(prof_fingerprint)
                                            found_player.bFingerprintName = True
                                            found_player.Fingerprint.save_fingerprint()

                                        

                                        if not private_players:
                                            break
                            if not private_players:
                                break
                    
def get_minutes_old(timestamp):
    return (time.time() - timestamp) / 60
class CachedParties:
    def __init__(self, data):
        self.Data: dict[str, dict] = {}

        for party_id, party_data in (data or {}).items():
            timestamp = party_data.get("time", 0)

            if get_minutes_old(timestamp) > 180:
                continue

            if not party_data.get("players"):
                continue

            self.Data[str(party_id)] = party_data

    def find_player(self, player: Player):
        party = player.TeamId
        if party is None:
            return None

        party_data = self.Data.get(str(party))
        if party_data is None:
            return None

        

        players = party_data.get("players", [])
        for cached in players:
            test = 0
            if str(cached.get("uid")) == str(player.Uid):
                test += 1
            if str(cached.get("icon")) == str(player.Icon):
                test += 1
            if abs(int(cached.get("wins", 0)) - int(player.Wins)) <= 6:
                test += 1

            if abs(int(cached.get("rank", 0)) - int(player.Rank)) <= 1:
                test += 1
            if test >= 2:
                return cached

        return None

    def add_lobbies(self, lobbies: dict[str, Lobby]):
        for party_id, lobby in lobbies.items():
            self.Data[str(party_id)] = lobby.to_dict()

    def save(self):
        le = len(self.Data)
        print(f"Saving {le} cached parties to {config.party_db_path}")
        with open(config.party_db_path, "w", encoding="utf-8") as f:
            json.dump(self.Data, f, indent=4, ensure_ascii=False)








if config.DbParties:
    CachedTeams = CachedParties(config.DbParties or {})
CachedTeams = CachedParties(config.DbParties or {})
        
    
class LiveMatch:
    
    class FetchedTeammate:
        def __init__(self,data):
            self.Uid = data.get("teammate_uid")
            self.Name = data.get("name")
            self.PlayerImgId = data.get("icon")
            self.Games = data.get("games")
            self.Wins = data.get("wins")
            self.Losses = data.get("losses")
            
        def convertToMatchPlayer(self,p: "LiveMatch.MatchPlayer"):
            self.bPrivate = True
            self.PrivateName = p.Name
            self.Team = p.Team
            self.Proficiency = p.Proficiency
            self.Teammates = []
            self.FetchedTeammates = []
            self.bHasFetchedTeammates = False
            self.TeamId = p.TeamId
            
        def addTeammate(self,pobj):
            self.Teammates.append(pobj)
            
            
    class MatchPlayer:
        def __init__(self, data):
            self.Name = data.get("name")
            
            self.bPrivate = True if "**" in self.Name else False
            self.Team = data.get("side")
            self.Proficiency = data.get("proficiency")
            self.Uid = data.get("uid")
            self.TeamId = data.get("team_id")
            self.PlayerImgId = data.get("icon")
            self.Teammates: List[LiveMatch.MatchPlayer] = []
            self.FetchedTeammates: List[LiveMatch.FetchedTeammate] = []
            self.bHasFetchedTeammates = False
            self.RealPlayer = None
            
        def addTeammate(self, pobj):
            self.Teammates.append(pobj)
            
        
            
    def __init__(self, json, match_id, user_id):
        self.MatchId = match_id
        self.UserId = user_id
        print(type(json))    
        self.Players: List[LiveMatch.MatchPlayer] = []
        self.PrivatePlayers: List[LiveMatch.MatchPlayer] = []
        for player in json.get("players", []):
            data = json["players"][player]
            uid = data.get("uid", None)
            if uid == str(self.UserId):
                team = data.get("side", None)
                print(team)
                self.UserTeam = team
                self.EnemyTeam = 1 if team == 2 else 2
                break
        for player in json.get("players", []):
            data = json["players"][player]
            team = data.get("side", None)
            if team == self.EnemyTeam:
                if "**" in data.get("name"):
                    self.PrivatePlayers.append(self.MatchPlayer(data))
                    print("Player '" + data.get("name") +"'"+ ": Hidden")
                else:
                    self.Players.append(self.MatchPlayer(data))
                    print("Player '" + data.get("name")+"'" + ": Public")
        print("Done")
        
    
                    
                        
                    
                    
    
                    
                
        

class RivalsDataPlayer:
    class Match:
        def __init__(self,json):
            def getMatchScore(score):
                player = score.get("player", 0)
                opp = score.get("opponent", 0)
                return player, opp
            self.MatchId = json.get("match_uid")
            self.bWin = json.get("is_win")
            self.Season = json.get("season")
            self.RankScore = json.get("rank_score")
            self.RankLevel = json.get("rank_level")
            self.ScoreChange = json.get("score_change")
            self.Team = json.get("team")
            self.HeroId = json.get("hero_id")
            self.Kills = json.get("kills")
            self.Deaths= json.get("deaths")
            self.Assists = json.get("assists")
            self.bMvp = json.get("is_mvp")
            self.bSvp = json.get("is_svp")
            self.MatchScore = getMatchScore(json.get("team_score"))
            
    class Overview:
       def __init__(self):
           self.GamesPlayed = 0
           self.Kills = 0
           self.Deaths = 0
           self.Assists = 0
           self.Wins = 0
           self.Losses = 0
           self.Kd = 0
           self.WinRate = 0
           
       def addGames(self, games):
           self.GamesPlayed += games
           
       def addKills(self, kills):
           kills = round(kills)
           self.Kills += kills
           
       def addDeaths(self, d):
           d = round(d)
           self.Deaths += d
           
       def addAssists(self, a):
           a = round(a)
           self.Assists += a
           
       def addWins(self,w):
           self.Wins += w
           
       def addLosses(self, l):
           self.Losses += l
           
       def CalculateValues(self):
           self.Kd = round(self.Kills / self.Deaths,1) if self.Deaths != 0 else round(self.Kills,1)
           g = self.GamesPlayed if self.GamesPlayed != 0 else 1
           self.WinRate= str(int(round(self.Wins / g *100,0))) + '%'

    class Hero:
        def __init__(self,json,proficiency):
            self.HeroId = json.get("hero_id")
            self.Role = None
            self.HeroName = self.getHeroName()
            self.GamesPlayed = json.get("games")
            self.Wins = json.get("wins")
            self.Losses = json.get("losses")
            self.Kills = json.get("kills")
            self.Deaths= json.get("deaths")
            self.Assists = json.get("assists")
            self.Proficiency = proficiency
            self.Kd = self.getKd()
            
            
        def getKd(self):
            k = self.Kills * self.GamesPlayed
            d = self.Deaths * self.GamesPlayed
            kd = k / d if d != 0 else k
            return round(kd,1)
            
        def getHeroName(self):
            d = config.HERO_KEYS.get(str(self.HeroId), "Unknown")
            name = d.get("name", "Unknown")
            roles = d.get("roles", [])
            self.Role = roles[0] if roles else "Unknown"

            return name
            
            
    def __init__(self, json):
      
      if json and len(json) > 0:
          player = json[0]
          self.Aid = player["aid"]
          _, self.Uid= self.Aid.split("_")
          self.Uid = int(self.Uid)
          self.Name = player["name"]
          self.PlayerImgId= player["config_server"]["cur_head_icon_id"]
          self.Heroes = []
          self.Teammates = []
          self.MatchHistory = []
          self.Rank = {}
          self.RankScore = 0
          self.RankLevel = 0
          self.Roles = {}
          self.Ov = None
          
    def UpdateRank(self, level, score):
          self.RankLevel = level
          self.RankScore = score
          
    def initOverviewRoles(self):
         vanguard = self.Overview()
         dps = self.Overview()
         heal = self.Overview()
         overview = self.Overview()
         self.Roles = {"Vanguard": vanguard, "Duelist": dps, "Strategist": heal}
         self.Ov = overview
         Ov = self.Ov
         for hero in self.Heroes:
             r = hero.Role
             #print(hero.GamesPlayed)
             Role = self.Roles[r]
             Ov.addGames(hero.GamesPlayed)
             Role.addGames(hero.GamesPlayed)
             Ov.addKills(hero.GamesPlayed * hero.Kills)
             Role.addKills(hero.GamesPlayed * hero.Kills)
             Ov.addDeaths(hero.GamesPlayed * hero.Deaths)
             Role.addDeaths(hero.GamesPlayed * hero.Deaths)
             Ov.addAssists(hero.GamesPlayed * hero.Assists)
             Role.addAssists(hero.GamesPlayed * hero.Assists)
             Ov.addWins(hero.Wins)
             Role.addWins(hero.Wins)
             Ov.addLosses(hero.Losses)
             Role.addLosses(hero.Losses)
         self.Roles["Vanguard"].CalculateValues()
         self.Roles["Duelist"].CalculateValues()
         self.Roles["Strategist"].CalculateValues()
         self.Ov.CalculateValues()
         
         
if __name__ == "__main__":
    pass
        
