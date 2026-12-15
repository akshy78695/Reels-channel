"""Hand approved reels to YouTube through a feed that the user's own Zapier Zap reads.

Runs in GitHub Actions with the Instagram posting workflow (every 20 minutes). When an approved reel's
youtube.publish_at has passed, it is added to auto/youtube-feed.xml on main. The user's free Zap
("New Item in Feed" in RSS by Zapier -> "Upload Video" in YouTube) picks the item up within about
15 minutes and uploads the video as public through Zapier's own YouTube connection.

Why a feed: Windsor's free plan uploads only 1 video a day, and an upload from the user's own Google
API project stays locked private until Google audits the project. Zapier's YouTube app is already
approved by Google, and its free plan has room for about 3 uploads a day (1 task each).

Nothing is added unless status.json says approved: true (set only after the user's yes), and a reel
marked youtube.skip (the user uploads it by hand) is never added.

Feed item fields for the Zap:
  Title -> Title, Description -> Description, Link -> Video (the mp4 file URL),
  Categories -> Made For Kids ("true" or "false").
"""
import datetime as dt, json, os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REELS = os.path.join(ROOT, 'reels')
FEED = os.path.join(ROOT, 'youtube-feed.xml')
CFG = json.load(open(os.path.join(ROOT, 'config.json')))
KEEP_DAYS = 7


def parse(t):
    return dt.datetime.fromisoformat(t.replace('Z', '+00:00'))


def rfc822(t):
    return t.astimezone(dt.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')


def due(st, now):
    yt = st.get('youtube', {})
    return (st.get('approved') and yt.get('publish_at') and not yt.get('video_id') and not yt.get('skip')
            and parse(yt['publish_at']) <= now)


def main():
    now = dt.datetime.now(dt.timezone.utc)
    items, added = [], []
    for rid in sorted(os.listdir(REELS)):
        sp = os.path.join(REELS, rid, 'status.json')
        jp = os.path.join(REELS, rid, 'reel.json')
        if not (os.path.exists(sp) and os.path.exists(jp)):
            continue
        st = json.load(open(sp)); yt = st.setdefault('youtube', {})
        if not yt.get('fed_at') and due(st, now):
            yt['fed_at'] = now.isoformat(timespec='seconds').replace('+00:00', 'Z')
            json.dump(st, open(sp, 'w'), indent=1)
            added.append(rid)
        if not yt.get('fed_at') or yt.get('skip') or parse(yt['fed_at']) < now - dt.timedelta(days=KEEP_DAYS):
            continue
        post = json.load(open(jp, encoding='utf8')).get('post', {}).get('youtube', {})
        video = st.get('raw_video_url') or st.get('video_url')
        desc = post.get('description', '')
        tags = post.get('tags') or []
        if tags:
            desc = desc.rstrip() + '\n\n' + ' '.join('#' + t.replace(' ', '') for t in tags if not t.startswith('#'))
        items.append((parse(yt['fed_at']), f"""  <item>
   <title>{escape(post.get('title', rid))}</title>
   <link>{escape(video)}</link>
   <description>{escape(desc)}</description>
   <category>{'true' if post.get('made_for_kids') else 'false'}</category>
   <enclosure url="{escape(video)}" type="video/mp4" length="{int(st.get('mb', 0) * 1048576)}"/>
   <guid isPermaLink="false">ek-tha-kissa-{escape(rid)}</guid>
   <pubDate>{rfc822(parse(yt['fed_at']))}</pubDate>
  </item>"""))
    items.sort(key=lambda x: x[0], reverse=True)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
 <channel>
  <title>Ek Tha Kissa: reels ready for YouTube</title>
  <link>https://github.com/{CFG['repo']}</link>
  <description>Approved reels whose YouTube time has come. Read by the user's own Zapier Zap.</description>
  <lastBuildDate>{rfc822(now)}</lastBuildDate>
{chr(10).join(x[1] for x in items)}
 </channel>
</rss>
"""
    old = open(FEED, encoding='utf8').read() if os.path.exists(FEED) else ''
    strip = lambda s: '\n'.join(l for l in s.splitlines() if 'lastBuildDate' not in l)
    if strip(old) != strip(xml):
        open(FEED, 'w', encoding='utf8').write(xml)
    print('added to the YouTube feed:', added or 'nothing')


if __name__ == '__main__':
    main()
