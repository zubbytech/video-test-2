## Agent skills

### Issue tracker

Issues and specs are tracked as GitHub issues in `zubbytech/video-test-2`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## YouTube research

Eleven skills from `Mohcen56/ytb-research-skills`, for the channel described in `brand/BRAND.md`.

| Task | Skill |
|---|---|
| Save video links to the ideas table | `youtube-research` |
| Full written analysis of one video | `analyse` |
| The creator's goals, voice and competitors | `about-me` |
| Audience and content mix | `bullseye` |
| Analyse a whole channel | `channel-analysis` |
| What is working in the niche this week | `outlier-pulse` |
| When and why a channel took off | `breakout-detector` |
| Hooks and intros | `hook-machine` |
| Write or fix a script | `script` |
| Study a batch of videos | `study` |
| Why one video worked | `video-breakdown` |

- `youtube-research` is the pack's `research` skill, renamed. `research` here is a different skill, for looking up facts in primary sources: use that one for case facts.
- The channel has two looks: the dark photo style (`brand/BRAND.md`) and the cartoon style (`brand/CARTOON-STYLE.md`). Ask which one before starting a video.
- The cartoon style's host is the owner's own character. His art is in `brand/characters/`, and `brand/cartoon/hero.py` builds his poses from it. Never redraw him from scratch and never edit `main-character.png`.
- Read `brand/BRAND.md` and, if it exists, `brand/about_me/` before any script, hook or strategy work. `BRAND.md` wins over the skills: videos run 10 to 20 minutes, not under 5; no jokes about victims or families; every alleged claim is marked; no hook or asterisk the video doesn't answer.
- Without Canva, keep the ideas table in `research/ideas_table.md` and each analysis in `research/<video id>/analysis.md`.
- Where `tools/yt.py` can't reach YouTube, read the video or channel page with a page-reading tool: it gives the title, views and transcript. Channel pages round their view counts, so call outlier scores from them approximate. Without frames, don't describe what is on screen.
- The YouTube API key lives only in `tools/.env`. Never ask for it in chat, print it or commit it.
