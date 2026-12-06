# x-account-audit

**English** · [中文](README.zh-CN.md)

A Claude skill that audits a brand's X (Twitter) account and delivers a consulting-style, client-ready report: a designed HTML document with a cover, contents, numbered charts and tables, linked evidence posts and a 90-day plan. It exports to a paginated A4 PDF.

![Sample report: cover, executive summary and growth chapter](examples/images/preview-1.jpg)
![Sample report: engagement quality, content analysis and action plan](examples/images/preview-2.jpg)

**See a full sample:** [sample-report.pdf](examples/sample-report.pdf) (16 pages) · [sample-report.html](examples/sample-report.html). The brand, handle and all numbers in the sample are fictional.

## What you get

- **A report, not a dump of metrics.** Every chapter opens with a one-sentence conclusion, then the exhibit, then what to do about it.
- **Paid vs organic analysis.** Finds likely promoted posts and measures what the promotion actually bought: clicks and follows per 1,000 impressions.
- **Engagement authenticity checks.** Flags posts where likes approach impressions and compares the liker audience with the target market.
- **Content diagnostics.** Format, hashtag count and copy length against clicks and follows; top posts; execution issues (typos, hashtag stuffing, duplicate reminders) with links to each post.
- **Benchmark, scorecard and plan.** An 8-dimension health score, a competitor comparison, an impact × effort matrix, a 90-day roadmap, KPI targets and a test plan.
- **Print-ready.** A4 pagination, page numbers, a full-bleed cover and Chinese line-break rules that keep headings from splitting mid-word.

It combines public profile data with X Analytics exports to answer:

- How is the account growing, and what drives the growth?
- How much reach is paid, and what does the promotion actually buy (clicks, follows)?
- Is the engagement genuine, and does the audience match the target market?
- Which content, formats, hashtag counts and copy lengths work?
- How does the account compare with its competitors?
- What should change in the next 90 days, and how will we know it worked?

## Contents

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Workflow Claude follows: scope, data collection, analysis, report, checks |
| `scripts/analyze_x_analytics.py` | Summarises X Analytics CSV exports (account overview, content, video). Python 3, standard library only |
| `scripts/collect_public_posts.js` | Read-only collector for public post metrics on a signed-in X profile page |
| `references/analysis-playbook.md` | Method, thresholds and traps for each analysis area |
| `references/scorecard.md` | 8-dimension health scorecard with scoring anchors |
| `references/report-template.md` | Section-by-section content of the report |
| `references/design-guide.md` | Layout, Chinese line-break rules, wording and evidence-link rules for the designed report |
| `assets/report-template.html` | Designed report template: cover, contents, chapter components and SVG chart helpers, filled with sample data |
| `examples/` | A complete sample report for a fictional brand (HTML and PDF) and the preview images |

## Install

Copy the folder into your skills directory, for example:

```bash
git clone https://github.com/CCCat404/x-account-audit ~/.claude/skills/x-account-audit
```

Then ask Claude for an audit, for example "Audit @brand's X account against @competitor1 and @competitor2", and attach any X Analytics exports you have.

## Run the analysis script on its own

```bash
python3 scripts/analyze_x_analytics.py \
  --account account_overview.csv \
  --content account_analytics_content.csv \
  --video video_overview.csv \
  --since 2026-06-01 --out summary.md --json summary.json
```

| Option | Meaning |
| --- | --- |
| `--account` | Account overview export (one row per day) |
| `--content` | Post-level content export |
| `--video` | Video overview export |
| `--paid-threshold` | Post impressions at or above which a post is treated as likely promoted (default 20000) |
| `--since` | Earliest post date used for the format, hashtag and length breakdowns |
| `--end` | Last day of the 28-day comparison window (default: last day in the file) |

The script prints monthly growth, the last 28 days against the prior 28, high-reach and other-post conversion, format, hashtag and length breakdowns, top posts by follows and clicks, likes-vs-impressions anomalies, and video watch and completion stats.

## Notes

- Signed-out visitors see only a few posts on X, so public data collection needs a signed-in browser. The collector only reads the page.
- "Likely promoted" and "possible inauthentic engagement" are inferences. The skill reports them as such and recommends checking them against X Ads reports.
- Don't commit client exports to this repository. `.gitignore` excludes CSV and JSON files.

## License

MIT
