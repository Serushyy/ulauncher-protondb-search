"""Small, bounded Steam Store and ProtonDB lookups."""
from concurrent.futures import ThreadPoolExecutor, wait
from functools import lru_cache
import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

STORE = "https://store.steampowered.com/api/storesearch/"
PROTONDB = "https://www.protondb.com"
SUMMARIES = f"{PROTONDB}/api/v1/reports/summaries/"
MAX_RESULTS = 5
TIERS = {"platinum", "gold", "silver", "bronze", "borked", "native"}
RATING_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="protondb")


def read_json(url, timeout):
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Ulauncher-ProtonDB-Search/1.0",
    })
    with urlopen(request, timeout=timeout) as response:
        data = response.read(512 * 1024 + 1)
    if len(data) > 512 * 1024:
        raise ValueError("Response too large")
    value = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError("Unexpected JSON response")
    return value


def is_appid(value):
    return value.isascii() and value.isdecimal() and 0 < len(value) <= 10 and 0 < int(value) <= 4294967295


def search_steam(query, limit=MAX_RESULTS):
    url = STORE + "?" + urlencode({"term": query, "l": "english", "cc": "us"})
    data = read_json(url, timeout=4.0)
    items = data.get("items")
    if items is None and data.get("total") == 0:
        return []
    if not isinstance(items, list):
        raise ValueError("Steam returned no result list")
    matches = []
    seen = set()
    for item in items:
        if not isinstance(item, dict) or item.get("type", "app") != "app":
            continue
        appid, name = str(item.get("id", "")), item.get("name")
        if not is_appid(appid) or not isinstance(name, str) or not name.strip() or appid in seen:
            continue
        seen.add(appid)
        matches.append((appid, name.strip()))
        if len(matches) >= limit:
            break
    return matches


@lru_cache(maxsize=256)
def _get_tier(appid):
    try:
        tier = read_json(f"{SUMMARIES}{appid}.json", timeout=4.0).get("tier")
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    return tier.title() if isinstance(tier, str) and tier in TIERS else None


def lookup_tiers(appids, budget=4.0):
    jobs = {RATING_POOL.submit(_get_tier, appid): appid for appid in appids}
    done, pending = wait(jobs, timeout=budget)
    for job in pending:
        job.cancel()
    tiers = {}
    for job in done:
        try:
            if tier := job.result():
                tiers[jobs[job]] = tier
        except (OSError, ValueError):
            # Ratings are optional; a failure must never hide a Steam match.
            pass
    return tiers


def app_url(appid):
    return f"{PROTONDB}/app/{appid}"


def search_url(query):
    return f"{PROTONDB}/search?" + urlencode({"q": query})
