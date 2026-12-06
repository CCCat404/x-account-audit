---
name: x-account-audit
description: Audit a brand's X (Twitter) account and write a client-ready report. Use when someone asks for an X or Twitter account audit, a social account health check, a review of a brand's X performance, paid vs organic analysis on X, or a benchmark of an X account against competitors. Works from public profile data, X Analytics CSV exports (account overview, post-level content, video) and Audience screenshots, alone or together.
---

# X account audit

Produce an evidence-based audit of one X account: how it grows, what reaches people, what paid promotion buys, whether engagement is genuine, which content works, and what to change. The output is a report a client can read without you in the room.

## 1. Agree the scope

Ask only what you cannot infer:

- **Handle** and **period** (default: last 60 days of public posts, plus whatever range the exports cover).
- **Competitors** to benchmark (default: 3–5 accounts in the same category and market).
- **Audience and language** of the report (internal team or client; Chinese, English or both).
- **Data available.** Public data only, or X Analytics exports too. Exports make the audit much stronger: ask for them.

## 2. Collect the data

### Public data (always)

X shows only a handful of posts to signed-out visitors, so the person must sign in to X in the browser you use. Read only: never like, follow, reply or post.

1. Open `https://x.com/<handle>`. Note followers, following, total posts, join date and bio.
2. Run `scripts/collect_public_posts.js` in the page (`await collectPosts({days: 60})`), then read `window.__posts`. Long runs can time out the tool call while the script keeps going: wait, then read `window.__posts` again.
3. Open `https://x.com/<handle>/with_replies` and check whether the account replies to anyone other than itself.
4. Open the 3–5 highest-view posts and read their replies for complaints, scams, support questions and comment quality.
5. Repeat step 2 for each competitor with about 25 recent main posts (exclude pinned posts and reposts).

### X Analytics exports (when the person has account access)

| Export | Where in X Analytics | Used for |
| --- | --- | --- |
| Account overview CSV | Overview → Export | Daily impressions, engagements, follows, unfollows, posts, profile visits |
| Content CSV | Content → Export | Per-post impressions, clicks, new follows, likes; format analysis |
| Video CSV | Video → Export | Views, watch time, completion, per-video duration and titles |
| Audience screenshot | Audience tab, filter Likes or Followers, 3M | Country, gender, age, device, follower share, active times |

Run the analysis script on whatever exports you have:

```bash
python3 scripts/analyze_x_analytics.py --account overview.csv --content content.csv \
  --video video.csv --since 2026-06-01 --end 2026-11-30 --out summary.md --json summary.json
```

It needs only the Python standard library. Read `summary.md`, and use `summary.json` for exact figures and charts. To see what the exports look like, or to test the script, run it on the fictional files in `examples/data/`.

## 3. Analyse

Work through every area below. `references/analysis-playbook.md` has the method, thresholds and the traps for each.

1. **Growth.** Net follows by month; last 28 days against the prior 28; follower base against competitors.
2. **Paid vs organic.** Split posts by reach. A gap of two or more orders of magnitude between groups, on an account whose followers cannot explain the high group, signals promotion. Compare click-through, new follows per 1,000 impressions and like rate between the groups.
3. **Engagement authenticity.** Flag posts or days where likes reach 10% or more of impressions. Check the Audience screenshot against the target market: countries, gender, age, a web-heavy device mix and the non-follower share.
4. **Content.** Content mix (event recaps, launches, partner news, developer or open-source content, video); format, hashtag count and copy length against reach, clicks and follows; top posts by follows and by clicks.
5. **Video.** Average watch time, completion, duration and titles.
6. **Execution.** Typos, duplicate reminders, empty captions, hashtag stuffing, self-reply chains that hide links, posting times against the audience's time zones.
7. **Community.** Replies to outside users, unanswered complaints under promoted posts, comment quality, how many accounts it follows.
8. **Benchmark.** Followers, posts per day, median views, likes, replies and engagement rate against the competitors, with caveats about events skewing samples.

## 4. Write the report

Deliver the report as a designed HTML document built from `assets/report-template.html` (Chinese) or `assets/report-template.en.html` (English); pick the one that matches the report language. Follow `references/design-guide.md` for format, line breaks, wording and evidence links, and `references/report-template.md` for what each chapter contains. The chapters are: executive summary, health scorecard (`references/scorecard.md`), growth and key metrics, paid promotion, engagement quality and audience fit, content, video, community and brand risk, competitor benchmark, action plan with an impact × effort matrix and a 90-day roadmap, KPI targets with a test plan, and a methods appendix.

1. Copy the template, replace every `{{PLACEHOLDER}}` (brand, handle, client, agency, dates, period) and every sample value (marked 示例 in the Chinese template, Sample in the English one).
2. Feed each `charts.*` call the real numbers from `summary.json` and your public-data sample.
3. Keep the text version's level of detail: full tables, examples with numbers and the appendix.
4. Link every cited post with `<a class="post">`, using the content export's `Post Link` column.
5. Check the page at desktop and phone width. Then publish it privately, or hand over the file; the user decides who it is shared with.

If the person asks for an editable document as well, write the same content into a doc, without the charts' styling.

Rules that matter most:

- **Every claim carries its number**, and every number comes from the data or the script output.
- **Say what is inferred.** "Likely promoted", "backend impressions appear to exclude promotion" and "possible inauthentic engagement" are inferences: label them and name the record (X Ads reports) that would confirm them.
- **Client-facing tone.** Write plain, professional language: no slogans, no symbol shorthand in Chinese prose, no blame. Phrase sensitive findings as risks with a verification step.
- **Chinese headings break only at phrase boundaries.** Use the template's `|` markers; never split a word or a number from its unit. English headings wrap normally.
- **Recommendations trace to evidence.** Each row names the finding it answers, its impact, its effort and a 90-day KPI.

## 5. Check before handing over

- Totals tie out (monthly sums against the totals; scorecard average against its rows).
- Ratios are computed the same way everywhere, and the appendix defines each one.
- Public and backend figures are never added together or compared as like for like.
- Time zones are stated for any time-of-day finding.
- No personal data about commenters beyond what the finding needs (quote the complaint, not the person's profile).
