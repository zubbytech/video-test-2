# Story, research and script craft

## 1. Topic menu (Stage 1)
Four sections, five titles each. Every title gets one line: the hook fact + why it works on a board
(map / documents / a dramatic unphotographed moment for a vintage insert).

1. **Breaking & Recent** – real events from the last few weeks or months. Search the web first. Show the date and
   one reputable source per item. If browsing is unavailable, say so and skip this section instead of guessing.
2. **History's Turning Points** – wars, assassinations, heists, espionage, disasters, decisions that changed things.
3. **UFOs & the Unexplained** – documented sightings, radar cases, declassified files, official inquiries.
4. **Tech, AI & Money Scandals** – fraud, leaks, collapses, hacks, corporate cover-ups (fits WAYNE's AI audience).

Prefer stories with: a precise date, a place you can map, named documents, a clear turn ("everyone thought X, then Y"),
and an ending that answers or deliberately leaves one sharp question open.

## 2. Accuracy rules (non-negotiable)
- Every factual claim in the script must come from research you actually did. List sources (outlet + date + link)
  under the story details. Two independent sources for anything surprising.
- Allegations stay allegations: "accused of", "reportedly", "according to court filings". Never state a crime,
  affair, spy link or motive as fact unless a court, the person, or official findings established it.
- No invented quotes, numbers, names, dates or documents. Engine-drawn documents only show researched facts.
- If the story is contested, say what is known, what is claimed, and by whom.
- If a recent story can't be verified, tell the user and propose a verified one. Do not fill gaps with plausible fiction.
- Violence is described, not dwelt on. No gore.

## 3. Length → word count
Documentary narration runs about **150 words per minute** (ElevenLabs narrator voices at default speed):

| Length | Words | Structure |
|---|---|---|
| 60 s | 140–155 | hook, 4–5 beats, answer |
| 3 min | 430–460 | hook, 3 acts, answer |
| 5 min | 720–760 | hook, 3 acts + insert, answer |
| 10 min | 1,450–1,520 | hook, 4–5 chapters, 2 inserts |
| 20 min | 2,900–3,050 | hook, 6–8 chapters, 3–4 inserts |

For 9:16 Shorts stay ≤ 2:50 (YouTube Shorts limit 3 min).

## 4. Shape that holds attention
1. **Cold open (first 5–8 s):** the strangest true fact or the end state, with a date. ("Inside four days, the most powerful…")
2. **The question** the video will answer, stated plainly within 15 s.
3. **Setup:** who, where, why it mattered – only what the payoff needs.
4. **Escalation:** each beat raises stakes or adds a clue. Open a small loop every 45–60 s ("But that wasn't the strange part.").
5. **The turn:** the thesis beat – "It wasn't X. It was Y."
6. **The answer / the open question**, then one closing line that could be the title card.

Sentences: 8–20 words, concrete nouns, active verbs, numbers spoken as words where TTS stumbles ("nineteen fourteen" is
fine either way; write "$7.5 billion" as "seven and a half billion dollars"). Name a thing before you show it.
No "In this video", no "Let's dive in", no rhetorical filler.

## 5. Stage 3 deliverable format
1. **Story details** – key figures, timeline, locations, turning points, sources.
2. **Beat plan** – a table: sentence → beat type (REVEAL_PHOTO, NAME_TAG, DOC_FOCUS, YEAR_CARD, CONNECT, ROUTE, STAMP,
   COUNTER, THESIS, VINTAGE INSERT, NETWORK_REVEAL, TITLE_GLITCH) → what is shown.
3. **Asset list** – which images the user should supply (real people) and which you will generate or draw.
4. **Clean voiceover script** – one blockquote, pure narration, no beats, timestamps or tags. Copy-paste ready.
5. **ElevenLabs v3 version (optional)** – the same text with a few audio tags where they help:
   `[whispers]`, `[pause]`, `[serious]`, `[slow]`. Max one tag per 2–3 sentences. Tell the user to keep this out
   of `script.txt` (save the clean version there).

## 6. Voiceover options (Stage 4)
- **User records / generates:** ElevenLabs Text to Speech, a deep calm narrator voice, model Eleven v3 (or Multilingual v2),
  stability ~45–55%, speed 0.95–1.0. Download MP3, drop it in the chat / project as `vo.mp3`.
- **Generate here:** if an ElevenLabs connector is available, list voices, pick a documentary narrator, confirm credits
  with the user, then generate and save as `vo.mp3`.
- Either way save the clean script as `script.txt` next to it – timing uses it to fix spellings and as a fallback.
