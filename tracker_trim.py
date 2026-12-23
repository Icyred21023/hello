#pylint:disable=W0621
import config
if not config.mobile_mode:
    import undetected_chromedriver as uc
    
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
import time, json, os, re


if not config.mobile_mode:
    import psutil
from datetime import date
import helpers

from urllib.parse import quote

BROWSER = None
driver_path = "s"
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


def kill_brave_selenium_instances():
    TARGET_SUBSTRING = "selenium_admin_profile"  # <--- match only the Selenium sessions

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info["name"] and proc.info["name"].lower() == "brave.exe":
                cmdline = " ".join(proc.info.get("cmdline") or [])
                if TARGET_SUBSTRING.lower() in cmdline.lower():
                    print(f"🔪 Killing Brave PID {proc.pid} | CMD: {cmdline[:120]}...")
                    proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    print("✅ Finished scanning for Brave Selenium instances.")


def kill_selenium_chrome():
    killed = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['name'] and proc.info['name'].lower() == 'chrome.exe':
                cmdline = ' '.join(proc.info.get('cmdline') or [])
                if '--user-data-dir' in cmdline and 'selenium' in cmdline.lower():
                    print(f"Killing Selenium Chrome PID {proc.pid}")
                    proc.kill()
                    killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    print("No Selenium Chrome processes found." if killed == 0 else f"✔ Killed {killed} Selenium Chrome processes.")


def get_installed_chrome_major_version(default=147):


    path = r"C:\Program Files\Google\Chrome\Application"   # replace with your target path
    folders = [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f))]
    try:
        for f in folders:
            if re.match(r'^\d+\.\d+\.\d+\.\d+$', f):
                default = int(f.split('.')[0])
                print(f"\n🛈 Chrome version: 🛈 {default} from folder: {f}\n")
                return default
            else:
                return default
    except Exception:
        pass
    return default


def get_installed_brave_major_version(default=147):


    path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"   # replace with your target path
    folders = [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f))]
    try:
        for f in folders:
            if re.match(r'^\d+\.\d+\.\d+\.\d+$', f):
                default = int(f.split('.')[0])
                print(f"\n🛈 Brave version: 🛈 {default} from folder: {f}\n")
                return default
            else:
                return default
    except Exception:
        pass
    return default


