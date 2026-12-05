"""Export the follower or following list of public TikTok profiles to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python export_followers.py natgeo
    python export_followers.py natgeo nasa --followers 500 --following 100
    python export_followers.py https://www.tiktok.com/@natgeo --followers 0 --following 200

Writes one row per account (username, nickname, verified badge, private flag,
and that account's follower, following, video and like counts) and prints a
short audience summary per source profile: how many accounts are private,
verified, have never posted, or have almost no followers themselves.
"""
import argparse
import csv
import os
import statistics
import sys
from collections import defaultdict

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/tiktok-followers-scraper"
CSV_FIELDS = [
    "sourceProfile", "type", "uniqueId", "nickname", "verified", "privateAccount",
    "followerCount", "followingCount", "videoCount", "heartCount", "profileUrl",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def summarize(rows: list[dict]) -> None:
    """Audience summary per source profile and list type. Prints no usernames."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r.get("sourceProfile") or "", r.get("type") or "follower")].append(r)
    for (source, kind), group in sorted(groups.items()):
        n = len(group)
        pct = lambda k: 100 * k / n  # noqa: E731
        private = sum(1 for r in group if r.get("privateAccount"))
        verified = sum(1 for r in group if r.get("verified"))
        no_videos = sum(1 for r in group if not r.get("videoCount"))
        tiny = sum(1 for r in group if (r.get("followerCount") or 0) < 10)
        median = statistics.median(r.get("followerCount") or 0 for r in group)
        label = f"@{source}" if source else "(source profile not in rows)"
        print(f"{label} {kind} list: {n} accounts")
        print(f"  private:                   {private:5}  ({pct(private):.0f}%)")
        print(f"  verified:                  {verified:5}  ({pct(verified):.0f}%)")
        print(f"  never posted a video:      {no_videos:5}  ({pct(no_videos):.0f}%)")
        print(f"  fewer than 10 followers:   {tiny:5}  ({pct(tiny):.0f}%)")
        print(f"  median followers of these accounts: {median:g}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("profiles", nargs="+", help="TikTok usernames, @handles or profile URLs")
    p.add_argument("--followers", type=int, default=100, help="followers to read per profile (0 = none)")
    p.add_argument("--following", type=int, default=0, help="followed accounts to read per profile (0 = none)")
    p.add_argument("--max", type=int, default=1000, help="maximum rows for the whole run (you pay per row)")
    p.add_argument("--csv", default="tiktok_followers.csv")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # names with emoji on a Windows console

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    if a.followers <= 0 and a.following <= 0:
        sys.exit("Ask for some followers (--followers) or following (--following).")

    run_input = {
        "profiles": a.profiles,
        "maxFollowersPerProfile": a.followers,
        "maxFollowingPerProfile": a.following,
        "maxItems": a.max,
    }
    rows = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in CSV_FIELDS})
    print(f"{len(rows)} accounts -> {a.csv}\n")
    if rows:
        summarize(rows)
    else:
        print("No rows. The profile may be private, not exist, or hide its lists (nothing is charged then).")


if __name__ == "__main__":
    main()
