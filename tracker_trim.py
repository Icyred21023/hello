#pylint:disable=W0621
"""
tracker_trim_fast.py — Optimized Selenium version of tracker_trim.
Key optimizations over tracker_trim_og:
  - Batched per-player API calls (profile+heroes+match_history) in a single
    execute_async_script via Promise.all  (3 round-trips → 1)
  - Block images/CSS/fonts during init page load
  - Script timeout set once, JS fetch scripts pre-compiled as constants
  - Dead code stripped, season JS URL discovered dynamically
"""
import config
if not config.mobile_mode:
    import undetected_chromedriver as uc
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
import time, json, os, re

if not config.mobile_mode:
    import psutil
from datetime import date
import helpers
from urllib.parse import quote

BROWSER = None
bFullDebug = False

d = date.today()
DAY = d.day
MONTH = d.month
YEAR = d.year
DAY_COUNT = d.toordinal()
NAMES_LIST = []

class TurnstileRequired(Exception):
    pass

def safe_del(self):
    try:
        self.quit()
    except Exception:
        pass
if not config.mobile_mode:
    uc.Chrome.__del__ = safe_del


# ---------------------------------------------------------------------------
# Pre-compiled JS fetch scripts (parsed once by Python, sent to browser)
# ---------------------------------------------------------------------------
_JS_POST = """
const [url, payload] = [arguments[0], arguments[1]];
const done = arguments[arguments.length - 1];
fetch(url, {
    method: "POST", credentials: "include",
    headers: {"Accept":"application/json","Content-Type":"application/json"},
    body: JSON.stringify(payload)
}).then(async r => {
    const t = await r.text();
    done({ok:r.ok, status:r.status, text:t});
}).catch(e => done({ok:false, status:0, error:String(e), text:""}));
"""

_JS_GET = """
const url = arguments[0];
const done = arguments[arguments.length - 1];
fetch(url, {
    method: "GET", credentials: "include",
    headers: {"Accept":"application/json, text/plain, */*"}
}).then(async r => {
    const t = await r.text();
    done({ok:r.ok, status:r.status, text:t});
}).catch(e => done({ok:false, status:0, error:String(e), text:""}));
"""

_JS_BATCH_POST = """
const requests = arguments[0];
const done = arguments[arguments.length - 1];
Promise.all(requests.map(([url, payload]) =>
    fetch(url, {
        method: "POST", credentials: "include",
        headers: {"Accept":"application/json","Content-Type":"application/json"},
        body: JSON.stringify(payload)
    }).then(async r => {
        const t = await r.text();
        return {ok:r.ok, status:r.status, text:t};
    }).catch(e => ({ok:false, status:0, error:String(e), text:""}))
)).then(done);
"""

# ---------------------------------------------------------------------------
# Process management
# ---------------------------------------------------------------------------
def kill_brave_selenium_instances():
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info["name"] and proc.info["name"].lower() == "brave.exe":
                cmdline = " ".join(proc.info.get("cmdline") or [])
                if "selenium_admin_profile" in cmdline.lower():
                    proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

def kill_selenium_chrome():
    killed = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['name'] and proc.info['name'].lower() == 'chrome.exe':
                cmdline = ' '.join(proc.info.get('cmdline') or [])
                if '--user-data-dir' in cmdline and 'selenium' in cmdline.lower():
                    proc.kill()
                    killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    if killed:
        print(f"✔ Killed {killed} Selenium Chrome processes.")

def _get_browser_version(path, default=147):
    try:
        folders = [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f))]
        for f in folders:
            if re.match(r'^\d+\.\d+\.\d+\.\d+$', f):
                return int(f.split('.')[0])
    except Exception:
        pass
    return default


