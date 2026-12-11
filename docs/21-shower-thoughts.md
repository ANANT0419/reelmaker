# Shower thoughts: the wit bar (Dec 11, shower-thoughts chat)

Owner's ask (Dec 11): a segment of witty "brain farts", the thoughts you get in the shower ("drill straight
down from here: where do you come out?"), turned into animated reels. "Last time the ideas were cringe or
very general. We have to be the top percentile."

Status: study done, rubric done, 150 candidates written and filtered, **15 shortlisted for the owner's
yes** (bottom of this page). No episode YAML and no render code until the owner picks.

## 1. What the top of the genre actually does (studied, Dec 11)
Data: public Shorts pages of 22 channels, 900 Shorts, views vs the channel's own median
(`research/showerthoughts/genre-shorts-2026-12-11.csv`, tool `research/showerthoughts/chans.py`).

| Channel (subs) | Median Short | What their breakouts have in common |
|---|---|---|
| **@Shekhaaar** (713K, India) | **2.4M** | India is the subject, a map animates the idea. "When India was an island" 35M (14.6x), "No one wants this land" 22M, "India's hidden border in the sea" 18M, "Through India at the speed of light" 14M. His *generic* science ones flop: "Why is the ocean salty" 0.1x, "How the internet works" 0.1x, "Solar system compared to India" 0.3x. |
| **@RealLifeLore** (7.9M) | 327K | Corrects a picture in your head, with a map: "Canada is WAY further south than you think" 11x, "South America is WAY further east" 9.5x, "France's longest border is with… Brazil!?" 4.6x. Topics you can check on a globe. |
| **@Vsauce** (25M) | 3.7M | Playful, personal, small and exact: "Audio palindromes" 20M, "Who said the first bad word on the Moon?" 12M, "Only one English word has this property" 10M. Never "facts", always one thing turned over. |
| @kurzgesagt, @veritasium, @SteveMould | 0.4-1.8M | One counter-intuitive mechanism, shown, not listed ("Google interview question everyone gets wrong" 7.4x). |
| @whatifscienceshow (9M) | 24K | Space "what if" with 3D renders: breakouts 40x, but the median is tiny: the format is saturated. |
| **Clones** (drill-through, antipode, "shower thoughts that will blow your mind") | 1-11K | Hundreds of near-identical Shorts. "Shower Thoughts That Will Make Your Brain Glitch 🤯 #9": 5K. Drill-through-Earth Shorts this week: 0-7K each. |

