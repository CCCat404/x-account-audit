// Collect public post metrics from an X profile page (read-only).
//
// Open https://x.com/<handle> while signed in, then run this in the page
// (browser console, or a browser tool's "execute JavaScript"). It scrolls the
// timeline, reads each post's text, time and metric counts, and leaves the
// result in window.__posts. It never clicks, likes, follows or posts.
//
// Usage:  await collectPosts({ days: 60, maxScrolls: 80 })
//         copy(JSON.stringify(window.__posts))   // Chrome console helper
//
// The metric counts come from the aria-label on each post's action bar, which
// X localises. The regexes below cover English and Chinese UIs; add patterns
// for other languages if the counts come back as 0.

async function collectPosts({ days = 60, maxScrolls = 80, pauseMs = 1200 } = {}) {
  const cutoff = Date.now() - days * 864e5;
  const seen = new Map();
  const handle = location.pathname.split('/')[1]?.toLowerCase();

  const PATTERNS = {
    replies: [/([\d,.]+)\s*(repl|則回覆|条回复|回复)/i],
    reposts: [/([\d,.]+)\s*(repost|次轉發|次转帖|转帖|轉發)/i],
    likes: [/([\d,.]+)\s*(like|個喜歡|个喜欢|喜欢)/i],
    bookmarks: [/([\d,.]+)\s*(bookmark|個書籤|个书签|书签)/i],
    views: [/([\d,.]+)\s*(view|次觀看|次查看|观看)/i],
  };
  const toNum = s => Number(String(s).replace(/[,，]/g, '')) || 0;
  const pick = (label, key) => {
    for (const re of PATTERNS[key]) {
      const m = label.match(re);
      if (m) return toNum(m[1]);
    }
    return 0;
  };

  const read = () => {
    for (const a of document.querySelectorAll('article[data-testid="tweet"]')) {
      const link = [...a.querySelectorAll('a[href*="/status/"]')].find(x => x.querySelector('time'));
      const time = a.querySelector('time');
      if (!link || !time) continue;
      const url = link.href.split('?')[0];
      if (seen.has(url)) continue;
      const author = url.split('/')[3]?.toLowerCase();
      const label = a.querySelector('[role="group"]')?.getAttribute('aria-label') || '';
      const social = a.querySelector('[data-testid="socialContext"]')?.innerText || '';
      seen.set(url, {
        url,
        author,
        own: author === handle,
        repost: /repost|轉發|转帖/i.test(social),
        pinned: /pinned|置頂|置顶/i.test(social),
        reply: /(^|\n)(Replying to|回覆給|回复)/i.test(a.innerText.slice(0, 200)),
        time: time.getAttribute('datetime'),
        text: a.querySelector('[data-testid="tweetText"]')?.innerText || '',
        photos: a.querySelectorAll('[data-testid="tweetPhoto"]').length,
        video: !!a.querySelector('[data-testid="videoPlayer"]'),
        quote: a.querySelectorAll('article, [role="link"] time').length > 1,
        replies: pick(label, 'replies'),
        reposts: pick(label, 'reposts'),
        likes: pick(label, 'likes'),
        bookmarks: pick(label, 'bookmarks'),
        views: pick(label, 'views'),
      });
    }
  };

  for (let i = 0; i < maxScrolls; i++) {
    read();
    const times = [...seen.values()].filter(p => !p.pinned).map(p => Date.parse(p.time));
    if (times.length && Math.min(...times) < cutoff) break;
    window.scrollBy(0, window.innerHeight * 2);
    await new Promise(r => setTimeout(r, pauseMs));
  }
  read();
  window.__posts = [...seen.values()].filter(p => p.pinned || Date.parse(p.time) >= cutoff);
  return { collected: window.__posts.length, oldest: window.__posts.at(-1)?.time };
}
