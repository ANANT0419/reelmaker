"""Read-only diagnosis: the YouTube Data API fields that can keep a Short out of the feed, for given
episodes (status, contentDetails, snippet). Prints JSON; changes nothing.

  python -m reelmaker.ytcheck 0028 0018 0013
"""
import json
import sys

import requests

from reelmaker import posting
from reelmaker.upload import yt_token


def main(ids):
    tok = yt_token()
    vids = {}
    for i in ids:
        yt = (posting.upload_log(i).get("youtube") or {})
        if yt.get("id"):
            vids[yt["id"]] = i
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30,
                     headers={"Authorization": f"Bearer {tok}"},
                     params={"part": "status,contentDetails,snippet,topicDetails,processingDetails,suggestions",
                             "id": ",".join(vids)})
    if r.status_code >= 400:   # processingDetails/suggestions are owner-only parts; retry without them
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30,
                         headers={"Authorization": f"Bearer {tok}"},
                         params={"part": "status,contentDetails,snippet,topicDetails", "id": ",".join(vids)})
    r.raise_for_status()
    for it in r.json().get("items", []):
        sn = it.get("snippet", {})
        out = {"episode": vids[it["id"]], "id": it["id"], "status": it.get("status"),
               "contentDetails": it.get("contentDetails"),
               "snippet": {k: sn.get(k) for k in ("title", "categoryId", "tags", "defaultAudioLanguage",
                                                   "defaultLanguage", "liveBroadcastContent", "publishedAt")},
               "topicDetails": it.get("topicDetails"), "processingDetails": it.get("processingDetails"),
               "suggestions": it.get("suggestions")}
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