Findings
1. **The answer has to be a real, specific thing**, not "the Pacific Ocean". Antipode clones from India get
   1-66K because the answer is water. Ours has an answer: the moai (#3 below).
2. **India as the subject beats India as a viewer.** Shekhaaar's medians are 2.4M on India-subject maps; his
   non-India science sits at 0.1-0.3x. Our audience test is "would an Indian forward this to the family
   group?"
3. **Correct a mental picture, then let them check it.** RealLifeLore's best Shorts are things you can
   verify on Google Maps in 10 seconds. Checkable = shareable = comments ("I checked, it's true").
4. **Lists die.** Every "10 facts that sound fake" and "shower thoughts compilation" sits at the bottom. One
   idea per reel, turned over twice.
5. **The "🤯 did you know" voice is the cringe marker**, not the topic. Vsauce takes the same kind of fact and
   says it like a friend who just noticed it.
6. **Clichés are used up** (Cleopatra/iPhone: dozens of Shorts at 5-90 views; "Oxford older than the Aztecs",
   "sharks older than trees", "Great Wall from space"). Only touch one with a genuinely new angle.

Frames for any of these: **NEEDS OWNER** only if we want frame-by-frame study (cloud downloads are blocked):
mp4s of Shekhaaar "When India was an island" and "Through India at the speed of light", and RealLifeLore
"Canada is WAY further south", in a Google Drive folder. Not needed to pick ideas.

## 2. The wit bar: good vs cringe, side by side
| Cringe / generic | Top percentile |
|---|---|
| "If you dig through the Earth from India you come out in the Pacific Ocean 🌊🤯" | "Dig straight down from Jaisalmer and you come up under a moai. Almost all of India sits on top of empty ocean, except one desert town and one island of stone heads." |
| "Shower thoughts that will blow your mind! #7" (list of 10) | One thought, two beats: "The word on your shampoo bottle is Hindi. And the man who sold it to England also opened its first curry house." |
| "Did you know India's coastline is 11,098 km? 🇮🇳" | "In 2025 India's coastline grew by 3,582 km. Not one grain of sand moved. They changed the ruler." |
| "Space is only 100 km away!" | "Space is closer to Delhi than Agra is. If your car could drive straight up, you'd be there before the chai cools." |
| "The North Star is far away 🌟" | "The North Star you see tonight left when Akbar was emperor. Or Aurangzeb. Astronomers are still arguing about which." |
| "Earth spins at 1,670 km/h!!" | "Kanyakumari is moving 270 km/h faster than Srinagar, right now, in the same direction. And you weigh a chocolate bar less down there." |
| Voice: "You won't BELIEVE this 😱" | Voice: amused, relaxed, a friend who just noticed something (CLAUDE.md narrator brief). |

## 3. The filter (every idea must pass all six; score the last four 0-3, script at 10+)
1. **True and sourced.** Every number labelled fact / estimate / contested, two sources (docs/09). Our own
   computations (distances, speeds) count as a source when the inputs are sourced; show the method.
2. **Surprising to a smart adult.** If a quiz-show regular already knows it, it fails.
3. **Specific answer** (0-3): a named place, person, object or number you can point at; not "the ocean".
4. **Second beat** (0-3): after the reveal, one more turn that re-frames it (the moai; the curry house;
   Akbar *or* Aurangzeb). No second beat, no reel.
5. **"You" or India** (0-3): it's about the viewer's body, city, kitchen, phone or map.
6. **Visual in 30-50 s** (0-3): each sentence has a visual we can make (docs/19 rule): a map move, a
   counter, a photo of the real thing. If it needs talking heads or 3D renders we can't make, it fails.
Kill also: viral clichés without a new angle; anything that needs "🤯"; anything preachy; religion claims
that can't be labelled tradition; anything we can't say plainly in under 50 s.

## 4. Candidates (150 written, 135 killed)
Kill codes: **C** cliché / done to death, **G** general (no specific answer), **S** shaky facts, **T** no
second beat, **V** hard to show, **D** done by a big channel already, **W** not surprising.

Geography and maps: dig from Delhi → Pacific (G) · dig from Jaisalmer → Easter Island (**kept #3**) · due
south of Kanyakumari (**#4**) · Indira Point (**#5**) · Delhi closer to Kabul than Mumbai (**#13**) ·
Kolkata closer to Dhaka/Thimphu/Kathmandu than Delhi (twist of #13) · Port Blair closer to Yangon than
Chennai (W, into #13) · straight north from Delhi passes Shimla and Almaty (T) · go east from Mumbai (G) ·
Srinagar same latitude as Los Angeles (T) · all of India south of Europe (S, contested borders) · Tropic of
Cancer through 8 states (C) · India at the speed of light (D Shekhaaar) · India was an island (D) ·
Bir Tawil (D) · Longwa chief's house across the India-Myanmar border (C-ish, reserve) · Navapur station in
two states (C) · Kuttanad farms below sea level (T) · Majuli shrinking (T) · Indian Railways round the
Earth 1.7 times (C) · Delhi Metro vs London Underground (S, changing) · coastline grew 48% (**#2**) ·
Marine Drive 19 km "higher" than the North Pole (reserve) · Earth as a cricket ball (**#8**) · Everest seabed
limestone + India moves at fingernail speed (D "How was India formed", reserve) · Chimborazo not Everest
(C) · Kanyakumari sunrise and sunset over sea (C) · Bay of Bengal biggest bay (W) · Indian Ocean only ocean
named after a country (W) · Ram Setu (S, religious) · Mumbai sinking (S) · ISS crosses India in 7 min (D).

Height, speed, scale: Bengaluru flat above the Burj top + Leh airport above Olympus (**#7**) · Shimla above
Kosciuszko (S, a few metres either way) · Ooty above Kosciuszko (S) · Kanyakumari vs Srinagar spin (**#6**) ·
space closer than Agra (reserve, Kármán line contested) · all Indians fit in Mumbai standing (estimate,
reserve) · whole world fits in Delhi (S) · everyone fits in a sugar cube without empty space (C) · more
trees than stars (C) · more chess games than atoms (C) · all planets fit between Earth and Moon (C) ·
total gold ever mined in a 22 m cube (C, into #11) · Indian households' gold (**#11**) · ₹1 coin costs more
than ₹1 (S, 2018 RTI only) · US stopped the penny (W for India) · 150 km/h ball reaches the batter in 0.45 s
(C) · cricket pitch is a surveyor's chain (**#9**) · UP bigger than Brazil (S, no census since 2011).

Time and sky: Polaris left under Akbar (**#10**) · Betelgeuse light from Vijayanagara times (T) ·
sunlight 8 min old (C) · Pluto hasn't finished an orbit (C) · Neptune since independence (W) · Moon
drifting away (C) · eclipses will end (C) · Earth's history as a 24 h day (C) · Cleopatra/iPhone (C) ·
Great Bath as old to Ashoka as Ashoka to us (reserve, dates loose) · Buddha vs Mohenjo-daro (S) · Kali
Yuga start date (S, tradition) · day of Brahma = Earth's age (S, religious claim) · Oxford older than
Aztecs (C) · Nalanda older than Oxford (done in 0016) · Nepal 5:45 + 3.5 h border jump (**#14**) · Assam
tea-garden time (into #14) · India's one time zone, Arunachal sunrise at 4 am (into #14) · IST meridian
through Mirzapur (T, into #14) · Zero Shadow Day (**#15**) · leap seconds (W) · GPS relativity (C) ·
day on Venus longer than its year (C).

Kitchen, body, home: shampoo is Hindi (**#1**) · pyjamas/bungalow/thug loanwords list (G, lists die) ·
chai is younger than your great-grandparents' habits (**#12**) · vada pav is a world tour (reserve) ·
chilli, potato, tomato all foreign (C-ish, into vada pav) · samosa from Central Asia (C) · rain could be
dinosaur pee (C) · you've never seen your face (C) · bananas radioactive (C) · honey never spoils (C) ·
octopus three hearts (C) · mosquito deadliest (C) · shower water footprint (preachy) · your atoms are
billions of years old (C) · gold from colliding stars (into #11) · zero was Indian (C) · chess from India
+ wheat grains (C) · snakes and ladders was Moksha Patam (W) · election ink from Mysore (T) · one-voter
booth in Gir (reserve) · PIN code digits (W) · ₹ symbol by a student (W) · Diwali NASA photo is fake
(reserve, seasonal) · Chandrayaan cheaper than a film (C) · Mangalyaan vs Gravity (C) · UPI vs Visa (news,
not a thought) · Cherrapunji wettest yet short of water (reserve) · Mumbai dabbawalas (C).

(Plus ~60 near-duplicates and weaker variants of the above, killed in drafting: other cities' antipodes,
other "X is closer to Y" pairs, other planets' days, other loanwords.)

## 5. Shortlist for the owner (15)
Score = specific + twist + you/India + visual (each 0-3). Labels per claim: **F** fact, **E** estimate,
**X** contested. Visual plan uses existing scenes (docs/19) where possible; new scenes go to the editing chat.

| # | Working title (question form) | The thought → second beat | Claims and sources | Visual plan | Score |
|---|---|---|---|---|---|
| 1 | **Why is "shampoo" a Hindi word?** | Shampoo comes from *champo*, "press, knead". → It was sold to England in 1814 by Sake Dean Mahomed from Patna, as a massage bath in Brighton, "Shampooing Surgeon" to the king. Same man opened England's first Indian restaurant (1810). | F etymology (History Today "Shampoo Empire"; Wikipedia *Shampoo*). F Brighton baths 1814, royal appointment (Wikipedia *Dean Mahomed*; RCS England library blog). X restaurant year 1809 vs 1810 (Scroll vs Wikipedia): say "about 1810". | Bottle on a shower shelf (photo) → the word dissolving into Devanagari → 1820s Brighton baths engraving (Commons) → his portrait (Commons, public domain) → restaurant advert (Commons). | 12 |
| 2 | **How did India's coastline grow 3,582 km without gaining land?** | Official coastline went from 7,516 km to 11,098 km. → Nothing moved; they measured with a finer ruler. The smaller your ruler, the longer any coast gets (coastline paradox). | F both figures (MoES Parliament answer, PIB; Survey of India note; Mongabay India May 2025). F method change (same). E finer map scale (explainers only: say "a more detailed map"). | `site_map` of the coast → animated ruler steps around Gujarat's coast with big, then small, then tiny segments while a counter climbs (new scene: **ruler_walk**, ask editing chat). | 12 |
| 3 | **Dig straight down from India. What's under you?** | Almost all of India sits opposite empty Pacific. → Except one spot: dig from the desert just west of Jaisalmer and you come up on Easter Island, among the moai. | F antipode by computation (Easter Island 27.1°S 109.25-109.45°W → 27.1°N 70.55-70.75°E, Jaisalmer district); 2nd: geodatos antipode calculator (Jodhpur → Hanga Roa 261 km), Wikipedia *Antipodes*. | `site_map` (night globe) pin on Jaisalmer → a line drilling through the globe (new: **through_earth**) → moai photos (Commons) → Jaisalmer fort photo. | 12 |
| 4 | **Sail due south from Kanyakumari. What do you hit first?** | Everyone says "Antarctica". → Almost: 3,300 km south, on the same meridian, there's one French volcanic island, Île Amsterdam, home to a few dozen researchers. | F Kanyakumari 77.54°E; Île Amsterdam 37°50′S 77°33′E (CIA World Factbook; Wikipedia). E distance by computation. | `site_map` long line down 77.5°E → photo of Île Amsterdam (Commons) → Antarctica beyond. | 11 |
| 5 | **Where is India's real southern tip?** | Not Kanyakumari: Indira Point, Great Nicobar, at 6.75°N. → In the 2004 earthquake the land there sank about 4.25 m and the lighthouse base went underwater at high tide. It's closer to Indonesia (~163 km) than to Port Blair (~555 km). | F subsidence 4.25 m (Bilham, Univ. of Colorado; Wikipedia *Indira Point*). F lighthouse 1972 (DGLL). X distance to Sumatra (163 km Wikipedia vs 150 km other): say "about 160 km". E Port Blair distance computed. | `site_map` (Kanyakumari pin → slide to Nicobar) → lighthouse photo before/after (Commons) → `site_map` distances. | 12 |
| 6 | **Is Kanyakumari faster than Srinagar?** | Earth spins Kanyakumari at ~1,660 km/h and Srinagar at ~1,390 km/h: 270 km/h apart, same direction, right now. → And the spin makes you lighter: a 70 kg person weighs about 100 g less in Kanyakumari (a chocolate bar). | F/E computed from latitude (1,674 km/h × cos lat; WGS84 normal gravity formula). Sources: NASA/USGS equatorial speed; Wikipedia *Theoretical gravity*. | Globe spinning with two speedometers (new: **speedo_pair**) → `count_field`-style scale showing −100 g. | 11 |
| 7 | **Is your Bengaluru flat higher than the top of the Burj Khalifa?** | Bengaluru sits ~920 m above sea level; the Burj tops out at 828 m (on ground ~5 m above sea level). → Leh's airport, 3,256 m, is higher than the summit of Mount Olympus (2,918 m): flights to Leh land above where the Greek gods lived. | F Burj 828 m (Emaar; CTBUH). F Leh 3,256 m (Skybrary; ch-aviation). F Olympus 2,918 m (Wikipedia; Greek sources). F Bengaluru ~920 m (Wikipedia, needs a 2nd: Survey of India toposheet). | Height scene (`height` piece in pieces.py) with sea level line: Burj beside a Bengaluru skyline, then Olympus beside Leh runway; photos of each. | 11 |
| 8 | **If Earth were a cricket ball, would you feel Everest?** | Shrunk to 72 mm, Everest is 0.05 mm high, thinner than a hair, far lower than the ball's seam. → But Earth would fail as a cricket ball: it's squashed by 0.24 mm, more than five Everests. | E computed (radius 6,371 km; WGS84 a−b = 21.4 km; ball 71.3-72.9 mm, MCC Law 4). | Cricket ball photo → zoom into seam vs a hair (new: **scale_zoom**, or a split with photos) → squashed-ball diagram. | 10 |
| 9 | **Why is a cricket pitch 22 yards?** | It's exactly one surveyor's chain (Gunter, 1620). → And an acre is one chain by ten: a strip one pitch wide and ten pitches long. Every land deed in acres is measured in cricket pitches. | F chain = 22 yd, 10 sq chains = 1 acre (Britannica *Surveyor's chain*; Wikipedia *Chain (unit)*). F 1744 Laws give 22 yd (ESPNcricinfo). X whether the pitch was *chosen* to match the chain (ESPNcricinfo argues Saxon strip-acre): say "the same length", not "because". | Pitch from above (photo) → chain links lay out → ten pitches tile into an acre on a field (new: **tile_area**). | 11 |
| 10 | **When did the light from the North Star leave?** | Polaris is ~433 light-years away (Hipparcos; Gaia ~448), so tonight's light left around Akbar's reign. → Unless a 2012 study is right (323 ly): then it left under Aurangzeb. Astronomers still disagree. And from Kanyakumari it sits only 8° above the horizon. | X distance (Hipparcos 433 ly; Turner et al. 2012 ApJL 323 ly; Wikipedia *Polaris*, Space.com). F reigns (Akbar 1556-1605, Aurangzeb 1658-1707). E elevation = latitude. | Night sky (photo) → timeline piece with two arrows landing on two Mughal portraits (Commons) → `site_map` of India with Polaris angle by city. | 12 |
| 11 | **Do Indian homes have more gold than the US Federal Reserve?** | Indian households hold an estimated ~25,000 t; the US holds 8,133 t. → More than the US, Germany, Italy, France and Russia combined (~18,700 t). Melted, it's a cube about 11 m a side. | E 23,000-25,000 t (World Gold Council via Business Standard / Business Today). F central-bank holdings (WGC World Official Gold Holdings). E cube computed. | `count_field` (icon: coin, 25,000) vs five flags → the 11 m cube beside a 3-storey house (new: **cube_scale**, or `height`). | 11 |
| 12 | **Did your great-grandparents drink chai?** | Probably not much. Mass tea drinking in India is young: in the 1930s British tea boards sent vans and free cups to make Indians drink it. → Indians took it, then made it theirs: boiled with milk and spice, which the tea boards didn't like (it used less tea). | F campaign, Indian Tea Market Expansion Board (ThePrint excerpt of Philip Lutgendorf; Lafayette College ad archive). E "picked up in the 1950s" (secondary). X boards disliking masala chai: needs Lutgendorf's paper before scripting. | Vintage tea-board ads (Lafayette archive, check rights) → `year_ring`-style timeline → photo of a chai stall today. | 10 |
| 13 | **Is Delhi closer to Kabul than to Mumbai?** | Yes: ~1,006 km vs ~1,147 km (straight line). → And Kolkata is closer to Dhaka, Thimphu and Kathmandu than to Delhi. Your mental map of "near" is drawn by borders. | F/E computed great-circle from city coordinates (Wikipedia coordinates); cross-check with a distance calculator. | `site_map` with pins and auto distances, two rings drawn on a word each. | 10 |
| 14 | **Why is Nepal 15 minutes ahead of India?** | Nepal set its clock by the sun over Gauri Shankar (86.25°E): UTC+5:45. → Further along, cross the 76 km China-Afghanistan border and your watch jumps 3.5 hours, the biggest jump on any land border. | F Nepal offset and meridian (timeanddate; Wikipedia *UTC+05:45*). F China UTC+8, Afghanistan UTC+4:30. X "biggest jump": still to confirm with a 2nd source. | `site_map` with clock faces on each country (new: **clock_pins**). | 10 |
| 15 | **Why does Bengaluru lose its shadow twice a year?** | On 24 April and 18 August at noon the Sun is straight overhead and shadows vanish (Zero Shadow Day). → Every place south of the Tropic of Cancer gets two; Delhi never gets one. (Post in April for the date.) | F dates (Indian Institute of Astrophysics via Deccan Herald, Business Standard; PIB). F Delhi north of the Tropic (computed). | Real photo of an upright pole at noon (Commons) → `year_ring` with the two dates → `site_map` with the Tropic line. | 10 |

Reserves: Marine Drive is 19 km "higher" than the North Pole (equatorial bulge, computed); the Great Bath
was as old to Ashoka as Ashoka is to us; vada pav is a world tour; the one-voter polling booth in Gir;
the fake "Diwali from space" photo (seasonal); space is closer to Delhi than Agra (Hoyle's line).

## 6. Decisions for the owner (**NEEDS OWNER**)
1. Which of the 15 to make first (suggest a batch of 5: #1, #2, #3, #5, #10).
2. Series name and look: a recurring kicker ("SHOWER THOUGHT" on the first card) or plain like the temple
   reels?
3. New scenes for the editing chat: `through_earth`, `ruler_walk`, `speedo_pair`, `tile_area`,
   `clock_pins`, `cube_scale` (the rest use `site_map`, `count_field`, `year_ring`, photos).
4. Optional: mp4s of the three reference Shorts in section 1 in a Drive folder, for a frame study.
