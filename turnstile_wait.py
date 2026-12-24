"""
turnstile_wait.py — Intelligent Cloudflare Turnstile wait for rivalsdata.com

Usage:
    from turnstile_wait import wait_for_turnstile, is_turnstile_active

    # After any page load / navigation:
    result = wait_for_turnstile(driver, timeout=20)
    if result.passed:
        print(f"Turnstile cleared in {result.elapsed:.1f}s")
    else:
        print(f"Turnstile timed out after {result.elapsed:.1f}s")

Based on recon of rivalsdata.com (2026-12-23):
  - Sitekey: 0x4AAAAAAADnPIDROrmt1Wwj
  - Mode: invisible/managed challenge
  - Signals: window.turnstile global, cf-turnstile-response input,
    title "Just a moment...", challenges.cloudflare.com iframe
  - UC (undetected-chromedriver) auto-solves it; the wait is for the
    proof-of-work computation to finish (~2-10s typically)
"""

import time
import logging
from dataclasses import dataclass, field
from typing import Optional
from selenium.webdriver.remote.webdriver import WebDriver

log = logging.getLogger("turnstile_wait")

# Sitekey observed on rivalsdata.com
RIVALSDATA_SITEKEY = "0x4AAAAAAADnPIDROrmt1Wwj"


@dataclass
class TurnstileState:
    """Current state of the Turnstile widget."""
    turnstile_global: bool = False       # window.turnstile exists
    has_iframe: bool = False             # challenges.cloudflare.com iframe present
    has_response_input: bool = False     # cf-turnstile-response input exists
    response_token_len: int = 0          # length of the response token value
    is_challenge_page: bool = False      # title is "Just a moment..." or body has challenge text
    cf_elements: int = 0                 # DOM elements with cf- class/id
    page_title: str = ""
    page_url: str = ""

    @property
    def is_active(self) -> bool:
        """Turnstile is currently running (challenge in progress)."""
        return (
            self.turnstile_global
            or self.has_iframe
            or self.is_challenge_page
            or (self.has_response_input and self.response_token_len == 0)
        )

    @property
    def is_solved(self) -> bool:
        """Turnstile challenge has been solved."""
        return self.has_response_input and self.response_token_len > 20

    @property
    def is_clear(self) -> bool:
        """No Turnstile challenge present at all."""
        return not self.is_active and not self.is_solved


@dataclass
class WaitResult:
    passed: bool
    elapsed: float
    method: str  # how we determined it passed: "token", "content_loaded", "no_challenge", "timeout"
    polls: int = 0
    states: list = field(default_factory=list)


# Single JS call to gather all Turnstile signals at once (fast)
_CHECK_JS = """
var r = {};
r.turnstileGlobal = !!window.turnstile;
r.title = document.title || '';
r.url = location.href;
r.readyState = document.readyState;

// Challenge page detection
var bt = (document.body && document.body.innerText) ? document.body.innerText.substring(0, 300) : '';
var btl = bt.toLowerCase();
r.isChallengePage = r.title === 'Just a moment...' || btl.includes('verify you are human') || btl.includes('checking your browser');

// Turnstile iframe
var iframes = document.querySelectorAll('iframe[src*="turnstile"], iframe[src*="challenges.cloudflare"]');
r.hasIframe = iframes.length > 0;
r.iframeCount = iframes.length;

// Response input
var inp = document.querySelector('input[name="cf-turnstile-response"]');
r.hasResponseInput = !!inp;
r.responseTokenLen = inp ? (inp.value || '').length : 0;

// CF elements
r.cfElements = document.querySelectorAll('[class*="cf-"], [id*="cf-"]').length;

// Content check: does the page have real content (not just a challenge)?
var contentIndicators = document.querySelectorAll('nav, main, #app, #root, #__next, [class*="player"], [class*="stats"], [class*="hero"]');
r.hasContent = contentIndicators.length > 0;
var links = document.querySelectorAll('a[href]');
r.visibleLinks = 0;
links.forEach(function(a) { if (a.offsetParent !== null) r.visibleLinks++; });

return r;
"""


def check_turnstile(driver: WebDriver) -> TurnstileState:
    """Fast single-call check of Turnstile state."""
    try:
        r = driver.execute_script(_CHECK_JS)
    except Exception as e:
        log.debug(f"check_turnstile JS failed: {e}")
        return TurnstileState()

    return TurnstileState(
        turnstile_global=r.get("turnstileGlobal", False),
        has_iframe=r.get("hasIframe", False),
        has_response_input=r.get("hasResponseInput", False),
        response_token_len=r.get("responseTokenLen", 0),
        is_challenge_page=r.get("isChallengePage", False),
        cf_elements=r.get("cfElements", 0),
        page_title=r.get("title", ""),
        page_url=r.get("url", ""),
    )


def is_turnstile_active(driver: WebDriver) -> bool:
    """Quick check: is a Turnstile challenge currently in progress?"""
    return check_turnstile(driver).is_active