# ---------------------------------------------------------------------------
# Browser class — optimized init and fetch methods
# ---------------------------------------------------------------------------
class Browser:
    def __init__(self):
        brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"
        chrome_path = r"C:\Program Files\Google\Chrome\Application"

        if os.path.exists(brave_path):
            self.bBraveBrowser = True
            kill_brave_selenium_instances()
            ver = _get_browser_version(brave_path)
            browser_exe = os.path.join(brave_path, "brave.exe")
        else:
            self.bBraveBrowser = False
            kill_selenium_chrome()
            ver = _get_browser_version(chrome_path)
            browser_exe = None

        opts = uc.ChromeOptions()
        if browser_exe:
            opts.binary_location = browser_exe

        profile_path = os.path.join(os.environ["TEMP"], "selenium_admin_profile")
        opts.add_argument(f"--user-data-dir={profile_path}")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--start-minimized")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument("--no-default-browser-check")
        opts.add_argument("--no-first-run")
        # Block images/CSS/fonts during page loads — only need HTML+JS for CF challenge
        opts.add_experimental_option("prefs", {
            "profile.managed_default_content_settings.images": 2,
            "profile.managed_default_content_settings.stylesheets": 2,
            "profile.managed_default_content_settings.fonts": 2,
        })

        self.driver = uc.Chrome(
            options=opts,
            use_subprocess=False,
            user_multi_procs=True,
            version_main=ver,
        )
        # Set script timeout once globally (covers all execute_async_script calls)
        self.driver.set_script_timeout(15)
        self.driver.set_window_size(1, 1)
        self.driver.set_window_position(2559, 1439)

    def wait_for_captcha(self, timeout=60):
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.title != "Just a moment..."
            )
            return True
        except Exception:
            return False

    def kill_all(self):
        kill_brave_selenium_instances() if self.bBraveBrowser else kill_selenium_chrome()

    def set_captcha_window(self):
        self.driver.set_window_size(1200, 900)
        self.driver.set_window_position(100, 100)

    def set_tiny_window(self):
        self.driver.set_window_size(1, 1)
        self.driver.set_window_position(2559, 1439)

    def get_driver(self):
        return self.driver

    def get_test(self, url):
        self.driver.get(url)
        text = f"{self.driver.title}\n{self.driver.page_source}"
        markers = (
            "ERR_TIMED_OUT", "ERR_CONNECTION_RESET", "ERR_CONNECTION_CLOSED",
            "ERR_NAME_NOT_RESOLVED", "ERR_INTERNET_DISCONNECTED", "ERR_NETWORK_CHANGED",
        )
        return next((m for m in markers if m in text), None)

    def close(self):
        driver, self.driver = self.driver, None
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass

    def get(self, url):
        self.driver.get(url)
        text = f"{self.driver.title}\n{self.driver.page_source}"
        markers = (
            "ERR_TIMED_OUT", "ERR_CONNECTION_RESET", "ERR_CONNECTION_CLOSED",
            "ERR_NAME_NOT_RESOLVED", "ERR_INTERNET_DISCONNECTED", "ERR_NETWORK_CHANGED",
        )
        return next((m for m in markers if m in text), None)

    def fetch_url(self, url):
        self.driver.get(url)
        pre = WebDriverWait(driver=self.driver, timeout=4, poll_frequency=0.1).until(
            EC.presence_of_element_located((By.TAG_NAME, "pre"))
        )
        return pre

    # ------ Core fetch methods using pre-compiled JS ------

    def _handle_turnstile(self):
        """Navigate to trigger turnstile solve in-browser, return True on success."""
        print("⚠️ Turnstile detected, refreshing browser to verify.")
        self.driver.get("https://rivalsdata.com/player/448275725")
        self.set_captcha_window()
        time.sleep(25)
        self.set_tiny_window()

    def fetch_post(self, url, payload, timeout=15):
        result = self.driver.execute_async_script(_JS_POST, url, payload)

        if result.get("error"):
            raise RuntimeError(f"Browser fetch failed: {result['error']}")

        if not result.get("ok"):
            status = result.get("status")
            text = result.get("text", "")

            if status == 403 and "turnstile required" in text.lower():
                self._handle_turnstile()
                # Retry once
                result = self.driver.execute_async_script(_JS_POST, url, payload)
                if result.get("error"):
                    raise RuntimeError(f"Browser fetch failed: {result['error']}")
                if not result.get("ok"):
                    if result.get("status") == 403 and "turnstile required" in result.get("text", "").lower():
                        return None
                try:
                    return json.loads(result["text"])
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"Response was not valid JSON.\n"
                        f"Body: {result.get('text', '')[:500]}"
                    ) from exc

        try:
            return json.loads(result["text"])
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Response was not valid JSON.\n"
                f"Body: {result.get('text', '')[:500]}"
            ) from exc

    def fetch_batch_post(self, requests_list):
        """Execute multiple POSTs in parallel via Promise.all.
        requests_list: list of [url, payload] pairs.
        Returns: list of parsed JSON results (None for failures).
        """
        results = self.driver.execute_async_script(_JS_BATCH_POST, requests_list)

        parsed = []
        turnstile_hit = False
        for r in results:
            if not r.get("ok"):
                if r.get("status") == 403 and "turnstile required" in r.get("text", "").lower():
                    turnstile_hit = True
                parsed.append(None)
            else:
                try:
                    parsed.append(json.loads(r["text"]))
                except (json.JSONDecodeError, KeyError):
                    parsed.append(None)

        # If any request hit turnstile, solve and retry ALL failed ones
        if turnstile_hit:
            self._handle_turnstile()
            retry_indices = [i for i, p in enumerate(parsed) if p is None]
            if retry_indices:
                retry_requests = [requests_list[i] for i in retry_indices]
                retry_results = self.driver.execute_async_script(_JS_BATCH_POST, retry_requests)
                for idx, r in zip(retry_indices, retry_results):
                    if r.get("ok"):
                        try:
                            parsed[idx] = json.loads(r["text"])
                        except (json.JSONDecodeError, KeyError):
                            pass

        return parsed

    def fetch_get(self, url, timeout=10):
        result = self.driver.execute_async_script(_JS_GET, url)

        if result.get("error"):
            raise RuntimeError(f"Browser fetch failed: {result['error']}")

        if not result.get("ok"):
            return {"errors": [{"code": "Collector::Private", "message": "Match history is private.", "data": {}}]}

        return json.loads(result["text"])

    def fetch_get_js(self, url, timeout=10):
        result = self.driver.execute_async_script(_JS_GET, url)

        if result.get("error"):
            raise RuntimeError(f"Browser fetch failed: {result['error']}")

        if not result.get("ok"):
            return {"errors": [{"code": "Collector::Private", "message": "Match history is private.", "data": {}}]}

        return result["text"]

    def fetch_post2(self, url, payload, timeout=10):
        result = self.driver.execute_async_script(_JS_POST, url, payload)
        if result.get("error"):
            raise RuntimeError(f"Browser fetch failed: {result['error']}")
        if not result.get("ok"):
            raise RuntimeError(
                f"HTTP {result.get('status')} {result.get('text', '')[:500]}"
            )
        try:
            return json.loads(result["text"])
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Response was not valid JSON:\n{result.get('text', '')[:500]}") from exc


