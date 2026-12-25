#!/bin/bash
# usage: w.sh "Title" -> prints wikitext (follows redirects)
python3 -I -c '
import sys,json,urllib.request,urllib.parse
t=sys.argv[1]
u="https://en.wikipedia.org/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&titles="+urllib.parse.quote(t)
r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-bot/0.1"})))
p=r["query"]["pages"][0]
print(p.get("title"),file=sys.stderr)
print(p["revisions"][0]["slots"]["main"]["content"] if "revisions" in p else "MISSING")
' "$1"