class Browser:
    def __init__(self):

        brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"
        if os.path.exists(brave_path):
            self.bBraveBrowser = True
            data_dir = config.brave_data_dir
            browser_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
            kill_brave_selenium_instances()
            brave_major = get_installed_brave_major_version(default=147)
        # ---- CHROME BROWSER DETECTION ----
        else: 
            browser_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            self.bBraveBrowser = False
            data_dir = None
            chrome_major = get_installed_chrome_major_version(default=147)
            #print(f"Detected Chrome major version: {chrome_major}")
            kill_selenium_chrome()


        self.options = uc.ChromeOptions()
        if self.bBraveBrowser:
            self.options.binary_location = browser_path
        profile_path = os.path.join(os.environ["TEMP"], "selenium_admin_profile")

        self.options.add_argument(f"--user-data-dir={profile_path}")

        self.options.add_argument("--disable-gpu")
        self.options.add_argument("--start-minimized")
    #     self.options.set_capability(
    #     "goog:loggingPrefs",
    #     {
    #         "performance": "ALL",
    #         "browser": "ALL",
    #     },
    # )
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_argument("--no-default-browser-check")
        self.options.add_argument("--no-first-run")
        self.caps = DesiredCapabilities.CHROME.copy()
        self.caps["pageLoadStrategy"] = "eager"

        if self.bBraveBrowser:
            self.driver = uc.Chrome(options=self.options, desired_capabilities=self.caps, use_subprocess=False, user_multi_procs=False, version_main=brave_major)
        else:
            self.driver = uc.Chrome(options=self.options, desired_capabilities=self.caps, use_subprocess=False, user_multi_procs=False, version_main=chrome_major)
        self.driver.execute_cdp_cmd(
        "Network.enable",
        {
            "maxTotalBufferSize": 100_000_000,
            "maxResourceBufferSize": 50_000_000,
            "maxPostDataSize": 10_000_000,
        },
    )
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
    def get_test(self,url):

        driver = self.driver
        driver.get(url)
        text = f"{driver.title}\n{driver.page_source}"
        markers = (
            "ERR_TIMED_OUT",
            "ERR_CONNECTION_RESET",
            "ERR_CONNECTION_CLOSED",
            "ERR_NAME_NOT_RESOLVED",
            "ERR_INTERNET_DISCONNECTED",
            "ERR_NETWORK_CHANGED",
        )
        return next((m for m in markers if m in text), None)
    def close(self):
        driver,self.driver=self.driver,None
        if driver is not None:
            try: driver.quit()
            except Exception: pass

    def fetch_url(self, url):
        self.driver.get(url)
        pre = WebDriverWait(driver=self.driver, timeout=4,poll_frequency=0.1).until(
            EC.presence_of_element_located((By.TAG_NAME, "pre"))
        )
        return pre

    def get(self, url):
        self.driver.get(url)
        text = f"{self.driver.title}\n{self.driver.page_source}"
        markers = (
            "ERR_TIMED_OUT",
            "ERR_CONNECTION_RESET",
            "ERR_CONNECTION_CLOSED",
            "ERR_NAME_NOT_RESOLVED",
            "ERR_INTERNET_DISCONNECTED",
            "ERR_NETWORK_CHANGED",
        )
        return next((m for m in markers if m in text), None)

    def fetch_post(self, url, payload, timeout=10):
        self.driver.set_script_timeout(timeout)

        script = """
            const url = arguments[0];
            const payload = arguments[1];
            const done = arguments[arguments.length - 1];

            fetch(url, {
                method: "POST",
                credentials: "include",
                headers: {
                    "Accept": "application/json",
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            })
            .then(async response => {
                const text = await response.text();

                done({
                    ok: response.ok,
                    status: response.status,
                    statusText: response.statusText,
                    url: response.url,
                    contentType: response.headers.get("content-type"),
                    text: text
                });
            })
            .catch(error => {
                done({
                    ok: false,
                    status: 0,
                    error: String(error),
                    text: ""
                });
            });
        """

        result = self.driver.execute_async_script(
            script,
            url,
            payload,
        )

        if result.get("error"):
            raise RuntimeError(
                f"Browser fetch failed: {result['error']}"
            )

        if not result.get("ok"):
            status = result.get("status")
            text = result.get("text", "")

            if status == 403 and "turnstile required" in text.lower():
                print("⚠️ Turnstile detected, refreshing browser: try to verify.")
                self.driver.get("https://rivalsdata.com/player/448275725")
                self.set_captcha_window()
                time.sleep(3)
                self.set_tiny_window()
                
                result = self.driver.execute_async_script(
                            script,
                            url,
                            payload,
                        )

                if result.get("error"):
                            raise RuntimeError(
                                f"Browser fetch failed: {result['error']}"
                            )
                
                if not result.get("ok"):
                    status = result.get("status")
                    text = result.get("text", "")
        
                    if status == 403 and "turnstile required" in text.lower():
                        
        
                        return  None
        
                try:
                    return json.loads(result["text"])
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        "Response was not valid JSON.\n"
                        f"Content-Type: {result.get('contentType')}\n"
                        f"Body: {result.get('text', '')[:1000]}"
                    ) from exc

        try:
            return json.loads(result["text"])
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                "Response was not valid JSON.\n"
                f"Content-Type: {result.get('contentType')}\n"
                f"Body: {result.get('text', '')[:1000]}"
            ) from exc
            
    def fetch_get(self, url, timeout=10):
        self.driver.set_script_timeout(timeout)
    
        script = """
            const url = arguments[0];
            const done = arguments[arguments.length - 1];
    
            fetch(url, {
                method: "GET",
                credentials: "include",
                headers: {
                    "Accept": "application/json, text/plain, */*"
                }
            })
            .then(async response => {
                const text = await response.text();
    
                done({
                    ok: response.ok,
                    status: response.status,
                    statusText: response.statusText,
                    url: response.url,
                    contentType: response.headers.get("content-type"),
                    text: text
                });
            })
            .catch(error => {
                done({
                    ok: false,
                    status: 0,
                    error: String(error),
                    text: ""
                });
            });
        """
    
        result = self.driver.execute_async_script(script, url)
    
        if result.get("error"):
            raise RuntimeError(
                f"Browser fetch failed: {result['error']}"
            )
    
        if not result.get("ok"):
            # raise RuntimeError(
            #     f"HTTP {result.get('status')} "
            #     f"{result.get('statusText', '')}\\n"
            #     f"{result.get('text', '')[:1000]}"
            # )
            return {
    "errors": [
        {
            "code": "Collector::Private",
            "message": "Match history is private.",
            "data": {}
        }
    ]
}
    
        return json.loads(result["text"])

    def fetch_get_js(self, url, timeout=10):
            self.driver.set_script_timeout(timeout)
        
            script = """
                const url = arguments[0];
                const done = arguments[arguments.length - 1];
        
                fetch(url, {
                    method: "GET",
                    credentials: "include",
                    headers: {
                        "Accept": "application/json, text/plain, */*"
                    }
                })
                .then(async response => {
                    const text = await response.text();
        
                    done({
                        ok: response.ok,
                        status: response.status,
                        statusText: response.statusText,
                        url: response.url,
                        contentType: response.headers.get("content-type"),
                        text: text
                    });
                })
                .catch(error => {
                    done({
                        ok: false,
                        status: 0,
                        error: String(error),
                        text: ""
                    });
                });
            """
        
            result = self.driver.execute_async_script(script, url)
        
            if result.get("error"):
                raise RuntimeError(
                    f"Browser fetch failed: {result['error']}"
                )
        
            if not result.get("ok"):
                # raise RuntimeError(
                #     f"HTTP {result.get('status')} "
                #     f"{result.get('statusText', '')}\\n"
                #     f"{result.get('text', '')[:1000]}"
                # )
                return {
        "errors": [
            {
                "code": "Collector::Private",
                "message": "Match history is private.",
                "data": {}
            }
        ]
    }
        
            return result["text"]
        
    def fetch_post2(self, url, payload, timeout=10):
        self.driver.set_script_timeout(timeout)
    
        script = """
            const url = arguments[0];
            const payload = arguments[1];
            const done = arguments[arguments.length - 1];
    
            fetch(url, {
                method: "POST",
                mode: "cors",
                credentials: "include",
    
                headers: {
                    "Accept": "application/json",
                    "Content-Type": "application/json"
                },
    
                referrer: "https://rivalsdata.com/",
                referrerPolicy: "strict-origin-when-cross-origin",
    
                body: JSON.stringify(payload)
            })
            .then(async response => {
                const text = await response.text();
    
                done({
                    ok: response.ok,
                    status: response.status,
                    statusText: response.statusText,
                    url: response.url,
                    contentType: response.headers.get("content-type"),
                    text: text
                });
            })
            .catch(error => {
                done({
                    ok: false,
                    status: 0,
                    statusText: "",
                    error: String(error),
                    text: ""
                });
            });
        """
    
        result = self.driver.execute_async_script(
            script,
            url,
            payload
        )
    
        if result.get("error"):
            raise RuntimeError(
                f"Browser fetch failed: {result['error']}"
            )
    
        if not result.get("ok"):
            raise RuntimeError(
                f"HTTP {result.get('status')} "
                f"{result.get('statusText', '')}\n"
                f"{result.get('text', '')[:1000]}"
            )
    
        try:
            return json.loads(result["text"])
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Response was not valid JSON:\n"
                f"{result.get('text', '')[:1000]}"
            ) from exc




