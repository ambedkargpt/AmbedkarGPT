"""A channel's Shorts are not counted as new uploads (pipeline/youtube_feed.recent_uploads)."""
from types import SimpleNamespace

from backend.pipeline import youtube_feed

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns="http://www.w3.org/2005/Atom">
 <entry>
  <yt:videoId>LONGVIDEO01</yt:videoId>
  <title>A speech</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=LONGVIDEO01"/>
  <published>2026-12-01T10:00:00+00:00</published>
 </entry>
 <entry>
  <yt:videoId>SHORTCLIP01</yt:videoId>
  <title>A clip #Shorts</title>
  <link rel="alternate" href="https://www.youtube.com/shorts/SHORTCLIP01"/>
  <published>2026-12-01T11:00:00+00:00</published>
 </entry>
</feed>"""


def test_a_short_is_left_out_of_the_feed():
    client = SimpleNamespace(get=lambda *a, **k: SimpleNamespace(status_code=200, content=FEED.encode("utf-8")))
    ups = youtube_feed.recent_uploads("UCx", client=client)
    assert [u.video_id for u in ups] == ["LONGVIDEO01"]
