# Story pull: make readers want the next panel, honestly

Plate 23 shows the shape. Readability comes first: a technique that
confuses the reader is never worth the pull it adds.

## The seven rules, each with its test

| Rule | Test (who checks) | Source |
|---|---|---|
| Hook by panel 3: a disturbance or a specific question in the first screen (~1280 px at 800) | first-read audit: "what is wrong or at risk?" answered from panels 1-3 alone (auditor) | notes 3.2, 3.12 |
| A want the reader feels: lead, want and price are clear by the first third | age-10 retell names who wants what (auditor); `story_check.py` | notes 3.3, 4.1 |
| Stakes rise: each stage makes losing cost more than before | beat sheet: every stage names what is lost if the lead fails (writer, checked by auditor) | notes 3.10, 4.9 |
| Payoff or reversal every 3-6 panels: a reveal, a laugh, a choice, a reversal | segment plan: `payoff` text on at least one panel in every run of 6 (`story_check.py --pull` counts) | notes 3.6, 4.9 |
| Open loops, fairly: at most 2-3 open questions at once; every setup pays off; a hint comes before every reveal | thread ledger: each loop has an opening panel and a closing panel (writer); `story_options.py` refuses >3 | notes 3.14, 4.8 |
| Every segment ends pulling (v1.6.0, owner: "hooked all the time, wanting to know what's next"): the last panel of each segment but the last rises (`tension: up`), raises or sharpens a question (`hook`, or `pull_next`: the question the reader now wants answered, in one line), or pays something off that opens the next step (`payoff`) | `story_check.py --pull` fails SEGMENT-NO-PULL on a segment that ends flat and settled; the first-read auditor checks that `pull_next` is really what a reader asks | inferred from the drop-off advice in notes 3.6, 3.14 |
| Earned cliffhanger: the last panel follows from facts already shown and raises the cost of a choice | last-3-panels check: is the event visually clear, is it caused, will it be honoured next episode? (auditor) | notes 3.8-3.11 |

## Tension and release

Tension climbs in waves. After each peak, give the reader a release
panel: a quiet reaction, a laugh, a wide shot with a longer gap. A
peak with no release tires readers; release with no new peak bores
them. Mark `tension: up|release|hold` per panel in the plan; after three
`up` panels the next one must release (`story_check.py --pull`
fails four in a row). Mark `hook: true` on a panel in 1-3, and
`cliffhanger` + `cliff_fact` on the last panel.

## Where these techniques harm clarity or trust (do not)

- A cliffhanger made of confusion (who was hit, where are we, who
  spoke) is a readability fail, not suspense.
- False danger undone next episode, a fake reveal, or a swapped
  character break trust more than a soft ending (notes 3.8-3.11).
- Withholding the episode's own payoff to force a next click leaves
  the episode unsatisfying (note 3.9). Close the episode's question;
  open a new one.
- More than 3 open loops at once reads as lost, not curious.
- Slow mystery works only with strong characters and a clear want
  (note 5.3); otherwise readers leave.

## Satisfaction check (end of every episode)

Answer in one line each in the blind audit: what rose, where it
released, what the reader feels on the last panel, and what question
pulls them to the next episode. An empty answer is a FAIL.

## The story decides the words; the lettering never cuts them (v1.6.0)

Never shorten a line, drop a beat or compress a narration because a
balloon or a panel is small. A line that is too long for one balloon is
chained word for word (`letter.py chain`, references/lettering-looks.md);
a chain that does not fit one panel moves on to the next panel; a
scene that needs more panels gets them (the episode length flexes,
references/episodes-division.md). Cut words only when the story is
better without them, never to fit a container.

