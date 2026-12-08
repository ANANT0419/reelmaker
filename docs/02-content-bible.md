# Content bible: how every episode is made

## The niche
Real, little-known places, objects, inscriptions and stories, mostly from Indian heritage at first, each told as **one sharp mystery in 45–60 s**, with honest labels on fact vs legend.

## Formats (rotate these so the feed never feels templated)
| Format | Hook shape | Example angle (ours, not theirs) |
|---|---|---|
| **impossible-but-real** | "This X wasn't built, it was…" | Kailasa, carved top-down from one rock |
| **hidden-once-a-year** | "You can only see this on one day" | festivals, rituals, solar alignments |
| **name-decoder** | "This place's name is a sentence" | etymology of a town, river or temple |
| **engineering-riddle** | "How did they do this without…?" | stepwells, iron pillar, temple acoustics |
| **lost-and-found** | "This was buried for 600 years" | excavations, rediscovered manuscripts |
| **legend-vs-record** | "The legend says X. The inscription says Y." | where myth and archaeology disagree |

## Script rules (these are checked in review, and some by code)
1. **Hook in the first 3 seconds** must contain a concrete noun plus a surprise ("a temple carved from the top down", never "you won't believe this").
2. **One subject per video.** No listicles.
3. **2.6–2.8 words per second**, 120–160 words in total. Calm, not rushed.
4. **Every line maps to a claim** in the episode's claim ledger, and the wording must match the claim's status:
   - `fact` → state it plainly
   - `tradition` → "legend says…", "devotees believe…", "the temple's story is…"
   - `estimate` → "an estimated…", "by one estimate…"
   - `contested` → turn it into the question
   `build.py` refuses to render a scene that cites no claim.
5. **A midpoint pivot** at around 45% ("But here's the part…") to reset attention.
6. **End on the open question.** No "like and subscribe", no "follow for part 2" bait.
7. **Respect for the sacred.** No jokes about deities or rituals, no meme sounds, no "bro". Wonder, not hype.

## Banned (the "cringe list")
- "Scientists are SHOCKED", "Nobody is talking about this", "They don't want you to know"
- Fake urgency, fake numbers, "99% of people don't know"
- Presenting a legend as fact, or mocking a belief as "just a myth"
- AI images passed off as photos of a real object. When we illustrate something, the caption or description says so.
- Nationalist or communal one-upmanship ("our ancestors were better than…")
- Stolen clips. Visuals are our own AI art, licensed photos (CC/PD with credit) or our own footage.

## Visual identity (from the reference, made ours)
- Two-line title card: **line 1 white, line 2 gold**, Inter Black, phrased as a question
- Word-by-word captions, the active word in gold, mid-lower frame
- Night blue, stone and lamp-gold grade; slight vignette; slow push or pan on every shot; shots of 4–9 s
- Real photos first. AI illustration only for what cannot be photographed (a covered idol, a reconstruction, an ancient scene), and labelled.

## Topic engine (how we never run out, and never copy)
1. **Sources to mine:** Wikipedia categories (e.g. *Hindu temples in Tamil Nadu*, *Stepwells in Gujarat*, *Monuments of National Importance*), ASI monument lists, district gazetteers (`*.nic.in`), Epigraphia Indica, state tourism festival calendars.
2. **Calendar hooks:** publish a festival's story 3–7 days before it happens (Arudra Darshan, Kumbh, solstice alignments).
3. **Originality check:** before scripting, search YouTube and Instagram for the topic. If the same angle is already common, pick a different angle (format column above) or a different subject.
4. **Backlog:** keep 30+ researched topics in `topics/backlog.yaml` so a busy week never leads to a weak episode.
