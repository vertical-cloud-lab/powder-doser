# Billboard options for poster C

The poster review of 2026-12-04 ([transcript](../../../2026-12-04-poster-review-transcript.md)) asked for a message,
not a description: one full sentence that someone walking by remembers ([14:21], [17:21]). It didn't settle on one.
These are the candidates said in the meeting or written during it, set in poster C's plum column at print size, above
the same pictograph. **Since 10 Dec 2026 poster C ends its billboard with option 4's words**, as Sterling wrote them
with "could": "Our generatively prototyped **three-auger powder dispenser** could allow **chemists to go home at
night**" (Ethan on PR 227: "Change the title again from 'could be an answer to chemists' prayers' to 'could allow
chemists to go home at night'"). From 9 to 10 Dec it carried option 2 (Ethan on PR 227: "change the title to the
'answer to chemist's prayers' option from earlier on the big panel (the one presented with the 4 choices)"), with "an
answer" in place of "the answer" on 10 Dec. Before that it carried option 1, with "via **generative prototyping**"
under it from 5 Dec 2026 (in place of the title, at Sterling's request); options 2 to 4 say "generatively prototyped"
themselves, so they are shown without that line. The sheet keeps the meeting's words and is as it was made on 5 Dec;
nothing here changes the poster.

![The four options side by side](options.png)

| Option | Wording | From |
|---|---|---|
| 1 | We designed a **three-powder doser** to **run overnight** | Poster C until 9 Dec 2026: billboard B, Edison's suggestion in the earlier panel reviews (`../../panels/edison/`) |
| 2 | Our generatively prototyped **three-auger powder dispenser** could be **the answer to chemists' prayers** On poster C from 9 to 10 Dec 2026, with "an answer" on 10 Dec. The student's, word for word ([32:01]). Sterling: "I like that kind of thing, because I think there's some colloquial way of describing it" ([32:30]), and "the answer to a chemist's prayer: that idea that this is really helping chemists in a significant way" ([46:32]) |
| 3 | We **generatively prototyped** a **three-powder doser** to **run overnight** | Sterling's start on one, "We generatively prototyped a versatile powder dispens[er]..." ([19:59]), finished with option 1's ending |
| 4 | Our generatively prototyped **three-powder doser** could let **chemists go home at night** | Sterling's PR 227 comment of 21:54 UTC, written during the meeting: "Our generatively prototyped multi-doser for powders allows chemists to go home at night". Here "could let" in place of "allows", because the doser isn't built yet, and "three-powder doser" as in option 1. **Its ending is on poster C since 10 Dec 2026**, as "…three-auger powder dispenser could allow chemists to go home at night" |

What the meeting said to weigh:
- **The term.** Every candidate in the meeting used "generatively prototyped": Sterling is starting to use
  "generative prototyping" for prompting the whole prototype (CAD, simulations, electronics, tests), not only CAD
  ([19:20]-[19:59]). Option 1 doesn't use it, so on the poster "via generative prototyping" sits under it, where the
  title's "Generative prototyping" moved when the title went (5 Dec 2026).
- **The hook.** The single-auger poster's billboard ("AI agents helped us design the best powder dispenser (maybe),
  but engineers still have job security") worked because it has a hook, and a passer-by can tell at once whether
  agents or powder dosing are relevant to them ([17:33]-[17:54], [21:19]).
- **Honesty.** Options 2 and 4 hedge with "could"; options 1 and 3 state a goal ("to run overnight"). The status line
  "Design only · not yet built or tested" is no longer under the billboard (Sterling on PR 227, 5 Dec 2026: no need for
  "not built yet"); the pictograph's "can continue overnight" ("would" until Ethan's change of 9 Dec 2026) marks the night run as
  something the design is for.
- **Length.** At 125 pt, options 1 and 3 take three and four lines; options 2 and 4 take five and start higher in the
  column.

To try another wording, add it to `OPTIONS` in [`../billboard_options.py`](../billboard_options.py) and run
`python billboard_options.py` from `landscape-c/` (it was written while option 1 was on the poster; re-run now, option 1
comes out without its via line). To put one on the poster, set `BILL` in
[`../make_poster.py`](../make_poster.py) and rebuild as in [`../README.md`](../README.md); a billboard longer than
three lines also needs `BILL_LINES` set to its number of lines (it then starts higher; the pictograph stays put) and
its type size checked in `poster_portrait()`.