def build_rivalsdata_url_payload(kind="player", mid="null", uid=config.USER_UID, season=config.season, name=None):
    if "player" in kind.lower():
        return "https://api.rivalsdata.com/player", { "uid": int(uid) }
    elif "live2" in kind.lower():
        return "https://api.rivalsdata.com/live", {"uid": int(uid)}
    elif "live" in kind.lower():
        return "https://api.rivalsdata.com/live", {"match_id": mid, "uid": int(uid)}

    elif "match_full" in kind.lower():
        return "https://api.rivalsdata.com/match", {"match_id": str(mid)}
    elif "cached_match_history" in kind.lower():
        if uid is None:
            return None, None
        return "https://api.rivalsdata.com/player/matches/cached", {"uid": int(uid), "cursor":None,"season": int(season), "mode": 2}

    elif "match_history" in kind.lower():
            if uid is None:
                return None, None
            return "https://api.rivalsdata.com/player/matches", {"uid": int(uid), "cursor":None,"season": int(season), "mode": 2}
    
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
        
    
    

# def build_tracker_url(ign=None, kind="matches",season = config.season, mid=None):
    
    
    
        
#     if "matches" in kind.lower():
#         if ign is None:
#             return False
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/matches/ign/{ign}?mode=competitive&season={season}"
        
#     elif "overview" in kind.lower():
#         if ign is None:
#             return False
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/profile/ign/{ign}/segments/career?mode=competitive"
        
#     elif "profile" in kind.lower():
#         if ign is None:
#             return False
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/profile/ign/{ign}/segments/career?mode=competitive&season={season}"
        
#     elif "summary" in kind.lower():
#         if ign is None:
#             return False
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/profile/ign/{ign}/summary"
    
#     elif "detailedmatch" in kind.lower():
#         if mid is None:
#             return None
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/matches/{mid}"
#     elif "live" in kind.lower():
#         if ign is None:
#             return None
#         return f"https://api.tracker.gg/api/v2/marvel-rivals/standard/matches/ign/{ign}/live?"
#     elif "metadata" in kind.lower():
#         return f"https://api.tracker.gg/api/v1/marvel-rivals/metadata/type/hero"
#     else:
#         return None
        
        
def safe_ign(name):
    ign = (name or "").strip()

    # IMPORTANT: Encode the path segment
    ign_enc = quote(ign, safe="")
    return ign_enc
    
from RDMO import Match, MatchHistory, Player
from typing import List

def parsePlayer(j: dict = None):
    status = j.get("status")
        
    if status is None:
        return False
    
    elif "battle_id" in status:
        mid = status.get("battle_id", False)
        return mid
    elif "state" in status:
        state = status.get("state", 0)
        if state == 6:
            return True
    return False

def BROWSER_check_init():
    global BROWSER

    bGetSite = BROWSER is None or BROWSER.driver is None

    if bGetSite:
        BROWSER = Browser()

    return BROWSER, bGetSite

