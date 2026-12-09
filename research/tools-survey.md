# Tools survey: photos and research (9 Dec 2026)

Searched GitHub (stars and last push from the GitHub search API, Dec 9) and the web. Reddit threads
didn't come up in search, so this list isn't a Reddit consensus. Licence matters: we only adopt
permissive code (MIT/Apache/BSD) and openly licensed images.

## Photos: sources to add (module 3)
| Source | What it gives us | Key | Tested from here |
|---|---|---|---|
| Wikidata (`P18` image, `P373` Commons category) | The exact place's own photos, no off-topic hits | none | works |
| Openverse (`WordPress/openverse`, ~1k★, MIT, active) | One search over CC/public-domain images from Flickr, museums, Commons | free token (anonymous is throttled) | throttled anonymously; register a token |
| The Met Open Access | CC0 paintings, objects, old photos (e.g. Xuanzang portraits) | none; old `v1/search` retired Oct 2026, use `v1.1/search` | works |
| Smithsonian Open Access (`Smithsonian/OpenAccess`, 443★, CC0 data) | ~2.8M CC0 images | free api.data.gov key | not yet |
| Library of Congress (`loc.gov/photos/?fo=json`) | Historic photos, many public domain (check rights per item) | none | works |
| Europeana (`europeana/api2`) | European museums and archives | free key | not yet |
| Public Domain Image Archive (Public Domain Review), Arkivism | Curated historic images | no API (browse by hand) | – |
| `cfpramod/open-museum-mcp` (MIT, new, 16★) | One MCP search over Met, Rijksmuseum, Smithsonian… | – | too new to rely on; idea worth copying |

## Photos: picking and checking
| Tool | Use | Notes |
|---|---|---|
| CLIP / open_clip (`haltakov/natural-language-image-search`, ~1k★, MIT, shows the method on Unsplash) | Score each candidate against the `need:` text; suggest the best | CPU is fine for ~50 images; run on the Mac |
| Perceptual hash (imagehash) | Drop near-duplicates across shots and recent reels | tiny, pure Python |

## Research
| Repo | Stars | Licence | Verdict |
|---|---|---|---|
| `assafelovic/gpt-researcher` | ~31k | Apache-2.0 | Deep-research agent with cited reports. Needs an LLM API key; Claude already does this in-session, so borrow its "many sources → cited report" shape, don't run it. |
| `dzhng/deep-research` | ~20k | MIT | Simple iterative research loop; same verdict. |
| `Liyan06/MiniCheck` | 234 | Apache-2.0 | Small model that checks a sentence against a source text. Candidate for an automatic "does the source really say this?" check on each `claims:` entry. |
| `khoj-ai/khoj` | ~38k | AGPL-3.0 | AGPL; skip. |

## Other Shorts pipelines (for ideas, not to adopt)
`rushindrasinha/youtube-shorts-pipeline` (~2k★; topic discovery from Reddit/RSS/Trends),
`hassancs91/claude-faceless-shorts-creator` (Claude Code + Remotion), `igennova/ZeroCost-Shorts`,
`tsensei/OpenReels`. Ours is ahead on fact-checking and original motion graphics; the one idea worth
taking is **automatic topic discovery** (trends → leads for module 1). A forum thread on these repos says
none felt production-ready without babysitting, and one author names YouTube OAuth tokens as the main
cause of outages (we've seen that too).

## Next steps
1. Wikidata-first lookup + Commons category search in `photos.py` (no keys needed).
2. Met v1.1 + Library of Congress search (no keys).
3. CLIP ranking on the Mac (pip `open_clip_torch` in the Mac venv).
4. Keys the owner can register for free (email signup): Openverse, Smithsonian (api.data.gov), Europeana.

Sources: GitHub search API; https://petapixel.com/2026/11/27/arkivism-is-a-searchable-archive-of-more-than-four-million-free-public-domain-images/ ;
https://pdimagearchive.org/about ; https://wordpress.github.io/openverse-api/reference/api/authentication_and_throttling.html ;
https://community.openai.com/t/which-open-source-repos-handle-short-form-video-automation-best/1397628 ;
https://www.indiehackers.com/post/show-ih-i-automated-3-youtube-channels-with-github-actions-heres-the-full-stack-c73d2096f9
