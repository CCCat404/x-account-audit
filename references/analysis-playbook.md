# Analysis playbook

How to analyse each area, which thresholds to start from, and the traps that make an X audit wrong.

## Know your metric definitions first

| Source | Metric | What it counts | Trap |
| --- | --- | --- | --- |
| Public post | Views | All views, including promoted delivery | Inflated by ads; not comparable with backend impressions |
| Public post | Replies, reposts, likes, bookmarks | Visible counts | The UI may be translated; parse labels per language |
| X Analytics | Impressions | Organic impressions in most exports | Can be hundreds of times lower than public views on promoted posts |
| X Analytics | Engagements | Every interaction: likes, replies, reposts, detail expands, profile clicks, link clicks, media views | Much higher than a public-style engagement rate; never mix the two |
| X Analytics | Likes, follows on a post | Can include actions from promoted delivery | Likes can then exceed organic impressions |

Define two engagement rates and keep them apart:

- **Public engagement rate** = (replies + reposts + likes + bookmarks) / views. Use it for competitor benchmarks.
- **Backend engagement rate** = Engagements / Impressions from X Analytics. Use it for comparisons inside the account.

## Growth

- Net follows = new follows − unfollows, by month and for the last 28 days against the prior 28.
- Compare the months with the most impressions against the months with the most net follows. If they don't line up, growth comes from content, not reach.
- Followers ÷ competitor followers gives the scale gap. Median organic views ÷ followers shows how much of the base each post reaches; under about 5% is weak.

## Paid vs organic

1. Plot views per post on a log scale. Promoted posts usually form a separate cluster, often 100× the organic one.
2. Pick the threshold in the gap between the clusters (in public data often 50k views for an account under 50k followers; in backend data often 20k impressions). Report it.
3. Compare the groups: median views, likes, median engagement rate, and in backend data click-through rate, new follows per 1,000 impressions and like rate.
4. Cross-check: if backend impressions for a period are far below the public views for the same posts, backend figures exclude promotion. That supports the paid inference but doesn't prove it. Ask for X Ads reports.
5. Look for "reach without engagement": days or posts with very high impressions and close to zero engagements or clicks. They usually point to awareness or video-view objectives or to low-quality placements.
6. Check where promoted posts put the call to action. Links in a self-reply under a promoted post get almost none of the promoted traffic.

## Engagement authenticity

Flag a post or day when **likes ≥ 10% of impressions and likes ≥ 50**. Typical organic like rates on brand accounts are about 0.5–2%.

Then read the Audience tab, filtered to Likes, over 3 months:

| Signal | Why it matters |
| --- | --- |
| Top countries outside the target markets | Engagement objectives buy cheap inventory |
| Gender or age skew unlike the buyer persona | Same |
| Web share far above mobile | X is mostly mobile; web-heavy engagement is unusual and can indicate automation |
| Non-follower share above about 80% | Engagement comes from ad delivery, not the community |
| Active times far from posting times | The likers are not the account's audience |

Recommend verification, not accusation: match the flagged posts to X Ads campaigns (objective, geo, placements) and to any third-party vendor's delivery reports. Until verified, drop likes and engagement rate from KPIs and use link clicks, net follows and profile visits instead.

## Content

- **Mix.** Classify main posts (exclude hashtag-only or link-only self-replies): event recap, product launch or news, partner or customer story, analyst recognition, developer, tutorial or open source, webinar or livestream promo, culture. Report the share of each and the median views of each.
- **Format, hashtags, length.** Use organic-looking posts only (below the paid threshold) and a recent window, then compare median impressions, median backend engagement rate, average URL clicks and average new follows by:
  - media: image, video, text or link
  - hashtags: 0, 1–2, 3–5, 6+
  - characters: ≤120, 121–200, 201–280
  A high engagement rate on long copy can come mostly from "show more" expands. Check clicks and follows before calling long copy better.
- **Winners.** List the top posts by new follows and by URL clicks. Name the pattern (hard news, launches, open source, livestreams, concrete numbers in the copy).
- **Quote posts** of partners often have the highest organic engagement rate. Measure them separately.

## Video

From the video export: median average watch time, median completion rate, the duration distribution, the share of untitled videos, and median views by duration band. Viewers who leave within a few seconds call for a 3-second hook, captions and edits of 60 seconds or less.

## Execution

Read every main post in the public sample. Record:

- typos and grammar slips (quote them)
- the same reminder posted more than twice
- videos with no caption
- self-replies that carry only a link or hashtags (count them and their share)
- more than 5 hashtags in one post
- formulaic openers ("We were delighted to…", "Proud to…")
- posting times against the audience's regions (convert to their local time)

## Community and brand risk

- On the with-replies tab, count replies to outside users in the sample. Zero is a finding.
- In the replies to the highest-view posts, look for complaints, scam accusations and support issues, and record how long each has gone unanswered. An unanswered complaint under a promoted post is the most urgent item in most audits.
- Off-topic or generic praise in the comments supports the audience-mismatch finding.
- How many accounts it follows, and whether it tags sub-brands that have little audience of their own.

## Benchmark

For each competitor, take about 25 recent main posts with no pinned posts or reposts, and record followers, posts per day, median views, median likes, median replies and median public engagement rate. Flag samples distorted by big events (a flagship conference week) or very short windows. Compare medians, not means.