# ---------------------------------------------------------------------------
# URL/payload builder
# ---------------------------------------------------------------------------
def build_rivalsdata_url_payload(kind="player", mid="null", uid=config.USER_UID, season=config.season, name=None):
    if "player" in kind.lower():
        return "https://api.rivalsdata.com/player", {"uid": int(uid)}
    elif "live2" in kind.lower():
        return "https://api.rivalsdata.com/live", {"uid": int(uid)}
    elif "live" in kind.lower():
        return "https://api.rivalsdata.com/live", {"match_id": mid, "uid": int(uid)}
    elif "match_full" in kind.lower():
        return "https://api.rivalsdata.com/match", {"match_id": str(mid)}
    elif "cached_match_history" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/matches/cached", {"uid": int(uid), "cursor": None, "season": int(season), "mode": 2}
    elif "match_history" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/matches", {"uid": int(uid), "cursor": None, "season": int(season), "mode": 2}
    elif "heroes" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/stats/heroes", {"uid": int(uid), "season": int(season)}
    elif "teammates" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/teammates", {"uid": int(uid), "season": int(season)}
    elif "proficiency" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/proficiency", {"uid": int(uid)}
    elif "getuid" in kind.lower():
        if name is None:
            return None, None
        return "https://api.rivalsdata.com/players/autocomplete", {"q": name}


def safe_ign(name):
    ign = (name or "").strip()
    return quote(ign, safe="")