def wait_for_turnstile(
    driver: WebDriver,
    timeout: float = 20.0,
    poll_interval: float = 0.3,
    min_polls: int = 2,
) -> WaitResult:
    """
    Intelligently wait for Turnstile to either solve or confirm it's not present.

    Strategy:
    1. First check — if no Turnstile signals at all, return immediately (no challenge).
    2. If Turnstile is active, poll until:
       a. The cf-turnstile-response token is populated (solved), OR
       b. The challenge page indicators disappear AND real content loads, OR
       c. Timeout.
    3. Adaptive polling: starts fast (0.3s), slows down after 5s.

    Args:
        driver: Selenium WebDriver instance
        timeout: Max seconds to wait
        poll_interval: Initial polling interval in seconds
        min_polls: Minimum number of polls before accepting "no challenge" as an answer
                   (protects against checking before Turnstile JS has loaded)

    Returns:
        WaitResult with timing and method info
    """
    start = time.perf_counter()
    states = []
    poll_count = 0
    interval = poll_interval

    while True:
        poll_count += 1
        state = check_turnstile(driver)
        states.append(state)
        elapsed = time.perf_counter() - start

        log.debug(
            f"Poll {poll_count} ({elapsed:.1f}s): active={state.is_active} "
            f"solved={state.is_solved} clear={state.is_clear} "
            f"title='{state.page_title[:30]}' token_len={state.response_token_len}"
        )

        # ── Solved: response token populated ───────────────────
        if state.is_solved:
            result = WaitResult(passed=True, elapsed=elapsed, method="token", polls=poll_count, states=states)
            log.info(f"Turnstile SOLVED via token in {elapsed:.2f}s ({poll_count} polls)")
            return result

        # ── No challenge at all (after enough polls to be sure) ─
        if state.is_clear and poll_count >= min_polls:
            # Double-check: is this the real page, not a blank loading state?
            try:
                has_content = driver.execute_script(
                    "return document.querySelectorAll('a[href], button, nav, main, #app, #root, #__next').length > 3;"
                )
            except Exception:
                has_content = False

            if has_content:
                result = WaitResult(passed=True, elapsed=elapsed, method="no_challenge", polls=poll_count, states=states)
                log.info(f"No Turnstile challenge detected after {elapsed:.2f}s ({poll_count} polls)")
                return result

        # ── Challenge page disappeared (content loaded through) ─
        if poll_count > min_polls and not state.is_challenge_page and not state.has_iframe:
            # Previously was a challenge page, now it's not
            prev_was_challenge = any(s.is_challenge_page or s.has_iframe for s in states[:-1])
            if prev_was_challenge:
                result = WaitResult(passed=True, elapsed=elapsed, method="content_loaded", polls=poll_count, states=states)
                log.info(f"Turnstile challenge cleared (page loaded) in {elapsed:.2f}s ({poll_count} polls)")
                return result

        # ── Timeout ────────────────────────────────────────────
        if elapsed >= timeout:
            result = WaitResult(passed=False, elapsed=elapsed, method="timeout", polls=poll_count, states=states)
            log.warning(f"Turnstile wait TIMED OUT after {elapsed:.2f}s ({poll_count} polls)")
            return result

        # ── Adaptive interval: speed up early, slow down later ─
        if elapsed > 5.0:
            interval = min(1.0, poll_interval * 2)  # slow down after 5s
        elif elapsed > 10.0:
            interval = min(2.0, poll_interval * 3)  # even slower after 10s

        time.sleep(interval)


def wait_after_navigation(driver: WebDriver, timeout: float = 20.0) -> WaitResult:
    """
    Call this after every driver.get() or click-navigation on rivalsdata.com.
    Handles both "no challenge" (fast return) and "challenge present" (wait) cases.

    Typical timings observed:
    - No challenge: returns in ~0.6-1s (2 polls to confirm)
    - Challenge present: 2-10s for UC auto-solve
    - Worst case: 10-15s on slow connections
    """
    # Brief initial pause to let the page start loading
    time.sleep(0.5)
    return wait_for_turnstile(driver, timeout=timeout)


# ── Standalone test ────────────────────────────────────────────
if __name__ == "__main__":
    import undetected_chromedriver as uc

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s.%(msecs)03d [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    # Silence selenium internals
    logging.getLogger("selenium").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("undetected_chromedriver").setLevel(logging.WARNING)

    print("Launching browser...")
    options = uc.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    driver = uc.Chrome(options=options, version_main=156)

    test_urls = [
        "https://rivalsdata.com/",
        "https://rivalsdata.com/player/448275725",
        "https://rivalsdata.com/stats",
        "https://rivalsdata.com/leaderboard",
        "https://rivalsdata.com/player/448275725",
    ]

    print(f"\nTesting {len(test_urls)} URLs...\n")
    for url in test_urls:
        print(f"GET {url}")
        t0 = time.perf_counter()
        driver.get(url)
        load_time = time.perf_counter() - t0

        result = wait_after_navigation(driver, timeout=20)
        total = time.perf_counter() - t0

        print(f"  Page load: {load_time:.2f}s")
        print(f"  Turnstile: passed={result.passed}, method={result.method}, "
              f"elapsed={result.elapsed:.2f}s, polls={result.polls}")
        print(f"  Total: {total:.2f}s")
        print()

    input("Press Enter to close...")
    driver.quit()
