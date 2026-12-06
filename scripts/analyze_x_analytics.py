#!/usr/bin/env python3
"""Summarise X (Twitter) Analytics CSV exports for an account audit.

Standard library only. Pass any of the three exports X Analytics produces:

  --account  account overview export (one row per day: Impressions, Likes,
             Engagements, New follows, Unfollows, Create Post, ...)
  --content  post-level export (Post id, Date, Post text, Impressions, ...)
  --video    video overview export (daily section + "Your videos" section)

Writes a Markdown summary to stdout (or --out) and, with --json, the raw
numbers as JSON. Every figure in the summary is computed from the files, so
the report can quote it directly.

Example:
  python3 analyze_x_analytics.py --account overview.csv \
      --content content.csv --video video.csv --out summary.md --json summary.json
"""

import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta

DATE_FORMATS = ("%a, %b %d, %Y", "%b %d, %Y", "%Y-%m-%d")


def parse_date(text):
    text = (text or "").strip().strip('"')
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def num(value):
    try:
        return float(str(value).replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def pct(a, b, digits=2):
    return round(a / b * 100, digits) if b else None


def fmt(n):
    if n is None:
        return "n/a"
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.2f}"
    return f"{int(n):,}"


# --------------------------------------------------------------------------
# Account overview (daily)
# --------------------------------------------------------------------------

ACCOUNT_SUM_COLS = ["Impressions", "Engagements", "Likes", "New follows", "Unfollows",
                    "Create Post", "Profile visits", "Replies", "Reposts", "Bookmarks",
                    "Shares", "Video views"]