from RDMO import Match, MatchHistory, Player
from typing import List


def parsePlayer(j: dict = None):
    status = j.get("status")
    if status is None:
        return False
    elif "battle_id" in status:
        return status.get("battle_id", False)
    elif "state" in status:
        if status.get("state", 0) == 6:
            return True
    return False


# ---------------------------------------------------------------------------
# Browser init helper — ensures CF challenge is cleared on first use
# ---------------------------------------------------------------------------
def BROWSER_check_init():
    global BROWSER
    bGetSite = BROWSER is None or BROWSER.driver is None
    if bGetSite:
        BROWSER = Browser()
    return BROWSER, bGetSite


def _ensure_site_ready(b, driver, bGetSite):
    """Navigate to rivalsdata.com and clear CF challenge if needed."""
    if bGetSite:
        driver.get("https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()


# ---------------------------------------------------------------------------
# Public API functions
# ---------------------------------------------------------------------------
def getRivalsDataHeroesData(player: Player, browser: Browser | None = None):
    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    if player.Uid == "Unknown" or player.Uid == "None" or not player.Uid:
        print(f"❌ RivalsData heroes fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid UID.")
        return None

    url, pay = build_rivalsdata_url_payload(kind="heroes", uid=int(player.Uid))
    if url is None or pay is None:
        return None
    try:
        return b.fetch_post(url, pay)
    except Exception as e:
        print(e)
        return None


def getRivalsDataUID(player: str = ""):
    def parse_autocomplete_response(d):
        for user in d:
            if user.get("exact", False):
                return user, True
            else:
                return user, False
        return None, False

    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    url, pay = build_rivalsdata_url_payload(kind="getuid", name=player)
    if url is None or pay is None:
        return None
    try:
        data = b.fetch_post(url, pay)
        return parse_autocomplete_response(data)
    except Exception as e:
        print(e)
        return None


def getRivalsDataMatchHistory(player: Player):
    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    if player.Uid == "Unknown" or player.Uid == "None" or not player.Uid:
        return None

    url, pay = build_rivalsdata_url_payload(kind="match_history", uid=int(player.Uid))
    if url is None or pay is None:
        return None
    try:
        return b.fetch_post(url, pay)
    except Exception as e:
        print(e)
        return None


def getRivalsDataProficiency(uid):
    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    url, pay = build_rivalsdata_url_payload(kind="proficiency", uid=uid)
    if url is None or pay is None:
        return None
    try:
        return b.fetch_post(url, pay)
    except Exception as e:
        print(e)
        return None


def getRivalsDataTeammates(player: Player, season=config.season):
    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    url, pay = build_rivalsdata_url_payload(kind="teammates", uid=player.Uid, season=season)
    if url is None or pay is None:
        return None
    try:
        return b.fetch_post(url, pay)
    except Exception as e:
        print(e)
        return None


def getLive():
    global BROWSER
    if BROWSER is None:
            
        BROWSER = Browser()
        b  = BROWSER
        driver = b.driver
        driver.get(f"https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    elif BROWSER.driver is None:
        BROWSER = Browser()
        b  = BROWSER
        driver = b.driver
        driver.get(f"https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()

        
    b = BROWSER
    driver = b.driver

    print(f" \033[1;36m⭳\033[0m Fetching live match for \033[1;33m{config.USER_NAME}\033[0m")
    for attempt in range(1, 11):
        try:
            url, pay = build_rivalsdata_url_payload(kind="live2")
            data = b.fetch_post(url, pay)

            if data and "error" not in data:
                print(f"\r✅ Live match data fetched for {config.USER_NAME} from RivalsData.".ljust(120))
                return data, None
            elif data and "error" in data:
                msg = f"Attempt {attempt}/10 failed: '{data['error']}'"
            else:
                msg = f"Attempt {attempt}/10 failed: Invalid response"

        except Exception as e:
            import traceback
            traceback.print_exc()
            msg = f"Attempt {attempt}/10 failed: {type(e).__name__}: {e}"

        print(f"\r{msg}".ljust(120), end="", flush=True)
        if attempt < 10:
            time.sleep(3)

    print("\rMax attempts reached. Exiting.".ljust(120))
    return None, None


def check_isPrivate(d):
    return not d.get("errors", None)


def doDebug(player: Player, ign: str):
    path = os.path.join(config.script_dir, "debug", "_LiveDebug")
    profile = os.path.join(path, f"{ign}_profile.json")
    matches = os.path.join(path, f"{ign}_matches.json")
    if os.path.exists(profile):
        with open(profile, "r", encoding="utf-8") as f:
            player.add_profile(json.load(f))
    if os.path.exists(matches):
        with open(matches, "r", encoding="utf-8") as f:
            player.add_matches(json.load(f))


def getFullMatchRivalsData(mid):
    global BROWSER
    if BROWSER is None or BROWSER.driver is None:
        BROWSER = Browser()
        b = BROWSER
        b.driver.get("https://rivalsdata.com")
        if b.driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    b = BROWSER
    url, pay = build_rivalsdata_url_payload(mid=mid, kind="match_full")
    data = b.fetch_post(url, pay)
    return data if data and "error" not in data else None


# ---------------------------------------------------------------------------
# Dynamic ranks JS URL discovery
# ---------------------------------------------------------------------------
_cached_ranks_url = None

def _find_ranks_js_url(b):
    """Find the current ranks-*.js URL by checking the page source."""
    global _cached_ranks_url
    if _cached_ranks_url:
        return _cached_ranks_url
    try:
        src = b.driver.page_source
        m = re.search(r'["\'/](assets/ranks-[a-zA-Z0-9_-]+\.js)["\']', src)
        if m:
            _cached_ranks_url = f"https://rivalsdata.com/{m.group(1)}"
            return _cached_ranks_url
        # Try fetching index HTML directly
        result = b.driver.execute_async_script(_JS_GET, "https://rivalsdata.com/")
        if result.get("ok"):
            m = re.search(r'["\'/](assets/ranks-[a-zA-Z0-9_-]+\.js)["\']', result["text"])
            if m:
                _cached_ranks_url = f"https://rivalsdata.com/{m.group(1)}"
                return _cached_ranks_url
            # Find main index JS, search inside it
            idx = re.search(r'["\'/](assets/index-[a-zA-Z0-9_-]+\.js)["\']', result["text"])
            if idx:
                idx_url = f"https://rivalsdata.com/{idx.group(1)}"
                r2 = b.driver.execute_async_script(_JS_GET, idx_url)
                if r2.get("ok"):
                    m2 = re.search(r'["\'/](assets/ranks-[a-zA-Z0-9_-]+\.js)["\']', r2["text"])
                    if m2:
                        _cached_ranks_url = f"https://rivalsdata.com/{m2.group(1)}"
                        return _cached_ranks_url
    except Exception as e:
        print(f"[season] Error discovering ranks JS: {e}")
    return None


# ---------------------------------------------------------------------------
# getRivalsDataFull — the main per-match data fetch, now batched
# ---------------------------------------------------------------------------
def getRivalsDataFull(match: Match | list, refresh=False):

    def parseJSSeason(js):
        import chompjs
        m = re.search(r"\bvar\s+e\s*=\s*(?=\{)", js)
        if not m:
            raise ValueError("Could not find 'var e = {' in the JS file")
        return chompjs.parse_js_object(js[m.end():])

    def saveLatestSeasonData(d):
        helpers.save_json(
            path=os.path.join(config.local_marvel_tracker_path, "season.json"),
            data=d,
        )

    def fetchLatestSeasonData():
        ranks_url = _find_ranks_js_url(b)
        if not ranks_url:
            # Fallback to hardcoded pattern
            ranks_url = "https://rivalsdata.com/assets/ranks-BiAAcu_R.js"
        js = b.fetch_get_js(ranks_url)
        if not isinstance(js, str) or not js.strip():
            raise ValueError("Invalid or empty JS response.")
        return parseJSSeason(js)

    def parseSeasonJSON(data):
        now = time.time()
        next_id = None
        for season in reversed(data["seasons"]):
            starts_at = season.get("starts_at")
            ends_at = season.get("ends_at")
            name = season.get("name")
            if starts_at is None:
                continue
            if now < starts_at:
                next_id = season["id"]
                continue
            if ends_at is not None and now >= ends_at:
                return season["id"] + 1, None
            valid = bool(name and name.strip().lower() != "null")
            return season["id"], valid
        return next_id, None

    def handleCurrentSeason():
        path = os.path.join(config.local_marvel_tracker_path, "season.json")
        local_season = None
        local_status = None

        if os.path.exists(path):
            try:
                data = helpers.load_json(path=path)
                local_season, local_status = parseSeasonJSON(data)
                if local_season is not None:
                    local_season = int(local_season)
            except Exception as e:
                print(f"⚠️ Invalid local season data: {e}")

        if local_season is not None and local_status is True:
            return local_season

        fallback_season = local_season if local_season is not None else config.season

        try:
            print("⚠️ Refreshing season metadata...")
            new_data = fetchLatestSeasonData()
            new_season, new_status = parseSeasonJSON(new_data)
            if new_season is None:
                raise ValueError("No current season found in fetched data.")
            if new_status is not True:
                raise ValueError("Fetched season metadata is incomplete.")
            new_season = int(new_season)
            saveLatestSeasonData(new_data)
            print("❗❗ Fetched and saved latest season data.")
            return new_season
        except Exception as e:
            print(
                "\033[1;31m"
                f"\nERROR: Unable to update season metadata.\n"
                f"Reason: {e}\n"
                f"Falling back to season ID: {fallback_season}\n"
                "\033[0m"
            )
            return int(fallback_season)

    # --- Main body ---
    global BROWSER
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    _ensure_site_ready(b, driver, bGetSite)

    players = match.players if not refresh else match
    season_api = handleCurrentSeason()

    if season_api > config.season:
        print(f"Rivalsdata.com has a newer season ({season_api}) than configured ({config.season}). Updating.")
        config.season = season_api
        config.save_season(season_api)

    for player in players:
        if "***" in player.Name:
            player.bHeroes = False
            player.bProfile = False
            player.bMatchHistory = False
            player.bPrivate = True
            continue

        # Build all 3 requests for this player
        hero_season = player.SeasonAPI if player.SeasonAPI else config.season
        requests_list = [
            ["https://api.rivalsdata.com/player", {"uid": int(player.Uid)}],
            ["https://api.rivalsdata.com/player/stats/heroes", {"uid": int(player.Uid), "season": int(hero_season)}],
            ["https://api.rivalsdata.com/player/matches/cached", {"uid": int(player.Uid), "cursor": None, "season": int(config.season), "mode": 2}],
        ]

        # Execute all 3 in parallel — single round-trip
        results = b.fetch_batch_post(requests_list)
        profile_data, heroes_data, match_history_data = results

        if profile_data and "error" not in profile_data:
            player.add_RivalsData_profile(profile_data)

        icon = '❌'
        if heroes_data and "error" not in heroes_data:
            player.add_RivalsData_heroes(heroes_data)
            player.bRivalsHeroes = True
            player.bHeroes = True
            icon = '✅'
        print(f"\t{icon} \033[1m Rivals Data Heroes\033[0m fetched for {player.Name} (Season {hero_season}).")

        icon = '❌'
        if match_history_data and "error" not in match_history_data:
            player.add_RivalsData_MatchHistory(match_history_data)
            player.bMatchHistory = True
            icon = '✅'
        print(f"\t{icon} \033[1m Rivals Data Match History\033[0m fetched for {player.Name}.")


def getRivalsDataHeroes(match: Match | list):
    b, bGetSite = BROWSER_check_init()
    _ensure_site_ready(b, b.driver, bGetSite)

    players = match.players
    for player in players:
        if player.Uid is None:
            continue
        data = getRivalsDataHeroesData(player, browser=b)
        if data:
            player.add_RivalsData_heroes(data)
            print(f"\t✅ \033[1m Rivals Data Heroes\033[0m fetched for {player.Name}.")

        data = getRivalsDataMatchHistory(player)
        if data:
            player.add_RivalsData_MatchHistory(data)
            print(f"\t✅ \033[1m Rivals Data Match History\033[0m fetched for {player.Name}.")