def getRivalsDataHeroesData(player: Player, browser: Browser | None = None):
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        time.sleep(0.15)
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()

    
    
    if player.Uid == "Unknown" or player.Uid == "None" or not player.Uid:
        print(f"❌ RivalsData heroes fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid UID.")
        return None
    #b.set_captcha_window()
    #b.driver.get(f"https://rivalsdata.com/player/{player.Uid}")

    
    url, pay = build_rivalsdata_url_payload(kind="heroes", uid=int(player.Uid))
    if url is None or pay is None:
        print(f"❌ RivalsData heroes fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return data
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
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        time.sleep(0.15)
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    url, pay = build_rivalsdata_url_payload(kind="getuid", name=player)
    if url is None or pay is None:
        print(f"❌ RivalsData UID fetch failed for player '{player}' - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return parse_autocomplete_response(data)
    except Exception as e:
        print(e)
        return None
    
    
    
    #b.set_captcha_window()
    #b.driver.get(f"https://rivalsdata.com/player/{player.Uid}")

    
    url, pay = build_rivalsdata_url_payload(kind="heroes", uid=int(player.Uid))
    if url is None or pay is None:
        print(f"❌ RivalsData heroes fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return data
    except Exception as e:
        print(e)
        return None

def getRivalsDataMatchHistory(player: Player):
    
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        time.sleep(0.15)
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    if player.Uid == "Unknown" or player.Uid == "None" or not player.Uid:
        print(f"❌ RivalsData match history fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid UID.")
        return None
    #b.set_captcha_window()
    #b.driver.get(f"https://rivalsdata.com/player/{player.Uid}")

    
    url, pay = build_rivalsdata_url_payload(kind="match_history", uid=int(player.Uid))
    if url is None or pay is None:
        print(f"❌ RivalsData match history fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return data
    except Exception as e:
        print(e)
        return None
    
# def getGGHeroesMetadata():
#     b, bGetSite = BROWSER_check_init()
#     driver = b.driver
    
#     url = build_tracker_url(kind="metadata")
#     if url is None:
#         print(f"❌ Tracker.gg heroes metadata fetch failed - Invalid URL.")
#         return None
#     try:
#         data = b.fetch_get(url)
#         return data
#     except Exception as e:
#         print(e)
#         return None
def getRivalsDataProficiency(uid):
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    url, pay = build_rivalsdata_url_payload(kind="proficiency", uid=uid)
    if url is None or pay is None:
        print(f"❌ RivalsData proficiency fetch failed for UID: {uid} - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return data
    except Exception as e:
        print(e)
        return None
    
def getRivalsDataTeammates(player: Player, season=config.season):
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        #print("getting teammate")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()

    url, pay = build_rivalsdata_url_payload(kind="teammates", uid=player.Uid, season=season)
    if url is None or pay is None:
        print(f"❌ RivalsData teammates fetch failed for player '{player.Name}' (UID: {player.Uid}) - Invalid URL or payload.")
        return None
    try:
        data = b.fetch_post(url, pay)
        return data
    except Exception as e:
        print(e)
        return None

    
def getLive():
    # ----------------------------
    # Browser setup
    # ----------------------------
    #kill_selenium_chrome()
    # brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"
    # chrome_path = r"C:\Program Files\Google\Chrome\Application"



    # # ---- BRAVE BROWSER DETECTION ----

    # if os.path.exists(brave_path):
    #     bBraveBrowser = True
    #     data_dir = config.brave_data_dir
    #     browser_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    #     kill_brave_selenium_instances()
    #     brave_major = get_installed_brave_major_version(default=147)


    # Added only because the requested source excerpt ends here.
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
    
    
    
    url, pay= build_rivalsdata_url_payload(kind="player")
    
    attempt = 1
    print(f" \033[1;36m⭳\033[0m Fetching live match for \033[1;33m{config.USER_NAME}\033[0m")
    for attempt in range(1, 11):
        try:
            url, pay = build_rivalsdata_url_payload(kind="live2")
            data = b.fetch_post(url, pay)

            if data and "error" not in data:
                msg = f"Attempt {attempt}/10 succeeded"
                print(f"\r✅ Live match data fetched for {config.USER_NAME} from RivalsData.".ljust(120))
                return data, None
            elif data and "error" in data:
                msg = f"{data['error']}"
                msg = f"Attempt {attempt}/10 failed: '{msg}'"

            else:
                msg = f"Attempt {attempt}/10 failed: Invalid response"

        except Exception as e:
            import traceback
            traceback.print_exc()

            msg = f"Attempt {attempt}/10 failed: {type(e).__name__}: {e}"

            if "load" in str(e).lower():
                msg += " [Loading Trigger]"

        print(f"\r{msg}".ljust(120), end="", flush=True)

        if attempt < 10:
            time.sleep(3)

    print("\rMax attempts reached. Exiting.".ljust(120))
    return None, None

# def getLiveGG():
#     # ----------------------------
#     # Browser setup
#     # ----------------------------
#     #kill_selenium_chrome()
#     # brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"
#     # chrome_path = r"C:\Program Files\Google\Chrome\Application"



#     # # ---- BRAVE BROWSER DETECTION ----

#     # if os.path.exists(brave_path):
#     #     bBraveBrowser = True
#     #     data_dir = config.brave_data_dir
#     #     browser_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
#     #     kill_brave_selenium_instances()
#     #     brave_major = get_installed_brave_major_version(default=147)


#     # Added only because the requested source excerpt ends here.
#     global BROWSER
#     if BROWSER is None:
        
#         BROWSER = Browser()

#     elif BROWSER.driver is None:
#         BROWSER = Browser()
#     else:
#         #BROWSER.kill_all()
#         print()
        
#     b = BROWSER
#     driver = b.driver
#     driver.get("https://tracker.gg/")
#     if driver.title == "Just a moment...":
#         b.set_captcha_window()
#         b.wait_for_captcha()
#         b.set_tiny_window()
    
    
#     url = build_tracker_url(ign=config.USER_NAME, kind="live")
    
    
#     attempt = 1

#     while True:    
#         try:
#             print(f"Attempt {attempt} to fetch live match data for {config.USER_NAME} from RivalsData...")
#             data = b.fetch_get(url)
#             if data:
#                 print(f"✅ Live match data fetched for {config.USER_NAME} from RivalsData.")
#                 break
#             attempt += 1
#             if attempt > 5:
#                 print("Max attempts reached. Exiting.")
#                 return None, None
        
#         except Exception as e:
#             print(f"Attempt {attempt} failed: {e}")
#             time.sleep(3)
#             attempt += 1
#             if "load" in str(e).lower():
#                 print("Loading Trigger")
#             if attempt > 5:
#                 print("Max attempts reached. Exiting.")
#                 return None, None
    
#     return data, None
#     while True:
#         try:
#             print(f"Step 1: Attempt {attempt} to find live match for {config.USER_NAME} from RivalsData...")
#             data = b.fetch_post(url, pay)
            
#             m = parsePlayer(data)
#             if m:
#                 print(f"✅ Step 1: Live match found for {config.USER_NAME} from RivalsData: In Battle = {m}")
#                 break
#             time.sleep(3)
#             attempt += 1
#             if attempt > 5:
#                 print("Step 1: Max attempts reached. Exiting.")
#                 return None, None
#         except Exception as e:
#             print(f"Step 1: Attempt {attempt} failed: {e}")
#             time.sleep(3)
#             attempt += 1
#             if attempt > 5:
#                 print("Step 1: Max attempts reached. Exiting.")
#                 return None, None
                       
    

#     attempt = 1
#     while True:    
#         try:
#             print(f"Step 2: Attempt {attempt} to fetch live match data for {config.USER_NAME} from RivalsData...")
#             url, pay = build_rivalsdata_url_payload(kind="live2", mid=m)
#             data = b.fetch_post(url, pay)
#             if data:
#                 print(f"✅ Step 2: Live match data fetched for {config.USER_NAME} from RivalsData.")
#                 break
#             attempt += 1
        
#         except Exception as e:
#             print(f"Step 2: Attempt {attempt} failed: {e}")
#             time.sleep(2)
#             attempt += 1
#             if attempt > 5:
#                 print("Step 2: Max attempts reached. Exiting.")
#                 return None, None
    
#     return data, m

# def fetch_tracker_api(browser: Browser | None, ign: str, kind: str, season: int | None = None, mid: str | None = None):
#     """Fetch Tracker.gg data and always return: (data, status, message).

#     status is one of: "Success", "Private", "Error".
#     """
#     if browser is None:
#         return None, "Error", "Browser is not initialized"

#     season = config.season if season is None else season
#     url = build_tracker_url(ign=ign, kind=kind, season=season, mid=mid)

#     if not url:
#         return None, "Error", f"Could not build Tracker.gg URL for kind '{kind}'"

#     try:
#         data = browser.fetch_get(url)
#     except Exception as e:
#         return None, "Error", f"{type(e).__name__}: {e}"

#     status, message = check_gg_response(data=data, kind=kind)

#     if status == "Success":
#         return data, status, message

#     return None, status, message


# def fetch_and_add_tracker(player: Player, browser: Browser, ign: str, kind: str,
#                           season: int | None = None, label: str | None = None, mid: str | None = None):
#     """Fetch one Tracker.gg endpoint and add it to player only on success."""
#     data, status, message = fetch_tracker_api(
#         browser=browser,
#         ign=ign,
#         kind=kind,
#         season=season,
#         mid=mid
#     )

#     label = label or kind.replace("_", " ").title()

#     if status == "Success":
#         #if kind == "matches":
#             #path = os.path.join(config.FullDebug_dir, f"{player.Name}_{kind}.json")
#             #helpers.save_json(path=path, data=data)
#         add_method = getattr(player, f"add_{kind}", None)
#         if not callable(add_method):
#             print(f"\t❌ \033[1m{label}\033[0m has no player.add_{kind}() method.")
#             return "Error"
#         add_method(data)
            

#         print(f"\t✅ \033[1m{label}\033[0m fetched successfully.")
        
#         return "Success"

#     if status == "Private":
#         print(f"\t❌ \033[1m{label}\033[0m is private or not available.")
#         return "Private"

#     print(f"\t❌ \033[1m{label}\033[0m fetch error: {message}")
#     return "Error"


# def check_gg_response(data: dict | None, kind: str):
#     """Validate Tracker.gg response and return (status, message)."""
#     if not isinstance(data, dict):
#         return "Error", f"Response is not a dict for kind '{kind}'"

#     errors = data.get("errors")
#     if errors:
#         error = errors[0] if isinstance(errors, list) and errors else errors

#         if isinstance(error, dict):
#             code = str(error.get("code", "Error"))
#             message = str(error.get("message", "Unknown API error"))
#         else:
#             code = "Error"
#             message = str(error)

#         if "private" in code.lower() or "private" in message.lower():
#             return "Private", f"{code}: {message}"

#         return "Error", f"{code}: {message}"

#     payload = data.get("data")
#     if payload is None:
#         return "Error", f"Response has no 'data' for kind '{kind}'"

#     if kind == "matches":
#         if not isinstance(payload, dict):
#             return "Error", "Matches response 'data' is not a dict"

#         matches = payload.get("matches")
#         if not isinstance(matches, list):
#             return "Error", "Matches response has no valid 'matches' list"
#         if not matches:
#             return "Error", "Matches list is empty"

#         return "Success", f"{len(matches)} matches"

#     if kind == "summary":
#         if not isinstance(payload, dict):
#             return "Error", "Summary response 'data' is not a dict"

#         current_season = (payload.get("metadata") or {}).get("currentSeason")
#         if current_season is None:
#             return "Error", "Summary response has no currentSeason"

#         return "Success", f"Current season = {current_season}"

#     if kind in ("profile", "overview"):
#         if isinstance(payload, dict):
#             segments = payload.get("segments")
#             if not isinstance(segments, list):
#                 return "Error", f"{kind.title()} response has no valid 'segments' list"
#         elif isinstance(payload, list):
#             segments = payload
#         else:
#             return "Error", f"Unexpected {kind} data type: {type(payload).__name__}"

#         if not segments:
#             return "Error", f"{kind.title()} segments list is empty"

#         return "Success", f"{len(segments)} segments"

#     return "Success", "Valid response"


def check_isPrivate(d):
    e = d.get("errors", None)
    if e:
        return False
    else:
        return True
    
# def parseCurrentSeason(d):
#     data = d.get("data", None)
#     if data:
#         current_season = data.get("currentSeasonInfo", None)
#         if current_season:
#             if "name" in current_season:
#                 st = current_season.get("name", None)
#                 match = re.search(r'S(\d+(?:\.\d+)?)', st)

#                 if match:
#                     season = float(match.group(1))
#                      # "9.5"
#                     return season, int(season*2)
                
def doDebug(player: Player, ign: str):
    path = os.path.join(config.script_dir, "debug", "_LiveDebug")

    profile = os.path.join(path, f"{ign}_profile.json")
    matches = os.path.join(path, f"{ign}_matches.json")
    if os.path.exists(profile):
        with open(profile, "r", encoding="utf-8") as f:
            data = json.load(f)
            player.add_profile(data)
    if os.path.exists(matches):
        with open(matches, "r", encoding="utf-8") as f:
            data = json.load(f)
            player.add_matches(data)

def getFullMatchRivalsData(mid):
    global BROWSER
    if BROWSER is None:
        BROWSER = Browser()
        b = BROWSER
        driver = b.driver
        driver.get("https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    elif BROWSER.driver is None:
        BROWSER = Browser()
        b = BROWSER
        driver = b.driver
        driver.get("https://rivalsdata.com")
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()
    b = BROWSER
    url, pay = build_rivalsdata_url_payload(mid=mid, kind="match_full")
    data = b.fetch_post(url, pay)
    if data and "error" not in data:
        return data
        
    else:
        return None
    
        


    #url = build_tracker_url(mid=mid, kind="detailedmatch")
    #data = b.fetch_get(url)
    return status

# def getFullMatchGG(obj, mid):
#     global BROWSER
#     if BROWSER is None:
#         BROWSER = Browser()
#     elif BROWSER.driver is None:
#         BROWSER = Browser()
#     else:
#         #BROWSER.kill_all()
#         print()
        
#     b = BROWSER
#     driver = b.driver
#     driver.get("https://tracker.gg/")
#     if driver.title == "Just a moment...":
#         b.set_captcha_window()
#         b.wait_for_captcha()
#         b.set_tiny_window()
#     status = fetch_and_add_tracker(player=obj, browser=b, ign=None, kind="detailedmatch", mid=mid)
#     #url = build_tracker_url(mid=mid, kind="detailedmatch")
#     #data = b.fetch_get(url)
#     return status

def getRivalsDataFull(match: Match | list):
    def parseJSSeason2(js):
        import chompjs

        match = re.search(r"\bvar\s+e\s*=\s*(?=\{)", js)

        if not match:
            raise ValueError("Could not find 'var e = {' in the JS file")

        return chompjs.parse_js_object(js[match.end():])


    def saveLatestSeasonData2(d):
        path = os.path.join(config.local_marvel_tracker_path, "season.json")
        helpers.save_json(path=path, data=d)


    def fetchLatestSeasonData2():
        try:
            js = b.fetch_get_js(
                "https://rivalsdata.com/assets/ranks-BiAAcu_R.js"
            )
        

            if js is None or "error" in js:
                return None

            data = parseJSSeason(js)
            

            saveLatestSeasonData(data)

            print("❗❗ Fetched and saved latest season data.")

            return data
        except Exception as e:
            print(f"Error fetching latest season data: {e}")
            return None


    def parseSeasonJSON2(data):
        import time

        now = time.time()
        next_id = None

        for season in reversed(data["seasons"]):
            starts_at = season.get("starts_at")
            ends_at = season.get("ends_at")
            name = season.get("name")

            if starts_at is None:
                continue

            # Season hasn't started yet
            if now < starts_at:
                next_id = season["id"]
                continue

            # Season already ended
            if ends_at is not None and now >= ends_at:
                return season["id"] + 1, None

            # Current season found, validate its name
            valid = bool(name and name.strip().lower() != "null")

            return season["id"], valid

        # No current or previous season found
        return next_id, None


    def handleCurrentSeason2():
        path = os.path.join(
            config.local_marvel_tracker_path,
            "season.json"
        )

        data = None
        season = None
        status = None
        # Attempt local cache first
        if os.path.exists(path):
            try:
                data = helpers.load_json(path=path)
            except (OSError, ValueError, TypeError):
                print("⚠️ Invalid local season data. Refreshing.")

        # Validate cached data
        if data is not None:
            try:
                season, status = parseSeasonJSON(data)

                if season is not None:
                    season2 = season
                else:
                    print("⚠️ No valid current season found in local data. Refetching")
                    data = fetchLatestSeasonData()
                    if data is not None:
                        season, status = parseSeasonJSON(data)

            except (KeyError, TypeError, ValueError):
                print("⚠️ Local season metadata invalid.")

        # Fetch latest data
        data = fetchLatestSeasonData(
        )
        if data is None:
            return None
        # Recalculate using refreshed data
        season, status = parseSeasonJSON(data)

        if season is None:
            raise RuntimeError(
                "Unable to determine current season "
                "from updated RivalsData metadata."
            )
        if int(season) > int(season2):
            return int(season)
        
        return int(season2)
        
    def parseJSSeason(js):
        import re
        import chompjs

        match = re.search(r"\bvar\s+e\s*=\s*(?=\{)", js)

        if not match:
            raise ValueError("Could not find 'var e = {' in the JS file")

        return chompjs.parse_js_object(js[match.end():])


    def saveLatestSeasonData(d):
        path = os.path.join(
            config.local_marvel_tracker_path,
            "season.json"
        )

        helpers.save_json(path=path, data=d)


    def fetchLatestSeasonData():
        # Fetch and parse only. Do not save anything yet.
        js = b.fetch_get_js(
            "https://rivalsdata.com/assets/ranks-BiAAcu_R.js"
        )

        if not isinstance(js, str) or not js.strip():
            raise ValueError("Invalid or empty JS response.")

        return parseJSSeason(js)


    def parseSeasonJSON(data):
        import time

        now = time.time()
        next_id = None

        for season in reversed(data["seasons"]):
            starts_at = season.get("starts_at")
            ends_at = season.get("ends_at")
            name = season.get("name")

            if starts_at is None:
                continue

            # Season hasn't started yet
            if now < starts_at:
                next_id = season["id"]
                continue

            # Season already ended
            if ends_at is not None and now >= ends_at:
                return season["id"] + 1, None

            # Current season found
            valid = bool(name and name.strip().lower() != "null")

            return season["id"], valid

        return next_id, None


    def handleCurrentSeason():
        path = os.path.join(
            config.local_marvel_tracker_path,
            "season.json"
        )

        local_season = None
        local_status = None

        # Attempt to load and parse local cache
        if os.path.exists(path):
            try:
                data = helpers.load_json(path=path)
                local_season, local_status = parseSeasonJSON(data)

                if local_season is not None:
                    local_season = int(local_season)

            except Exception as e:
                print(f"⚠️ Invalid local season data: {e}")

                local_season = None
                local_status = None

        # Local season is fully valid; no refresh necessary
        if local_season is not None and local_status is True:
            return local_season

        # Preserve the local ID, otherwise use config.season
        fallback_season = (
            local_season
            if local_season is not None
            else config.season
        )

        # Local metadata missing or incomplete
        try:
            print("⚠️ Refreshing season metadata...")

            new_data = fetchLatestSeasonData()

            new_season, new_status = parseSeasonJSON(new_data)

            if new_season is None:
                raise ValueError("No current season found in fetched data.")

            if new_status is not True:
                raise ValueError("Fetched season metadata is incomplete.")

            new_season = int(new_season)

            # Only save after successful parsing and validation
            saveLatestSeasonData(new_data)

            print("❗❗ Fetched and saved latest season data.")

            return new_season

        except Exception as e:
            print(
                "\033[1;31m"
                f"\nERROR: Unable to update season metadata.\n"
                f"Reason: {e}\n"
                f"CHECK NEW SEASON DATA MANUALLY!\n"
                f"Falling back to season ID: {fallback_season}\n"
                "\033[0m"
            )

            return int(fallback_season)
    
    global BROWSER
        
    
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        time.sleep(0.05)
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()

    #time.sleep(2.5)
    players = match.players

    season_api = handleCurrentSeason()

    
    

    if season_api > config.season:
        print(f"Rivalsdata.com has a newer season ({season_api}) than the configured season ({config.season}). Updating config.season to {season_api}.")
        config.season = season_api
        config.save_season(season_api)
    else:
        
        players = match.players

    for player in players:
        icon = '❌'
        
        if "*" in player.Name:
            #player.bPrivate = True
            player.bHeroes = False
            player.bProfile = False
            player.bMatchHistory = False
            player.bPrivate = True
            continue
        #url, pay = build_rivalsdata_url_payload(kind="player", uid=player.Uid)
        #profile_data = b.fetch_post(url, pay)


        url, pay= build_rivalsdata_url_payload(kind="player", uid=player.Uid)
        profile_data = b.fetch_post(url, pay)
        if profile_data and "error" not in profile_data:
            player.add_RivalsData_profile(profile_data)

        #match_history_string = "match_history" if player.bRivalsMatchHistoryVisible else "cached_match_history"
        match_history_string = "cached_match_history"
        #print(f"\tFetching Rivals Data for {player.Name} with match history type: {match_history_string}")

        url, pay = build_rivalsdata_url_payload(kind="heroes", uid=player.Uid, season=player.SeasonAPI if player.SeasonAPI else config.season)
        heroes_data = b.fetch_post(url, pay)
        if heroes_data and "error" not in heroes_data:
            player.add_RivalsData_heroes(heroes_data)
            player.bRivalsHeroes = True
            player.bHeroes = True

            icon = '✅'
        print(f"\t{icon} \033[1m Rivals Data Heroes\033[0m fetched successfully for {player.Name} for Season {player.SeasonAPI if player.SeasonAPI else config.season}.")
        #   player.add_RivalsData_heroes(heroes_data)
        icon = '❌'
        url, pay = build_rivalsdata_url_payload(kind=match_history_string, uid=player.Uid, season=config.season)
        match_history_data = b.fetch_post(url, pay)
        
        if match_history_data and "error" not in match_history_data:
            player.add_RivalsData_MatchHistory(match_history_data)
            player.bMatchHistory = True
            icon = '✅'
        print(f"\t{icon} \033[1m Rivals Data Match History\033[0m fetched successfully for {player.Name}.")


        
        

def getRivalsDataHeroes(match: Match | list):
    b, bGetSite = BROWSER_check_init()
    driver = b.driver
    if bGetSite:
        driver.get(f"https://rivalsdata.com")
        time.sleep(0.15)
        if driver.title == "Just a moment...":
            b.set_captcha_window()
            b.wait_for_captcha()
            b.set_tiny_window()

    players = match.players
    for player in players:
        if player.Uid is None:
            continue
        data = getRivalsDataHeroesData(player, browser=b)
        if data:
            player.add_RivalsData_heroes(data)
            print(f"\t✅ \033[1m Rivals Data Heroes\033[0m fetched successfully for {player.Name}.")

        data = getRivalsDataMatchHistory(player, browser=b)
        if data:
            player.add_RivalsData_MatchHistory(data)
            print(f"\t✅ \033[1m Rivals Data Match History\033[0m fetched successfully for {player.Name}.")




        
        
# def getTrackerGG(match: Match | list, bDebug: bool = False, bFetchGGDebug: bool = False):
#     # ----------------------------
#     # Browser setup
#     # ----------------------------
#     #kill_selenium_chrome()
#     # brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application"
#     # chrome_path = r"C:\Program Files\Google\Chrome\Application"



#     # # ---- BRAVE BROWSER DETECTION ----

#     # if os.path.exists(brave_path):
#     #     bBraveBrowser = True
#     #     data_dir = config.brave_data_dir
#     #     browser_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
#     #     kill_brave_selenium_instances()
#     #     brave_major = get_installed_brave_major_version(default=147)
#     #{"errors":[{"code":"CollectorResultStatus::Private","message":"The stat collector returned the following status code: Private","data":{}}]}
    
    


#     # Added only because the requested source excerpt ends here.

#     global BROWSER
    
#     if not bDebug or bFetchGGDebug:
#         if BROWSER is None:
#             BROWSER = Browser()
#         elif BROWSER.driver is None:
#             BROWSER = Browser()
#         else:
#             #BROWSER.kill_all()
#             print()
        
#         b = BROWSER
#         driver = b.driver
#         driver.get("https://tracker.gg/")
#         if driver.title == "Just a moment...":
#             b.set_captcha_window()
#             b.wait_for_captcha()
#             b.set_tiny_window()
#         players = match.players

#         data = b.fetch_get("https://api.tracker.gg/api/v2/marvel-rivals/standard/homepage?v=5")
#         current_season, season_api = parseCurrentSeason(data)

#         if season_api > config.season:
#             print(f"Tracker.gg has a newer season ({season_api}) than the configured season ({config.season}). Updating config.season to {season_api}.")
#             config.save_season(season_api)
#     else:
#         b = None
#         players = match.players

#     for player in players:
#         if "*" in player.Name:
#             #player.bPrivate = True
#             player.bHeroes = False
#             player.bProfile = False
#             player.bMatchHistory = False
#             player.bPrivate = True
#             continue

        
        
#         ign = safe_ign(player.Name)
#         # if bFullDebug:
#         #     path = os.path.join(config.FullDebug_dir, f"players.txt")
#         #     helpers.save_list(path=path, items=players)

        
#         if bDebug:
#             if bFetchGGDebug:
#                 pass
#             else:
#                 doDebug(player, ign)
#                 continue
#         print(f"🔍 \033[1m - {player.Name}\033[0m")
#         #fetch_and_add_tracker(player, b, ign, "summary")

#         profile_status = fetch_and_add_tracker(player, b, ign, "profile",season=config.season - 1)

#         if profile_status == "Success":
#             matches_played = player.seasonal_overview.matches_played
#             player.bProfile = True
#             # if matches_played and matches_played < 50:
#             #     status = fetch_and_add_tracker(
#             #         player,
#             #         b,
#             #         ign,
#             #         "profile",
#             #         season=config.season - 1,
#             #         label="Previous Season Profile",
#             #     )
#         elif profile_status == "Error":
#             # If the current-season profile fails, try the previous season once.
#             status = fetch_and_add_tracker(
#                 player,
#                 b,
#                 ign,
#                 "profile",
#                 season=config.season - 2,
#                 label="Previous Season Profile",
#             )
#             player.bProfile = True if status == "Success" else False

#         elif profile_status == "Private":
#             player.bPrivate = True

#         status = fetch_and_add_tracker(
#             player,
#             b,
#             ign,
#             "matches",
#             label="Match History",
#         )
#         player.bMatchHistory = True if status == "Success" else False

#         # time_pl = 0
#         # time_pl2 = 0
#         # for hero in player.Heroes:
#         #     obj = player.Heroes.get(hero, None)
#         #     if obj:
#         #         time_pl += obj.Stats.time_played / 60
#         #         time_pl2 += obj.RivalsDataStats.time_played if obj.bRivalsHeroes else 0
#         #         time_per = obj.Stats.time_played/ 60 / obj.Stats.matches_played if obj.Stats.matches_played > 0 else 0
#         #         time_per2 = obj.RivalsDataStats.time_played / obj.RivalsDataStats.matches_played if obj.RivalsDataStats.matches_played > 0 else 0
#         #         print(f"\t⏱️ {obj.Name}: {obj.Stats.time_played / 60} minutes played ({time_per:.2f} minutes per match) - Matches Played: {obj.Stats.matches_played}")
#         #         print(f"\t⏱️ {obj.Name}: {obj.RivalsDataStats.time_played} minutes played ({time_per2:.2f} minutes per match) - Matches Played: {obj.RivalsDataStats.matches_played}")
        
#         # print(f"\t⏱️ Total Time Played ALL HEROES: {time_pl}")
#         # print(f"\t⏱️ Total Time Played ALL HEROES: {player.seasonal_overview.time_played} minutes")
#         # print(f"\t⏱️ Total Time Played RivalsData: {time_pl2} minutes")
#         # if (
#         #         isinstance(player.Heroes, dict)
#         #         and all(
#         #             hasattr(hero, "Stats")
#         #             and hasattr(hero.Stats, "matches_played")
#         #             and hero.Stats.matches_played is not None
#         #             for hero in player.Heroes.values()
#         #         )
#         #     ):
#         #         player.Heroes = dict(
#         #             sorted(
#         #                 player.Heroes.items(),
#         #                 key=lambda item: item[1].Stats.matches_played,
#         #                 reverse=True
#         #             )
#         #         )


#         # url = build_tracker_url(ign=ign, kind="matches")
#         # try:
#         #     data = b.fetch_get(url)
#         #     bSuccess = check_isPrivate(data)
#         #     print(f"\t✅ \033[1m Match History\033[0m fetched successfully.") if bSuccess else print(f"\t❌ \033[1m Match History\033[0m is private or not available.")
#         #     if bSuccess:
#         #         if bDebug:
#         #             helpers.save_json(path=os.path.join(config.script_dir, "debug", "_LiveDebug", f"{ign}_matches.json"), data=data)
#         #         player.add_matches(data)
        
#         #     url = build_tracker_url(ign=ign, kind="profile")
        
#         #     data = b.fetch_get(url)
#         #     bSuccess = check_isPrivate(data)
#         #     print(f"\t✅ \033[1m Profile\033[0m fetched successfully.\n") if bSuccess else print(f"\t❌ \033[1m Profile\033[0m is private or not available.\n")
#         #     player.bPrivate = not bSuccess
#         #     if bSuccess:
#         #         if bDebug:
#         #             helpers.save_json(path=os.path.join(config.script_dir, "debug", "_LiveDebug", f"{ign}_profile.json"), data=data)
#         #         player.add_profile(data)

#         #     if player.seasonal_overview.matches_played and player.seasonal_overview.matches_played < 40:
#         #         url = build_tracker_url(ign=ign, kind="profile", season=config.season-1)
#         #         data = b.fetch_get(url)
#         #         bSuccess = check_isPrivate(data)
            
#         #         if bSuccess:
#         #             player.add_profile(data)
#         #             print(f"\t✅ \033[1m Previous Season Profile\033[0m fetched successfully.\n")
#         #     player.Heroes = dict(
#         #         sorted(
#         #             player.Heroes.items(),
#         #             key=lambda item: item[1].Stats.matches_played,
#         #             reverse=True
#         #         )
#         #     )
#         # except Exception as e:
#         #     print(e)
#     if not bDebug:
#         return
#         b.kill_all()
#         b.close()
# def main():
#         # Example usage
#     bDebug = True
#     live_data = config.livedebug if bDebug else getLive()
#     from RDMO import Match
#     match = Match(live_data)
#     #getTrackerGG(match)
#     print()
#     MATCH_PLAYERS = []
#     for p in match.players:
#         if "*" in p.Name:
#             #print(f"Skipping {p.Name}: Private Account")
#             continue
#         MATCH_PLAYERS.append(p)
#     return MATCH_PLAYERS
# if __name__ == "__main__":
#     # Example usage
#     bDebug = True
#     live_data = config.livedebug if bDebug else getLive()
#     from RDMO import Match
#     match = Match(live_data)
#     getTrackerGG(match, bDebug)
#     print()
#     MATCH_PLAYERS = []
#     for p in match.players:
#         if "*" in p.Name:
#             #print(f"Skipping {p.Name}: Private Account")
#             continue
#         MATCH_PLAYERS.append(p)

    
        
    