def load_account(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            d = parse_date(r.get("Date"))
            if not d:
                continue
            row = {"date": d}
            for col in ACCOUNT_SUM_COLS:
                row[col] = num(r.get(col, 0))
            rows.append(row)
    rows.sort(key=lambda r: r["date"])
    return rows


def sum_rows(rows, cols=ACCOUNT_SUM_COLS):
    return {c: sum(r[c] for r in rows) for c in cols}


def analyse_account(rows, like_ratio=0.1, min_likes=50, end=None):
    out = {}
    if not rows:
        return out
    first, last = rows[0]["date"], rows[-1]["date"]
    out["range"] = [str(first), str(last)]
    totals = sum_rows(rows)
    totals["Net follows"] = totals["New follows"] - totals["Unfollows"]
    out["totals"] = totals

    months = defaultdict(list)
    for r in rows:
        months[r["date"].strftime("%Y-%m")].append(r)
    monthly = []
    for m in sorted(months):
        s = sum_rows(months[m])
        monthly.append({
            "month": m,
            "days": len(months[m]),
            "impressions": s["Impressions"],
            "engagements": s["Engagements"],
            "likes": s["Likes"],
            "new_follows": s["New follows"],
            "unfollows": s["Unfollows"],
            "net_follows": s["New follows"] - s["Unfollows"],
            "posts": s["Create Post"],
            "profile_visits": s["Profile visits"],
            "engagement_rate_pct": pct(s["Engagements"], s["Impressions"]),
            "median_daily_impressions": median([r["Impressions"] for r in months[m]]),
        })
    out["monthly"] = monthly

    # last 28 days vs the 28 before, anchored on `end` (default: last day in the file)
    end = end or last
    l28 = [r for r in rows if end - timedelta(days=27) <= r["date"] <= end]
    p28 = [r for r in rows if end - timedelta(days=55) <= r["date"] <= end - timedelta(days=28)]
    def window(ws):
        s = sum_rows(ws)
        s["Net follows"] = s["New follows"] - s["Unfollows"]
        s["Engagement rate %"] = pct(s["Engagements"], s["Impressions"])
        s["range"] = [str(ws[0]["date"]), str(ws[-1]["date"])] if ws else None
        return s
    out["last_28"] = window(l28)
    out["prior_28"] = window(p28)

    # anomalies: likes close to / above impressions, or huge reach with no engagement
    anomalies = []
    imps = [r["Impressions"] for r in rows]
    big_reach = statistics.quantiles(imps, n=100)[98] if len(imps) >= 100 else max(imps)
    for r in rows:
        if r["Likes"] >= min_likes and r["Impressions"] and r["Likes"] / r["Impressions"] >= like_ratio:
            anomalies.append({"date": str(r["date"]), "type": "likes_vs_impressions",
                              "impressions": r["Impressions"], "likes": r["Likes"],
                              "like_rate_pct": pct(r["Likes"], r["Impressions"], 1)})
        if r["Impressions"] >= big_reach and r["Impressions"] >= 50000 and \
                r["Engagements"] / max(r["Impressions"], 1) < 0.0005:
            anomalies.append({"date": str(r["date"]), "type": "reach_without_engagement",
                              "impressions": r["Impressions"], "engagements": r["Engagements"]})
    out["anomalies"] = anomalies
    return out


# --------------------------------------------------------------------------
# Post-level content export
# --------------------------------------------------------------------------

CONTENT_COLS = ["Impressions", "Likes", "Engagements", "Bookmarks", "Shares", "New follows",
                "Replies", "Reposts", "Profile visits", "Detail Expands", "URL Clicks",
                "Hashtag Clicks", "Media views", "Video views"]


def load_content(path):
    posts = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            d = parse_date(r.get("Date"))
            if not d:
                continue
            p = {"id": r.get("Post id"), "date": d, "text": r.get("Post text") or "",
                 "link": r.get("Post Link")}
            for col in CONTENT_COLS:
                p[col] = num(r.get(col, 0))
            text = p["text"]
            p["hashtags"] = len(re.findall(r"#\w+", text))
            p["chars"] = len(text)
            p["hashtag_only"] = len(re.sub(r"#\w+", "", text).strip()) < 5
            if p["Video views"] > 0:
                p["media"] = "video"
            elif p["Media views"] > 0:
                p["media"] = "image"
            else:
                p["media"] = "text/link"
            posts.append(p)
    return posts


def group_stats(posts):
    imp = sum(p["Impressions"] for p in posts)
    return {
        "posts": len(posts),
        "impressions": imp,
        "median_impressions": median([p["Impressions"] for p in posts]),
        "median_engagement_rate_pct": (lambda m: round(m * 100, 2) if m is not None else None)(
            median([p["Engagements"] / p["Impressions"] for p in posts if p["Impressions"]])),
        "ctr_pct": pct(sum(p["URL Clicks"] for p in posts), imp, 3),
        "like_rate_pct": pct(sum(p["Likes"] for p in posts), imp, 3),
        "follows_per_1k": round(sum(p["New follows"] for p in posts) / imp * 1000, 3) if imp else None,
        "avg_url_clicks": round(statistics.mean([p["URL Clicks"] for p in posts]), 2) if posts else None,
        "avg_new_follows": round(statistics.mean([p["New follows"] for p in posts]), 2) if posts else None,
    }


def bucket(value, edges, labels):
    for edge, label in zip(edges, labels):
        if value <= edge:
            return label
    return labels[-1]


def analyse_content(posts, paid_threshold=20000, since=None, like_ratio=0.1, min_likes=50):
    out = {}
    if not posts:
        return out
    main = [p for p in posts if not p["hashtag_only"]]
    out["range"] = [str(min(p["date"] for p in posts)), str(max(p["date"] for p in posts))]
    out["posts_total"] = len(posts)
    out["hashtag_only_posts"] = len(posts) - len(main)

    high = [p for p in main if p["Impressions"] >= paid_threshold]
    rest = [p for p in main if p["Impressions"] < paid_threshold]
    total_imp = sum(p["Impressions"] for p in main)
    out["paid_threshold"] = paid_threshold
    out["high_reach"] = group_stats(high)
    out["high_reach"]["share_of_impressions_pct"] = pct(out["high_reach"]["impressions"], total_imp, 1)
    out["other"] = group_stats(rest)

    monthly = defaultdict(list)
    for p in main:
        monthly[p["date"].strftime("%Y-%m")].append(p)
    out["monthly"] = [dict(month=m, **group_stats(monthly[m])) for m in sorted(monthly)]

    # feature breakdown on organic-looking posts only
    pool = [p for p in rest if since is None or p["date"] >= since]
    out["breakdown_scope"] = {"posts": len(pool), "since": str(since) if since else None,
                              "max_impressions": paid_threshold}
    breakdowns = {}
    groups = defaultdict(list)
    for p in pool:
        groups[("media", p["media"])].append(p)
        groups[("hashtags", bucket(p["hashtags"], [0, 2, 5], ["0", "1-2", "3-5", "6+"]))].append(p)
        groups[("length", bucket(p["chars"], [120, 200, 280], ["<=120", "121-200", "201-280", "281+"]))].append(p)
    for (dim, label), ps in sorted(groups.items()):
        breakdowns.setdefault(dim, {})[label] = group_stats(ps)
    out["breakdowns"] = breakdowns

    def top(key, n=8):
        ranked = sorted(main, key=lambda p: p[key], reverse=True)[:n]
        return [{"date": str(p["date"]), key: p[key], "impressions": p["Impressions"],
                 "text": p["text"][:100], "link": p["link"]} for p in ranked]
    out["top_by_follows"] = top("New follows")
    out["top_by_clicks"] = top("URL Clicks")
    out["top_by_impressions"] = top("Impressions")

    out["like_anomalies"] = [
        {"date": str(p["date"]), "impressions": p["Impressions"], "likes": p["Likes"],
         "like_rate_pct": pct(p["Likes"], p["Impressions"], 1), "text": p["text"][:100], "link": p["link"]}
        for p in main
        if p["Likes"] >= min_likes and p["Impressions"] and p["Likes"] / p["Impressions"] >= like_ratio
    ]
    return out


# --------------------------------------------------------------------------
# Video export (two sections in one file)
# --------------------------------------------------------------------------

def load_video(path):
    with open(path, encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    daily_start = next((i for i, l in enumerate(lines) if l.startswith("Date,")), None)
    videos_start = next((i for i, l in enumerate(lines) if l.startswith("Uploaded on")), None)
    daily, videos = [], []
    if daily_start is not None:
        end = videos_start - 2 if videos_start else len(lines)
        block = [l for l in lines[daily_start:end] if l.strip(", ")]
        for r in csv.DictReader(io.StringIO("\n".join(block))):
            d = parse_date(r.get("Date"))
            if d:
                daily.append({"date": d, "views": num(r.get("Views")),
                              "completion_pct": num(r.get("Completion Rate")),
                              "avg_watch_s": num(r.get("Average Watch Time (ms)")) / 1000})
    if videos_start is not None:
        for r in csv.DictReader(io.StringIO("\n".join(lines[videos_start:]))):
            dur = (r.get("Duration") or "0:00").split(":")
            secs = sum(int(x) * 60 ** i for i, x in enumerate(reversed(dur)) if x.isdigit())
            videos.append({"title": r.get("Video title"), "views": num(r.get("Views")),
                           "seconds": secs, "uploaded": r.get("Uploaded on")})
    return daily, videos


def analyse_video(daily, videos):
    out = {}
    if daily:
        out["range"] = [str(min(d["date"] for d in daily)), str(max(d["date"] for d in daily))]
        out["total_views"] = sum(d["views"] for d in daily)
        out["median_daily_completion_pct"] = median([d["completion_pct"] for d in daily])
        out["median_avg_watch_s"] = round(median([d["avg_watch_s"] for d in daily]), 1)
    if videos:
        secs = [v["seconds"] for v in videos]
        out["videos"] = len(videos)
        out["median_duration_s"] = median(secs)
        out["untitled_share_pct"] = pct(sum(1 for v in videos if (v["title"] or "").strip().lower() in ("", "untitled")), len(videos), 0)
        by_len = defaultdict(list)
        for v in videos:
            by_len[bucket(v["seconds"], [60, 120, 240], ["<=60s", "61-120s", "121-240s", ">240s"])].append(v["views"])
        out["median_views_by_length"] = {k: median(vs) for k, vs in sorted(by_len.items())}
    return out


# --------------------------------------------------------------------------
# Markdown rendering
# --------------------------------------------------------------------------

def render(result):
    lines = ["# X Analytics summary", ""]
    acc = result.get("account")
    if acc:
        t = acc["totals"]
        lines += ["## Account (daily export)", f"Range: {acc['range'][0]} to {acc['range'][1]}", "",
                  f"- Impressions {fmt(t['Impressions'])}, engagements {fmt(t['Engagements'])}, likes {fmt(t['Likes'])}",
                  f"- New follows {fmt(t['New follows'])}, unfollows {fmt(t['Unfollows'])}, net {fmt(t['Net follows'])}",
                  f"- Posts created {fmt(t['Create Post'])}, profile visits {fmt(t['Profile visits'])}", "",
                  "| Month | Impressions | Net follows | Posts | Eng. rate % |", "| --- | --- | --- | --- | --- |"]
        for m in acc["monthly"]:
            lines.append(f"| {m['month']} | {fmt(m['impressions'])} | {fmt(m['net_follows'])} | {fmt(m['posts'])} | {m['engagement_rate_pct']} |")
        l, p = acc["last_28"], acc["prior_28"]
        lines += ["", "| Metric | Last 28 days | Prior 28 days | Change |", "| --- | --- | --- | --- |"]
        for k in ["Create Post", "Impressions", "Engagements", "Likes", "New follows", "Unfollows", "Net follows", "Profile visits"]:
            ch = f"{(l[k] - p[k]) / p[k] * 100:+.0f}%" if p.get(k) else "n/a"
            lines.append(f"| {k} | {fmt(l[k])} | {fmt(p[k])} | {ch} |")
        lines.append(f"| Engagement rate % | {l['Engagement rate %']} | {p['Engagement rate %']} | |")
        if acc["anomalies"]:
            lines += ["", "### Daily anomalies"]
            for a in acc["anomalies"]:
                lines.append(f"- {a['date']}: {a['type']} {json.dumps({k: v for k, v in a.items() if k not in ('date', 'type')})}")
        lines.append("")
    con = result.get("content")
    if con:
        h, o = con["high_reach"], con["other"]
        lines += ["## Posts (content export)", f"Range: {con['range'][0]} to {con['range'][1]}; "
                  f"{con['posts_total']} posts, {con['hashtag_only_posts']} hashtag-only follow-ups", "",
                  f"| Group | Posts | Share of impressions | CTR % | Follows / 1k imp | Like rate % |",
                  "| --- | --- | --- | --- | --- | --- |",
                  f"| Impressions >= {fmt(con['paid_threshold'])} | {h['posts']} | {h['share_of_impressions_pct']}% | {h['ctr_pct']} | {h['follows_per_1k']} | {h['like_rate_pct']} |",
                  f"| Other main posts | {o['posts']} | | {o['ctr_pct']} | {o['follows_per_1k']} | {o['like_rate_pct']} |", ""]
        sc = con["breakdown_scope"]
        lines += [f"### Breakdowns ({sc['posts']} posts, since {sc['since']}, impressions < {fmt(sc['max_impressions'])})",
                  "| Dimension | Group | Posts | Median imp. | Median eng. rate % | Avg clicks | Avg new follows |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
        for dim, groups in con["breakdowns"].items():
            for label, g in groups.items():
                lines.append(f"| {dim} | {label} | {g['posts']} | {fmt(g['median_impressions'])} | {g['median_engagement_rate_pct']} | {g['avg_url_clicks']} | {g['avg_new_follows']} |")
        for key, title in [("top_by_follows", "New follows"), ("top_by_clicks", "URL Clicks")]:
            lines += ["", f"### Top posts by {title}"]
            for p in con[key]:
                lines.append(f"- {p['date']} | {fmt(p[title])} | imp {fmt(p['impressions'])} | {p['text']}")
        if con["like_anomalies"]:
            lines += ["", "### Posts with likes >= 10% of impressions"]
            for p in con["like_anomalies"]:
                lines.append(f"- {p['date']} | imp {fmt(p['impressions'])} | likes {fmt(p['likes'])} ({p['like_rate_pct']}%) | {p['text']}")
        lines.append("")
    vid = result.get("video")
    if vid:
        lines += ["## Video", f"- Range {vid.get('range')}; total views {fmt(vid.get('total_views'))}",
                  f"- Median daily completion {vid.get('median_daily_completion_pct')}%, median average watch {vid.get('median_avg_watch_s')} s",
                  f"- {vid.get('videos')} videos, median duration {vid.get('median_duration_s')} s, untitled {vid.get('untitled_share_pct')}%",
                  f"- Median views by length: {vid.get('median_views_by_length')}", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", help="account overview CSV (daily)")
    ap.add_argument("--content", help="post-level content CSV")
    ap.add_argument("--video", help="video overview CSV")
    ap.add_argument("--paid-threshold", type=float, default=20000,
                    help="post impressions at or above which a post is treated as likely promoted (default 20000)")
    ap.add_argument("--since", help="only use posts on or after this date (YYYY-MM-DD) for format breakdowns")
    ap.add_argument("--end", help="last day (YYYY-MM-DD) of the 28-day comparison window; default is the last day in the file")
    ap.add_argument("--out", help="write the Markdown summary here instead of stdout")
    ap.add_argument("--json", help="also write all numbers as JSON to this path")
    args = ap.parse_args(argv)
    if not (args.account or args.content or args.video):
        ap.error("pass at least one of --account, --content, --video")

    result = {}
    if args.account:
        end = datetime.strptime(args.end, "%Y-%m-%d").date() if args.end else None
        result["account"] = analyse_account(load_account(args.account), end=end)
    if args.content:
        since = datetime.strptime(args.since, "%Y-%m-%d").date() if args.since else None
        result["content"] = analyse_content(load_content(args.content), args.paid_threshold, since)
    if args.video:
        result["video"] = analyse_video(*load_video(args.video))

    md = render(result)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(md)
    else:
        sys.stdout.write(md + "\n")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2, default=str)


if __name__ == "__main__":
    main()
