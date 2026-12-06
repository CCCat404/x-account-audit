# Design guide for the client report

The client-facing report is a designed HTML document built from `assets/report-template.html` (Chinese) or `assets/report-template.en.html` (English). Both share the layout, components and chart helpers; the English one uses Source Serif 4 and IBM Plex Sans, writes "Exhibit n", and lets headings wrap normally. It reads like a consulting firm's report: a cover, a contents list, numbered chapters that each open with a one-line conclusion, numbered exhibits with sources, and a methods appendix. These rules come from client review rounds. Follow them exactly.

## Format

- **A continuous document, not a deck.** Chapters run one after another, separated by a thin rule. Don't put chapters on fixed-size "pages" or cards: on screen they end up different sizes and look broken.
- **Cover.** Agency name at top left, the month at top right. In the middle: a short accent rule, a kicker line, a two-line title, and a one-sentence description. Below that, a four-column row with the client, the audited handle, the data period and the report date. The bottom line reads `Submitted by <Agency>` on the left and the English date on the right.
- **Contents.** A two-column list built from the chapter headings. Each entry has its chapter number, name and a short description, and links to the chapter. On screen there are no page numbers.
- **Page numbers only in print.** `@page` rules add A4 margins, `n / total` page numbers and a `Submitted by <Agency>` footer. Each chapter starts on a new page and the cover has no number.
- **Detail.** The designed report carries everything the text version has: full tables, examples with numbers, and the methods appendix. A chart never replaces the table a reader needs to check numbers. Put the chart first and the detail table after it.

## Chapter anatomy

1. Number (`01`), a short label, then the **chapter title as one plain conclusion sentence**. Put the specific numbers in the lead paragraph under it, not in the title.
2. Exhibits (`图表 n`, numbered in reading order by the script). Each has a short descriptive title, the chart or table, and a source line.
3. A "要点" block with two or three bullets on what the numbers mean or what to do.

## Line breaks (Chinese)

These rules apply to the Chinese template. In English, write headings as plain sentences without `|` markers.


- Never let a heading break inside a word or between a number and its unit. "官方账|号" and "5.5 / 秒" are bugs.
- In `.ch-title`, `.ex-title`, `.k-title` and `.action h3`, the script turns each clause into an unbreakable phrase. It breaks only after `，；：` or at a `|` you insert. Add `|` at natural pauses inside any clause longer than about 14 characters, for example `推广帖贡献了绝大部分浏览，|但转化率|比其他帖子低约 50 倍`.
- Write the cover title as two `<span class="ph">` phrases.
- Check at 1280 px and 375 px: no `.ph` span may wrap internally, and the page may never scroll sideways.

## Wording

- Plain, professional Chinese. Avoid slogans and vivid metaphors: no "止血", "少发多精", "两个世界", "脱钩", "买到了曝光，没有买到受众", "钩子", "硬新闻".
- In English, the same standard: plain sentences, no hype ("skyrocketing", "game-changer", "bought eyeballs, not fans"). Write "about 40 times", but "40×" is fine in KPI tiles, tables and charts.
- Don't use symbol shorthand in prose: write "约 50 倍", "3 倍", "不超过 2 个", not "≈50×", "×3", "≤ 2 个". Symbols are fine inside tables and charts.
- In a Chinese report, no English labels on the page ("Exhibit", "So what") except the agency line and data field names that have no Chinese equivalent.
- Every claim carries its number. Mark inferences ("疑似", "推断") and name the record that would confirm them.
- Neutral about people and vendors: describe effects and risks, not blame.

## Evidence links

- Link every post the report cites, so the reader can open it with one click. This covers top posts, posts with typos, duplicate reminders, empty captions, hashtag stuffing, like anomalies, unanswered complaints and the examples used in the paid-promotion chapter.
- Take the URL from the `Post Link` column of the content export (`https://x.com/<handle>/status/<id>`). If a post isn't in the export, use the URL captured by `collect_public_posts.js`.
- Mark links up as `<a class="post" href="…">` with the post's date and topic as the link text, for example `8/28 新区域上线`. The style adds a small ↗ arrow.

## Visual system

- **Palette.** Navy ink for the cover. Cobalt accent for the series a title is about, grey for comparison series, red only for risks. Green and amber appear only in status pills. Every colour is a CSS token with a dark-mode value.
- **Type.** Noto Serif SC for the cover and chapter titles, Noto Sans SC for body text, IBM Plex Mono for numbers in tables and chart labels. Big KPI numbers use the sans face with tabular figures, so mixed Chinese and digits stay even.
- **Charts.** The `charts.*` helpers in the template cover the scorecard, monthly columns, log-scale scatter, paired conversion bars, horizontal bars, stacked composition, mini multiples, impact × effort matrix, Gantt roadmap and video watch timeline. Wide charts (960 px viewBox) scroll sideways on phones rather than shrinking text.
- **Components.** KPI tiles (four across), action cards (this week, this month, this quarter), status pills, a red callout for the most urgent risk, the content-mix bar and findings lists with bold lead-ins.

## Before handing over

- Replace every `{{PLACEHOLDER}}` and every sample value, then search the file for `示例` (Chinese) or `Sample` (English), `{{` and `POST_ID`.
- Run the checks: no overflowing chart labels, no broken `.ph` phrases, no horizontal page scroll, and no console errors.
- The report contains client data. Publish it privately and let the user decide who it is shared with.
