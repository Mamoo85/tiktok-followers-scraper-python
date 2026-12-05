# TikTok followers export in Python

Export the follower list or the following list of public TikTok profiles from Python. You get one row per account (username, nickname, verified badge, private flag, and that account's own follower, following, video and like counts) in a CSV, plus a quick audience summary: how many followers are private, verified, have never posted, or have almost no followers themselves. No TikTok login.

```
$ python export_followers.py <profile> --followers 20
20 accounts -> tiktok_followers.csv

(source profile not in rows) follower list: 20 accounts
  private:                       6  (30%)
  verified:                      0  (0%)
  never posted a video:         12  (60%)
  fewer than 10 followers:       6  (30%)
  median followers of these accounts: 40.5
```
(Real actor rows from a run on 16 October 2026, replayed through this script by the offline test in `tests/`. The usernames belong to private individuals, so the sample file [`examples/sample_rows.json`](examples/sample_rows.json) masks them and leaves out the source-profile column. A live run prints the profile name in place of "(source profile not in rows)".)

> **Disclosure:** I build and maintain the Apify actor this script calls, [TikTok Followers Scraper](https://apify.com/transparent_meteorite/tiktok-followers-scraper?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Is there a free way?

TikTok's official [Research API](https://developers.tiktok.com/products/research-api/) can return follower and following lists, but access is limited to approved non-profit academic researchers in certain regions. The [Display API](https://developers.tiktok.com/doc/display-api-overview) only covers the account that logs in. Scrolling the follower list in the app works for a few dozen accounts and does not export.

So for marketers and agencies there is no official route. The actor reads the lists that TikTok's website shows a logged-out visitor.

Typical uses: checking an influencer's audience before paying for a post (a follower list full of empty, never-posting accounts is a warning sign), sizing a competitor's audience, and building creator lists from who a brand follows.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/tiktok-followers-scraper-python
cd tiktok-followers-scraper-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python export_followers.py natgeo --followers 100
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `profiles` | TikTok usernames, `@handles` or profile URLs | |
| `--followers` | Followers to read per profile (0 = none) | `100` |
| `--following` | Followed accounts to read per profile (0 = none) | `0` |
| `--max` | Maximum rows for the whole run (you pay per row) | `1000` |
| `--csv` | Output path | `tiktok_followers.csv` |

The flags map to the actor's `profiles`, `maxFollowersPerProfile`, `maxFollowingPerProfile` and `maxItems` inputs.

## Output columns

`sourceProfile, type, uniqueId, nickname, verified, privateAccount, followerCount, followingCount, videoCount, heartCount, profileUrl`

`type` is `follower` or `following`. The actor also returns the user id, bio (with contact details removed) and avatar; add field names to `CSV_FIELDS` if you need them. The printed summary never prints usernames.

## Reading the summary

"Never posted" and "fewer than 10 followers" are signals, not proof of fake followers. Plenty of real people only watch TikTok and never post. Compare an influencer's numbers with a few similar accounts before drawing a conclusion.

## Limits

- TikTok shows logged-out visitors the newest followers first and can cut the list short on very large accounts. Following lists were complete in the actor's tests, unless the creator hides them.
- Private accounts do not show their lists. A profile that is private, missing or blocked returns no rows and is not charged.
- These are lists of real people. Use them for audience analysis, not for bulk unsolicited messaging, and follow the privacy law that applies to you.

## Cost

As of December 5, 2026, on the Apify free plan: $0.00047 per account row ($0.47 per 1,000), plus an actor-start charge of $0.00005 per GB of run memory. Paid Apify plans pay the same or less per row. Check the actor's Pricing tab for the current figure.

## Tests

`python -m unittest discover -s tests -v` runs the script against a fake Apify client that returns the real rows in `examples/sample_rows.json`. It checks both the apify-client 1.x/2.x and 3.x return types and that every input field sent exists in the actor's input schema. It does not call Apify.

## Related

- [TikTok Followers Scraper on Apify](https://apify.com/transparent_meteorite/tiktok-followers-scraper?fpr=rnmakg)
- [Instagram Bio Email & Profile Scraper](https://apify.com/transparent_meteorite/instagram-public-profile-scraper?fpr=rnmakg). Python script: [instagram-profile-scraper-python](https://github.com/Mamoo85/instagram-profile-scraper-python)
- Tutorial: [Export TikTok followers and check audience quality in Python](https://mamoo85.github.io/open-data-actors/articles/export-tiktok-followers-python.html)

Questions or a field you need? Open an issue here.
