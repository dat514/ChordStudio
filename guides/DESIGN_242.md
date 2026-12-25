# Score and transport redesign (2.4.2 TEST)

Reference: the user's photographed music tool, not a SaaS dashboard. Broad dark playback strip above a light, flat lead sheet. Text is aligned to the left of its measure, section labels read horizontally. Accent is reserved for the playback position; the artwork supplies the visual personality. No decorative gradients or individual dashboard cards.

Light tokens: paper #FFFFFF, canvas #F1F3F1, ink #202724, rule #CCD3CF, cue #276B5B, transport #252C29. Dark equivalent: #222927 paper, #1A211E canvas, #F0F4F0 ink, #45514B rule, #83CFB5 cue. Segoe UI Variable / Segoe UI for labels, regular-weight large chord symbols; tabular time numbers.

```
 Library | [ video / cover ]  Track title, tempo, key, current / next
         |                    Waveform + transport
         | Score tools -------------------------------------------
         | Intro  | F#     | G#     | A#m    | C#     | chord guide
         | Verse  | ...                           ... |
```

Review: a dark blue statistics dashboard was the generic treatment and made the grid subordinate. Replace it with a single media strip and flatter score; retain precise beat targets with subtle beat rules, not large individual cards. Keep both themes, keyboard focus, responsive layout, reduced motion. No geometry that retimes or invents beats. Existing song data remains read-only unless the user explicitly edits or reanalyzes it.
