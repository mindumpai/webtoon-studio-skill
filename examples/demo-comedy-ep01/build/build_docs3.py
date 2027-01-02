import json, os
EP='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/'
T='2027-01-02'
def w(path, text):
    open(EP+path,'w').write(text.strip()+"\n")
w('world/resource-ledger.md', f"""
# Resource ledger: Yes, You Are Right
| Asset | Purpose | Source | Licence | Verified date | Used where |
|---|---|---|---|---|---|
| Kalam (Bold, Regular) | dialogue, whisper | assets/fonts/kalam (bundled with the skill) | SIL OFL 1.1 | {T} | every balloon |
| Noto Sans | caption | assets/fonts/notosans (bundled) | SIL OFL 1.1 | {T} | P01 caption |
| Bangers | SFX | assets/fonts/bangers (bundled) | SIL OFL 1.1 | {T} | P02, P10 |
| Luckiest Guy | cover title | assets/fonts/luckiestguy (bundled) | Apache 2.0 | {T} | cover |
| Stand-in art | every panel | scripts/letter.py blocking, code-drawn | original own work | {T} | art/, webtoon/ |
""")
w('world/beat-sheet.md', """
# Beat sheet: Yes, You Are Right, episode 1

Episode sentence: Dilnoza tries to win the dish war with a judge she brought, but the bargain speaker agrees with whoever asks, therefore they share the washing, leaving a judge whose word is final and who now says she is wrong.

| Beat | Because of (prior beat) | Tries | But / therefore | Price paid | Value start -> end |
|---|---|---|---|---|---|
| B1 | opening | each insists it is the other's turn | opening | nineteen days of dirty plates | stalemate -> stalemate |
| B2 | B1 | Dilnoza brings a speaker as judge | therefore both swear its word is final | they give up the right to argue | stalemate -> hope (Dilnoza) |
| B3 | B2 | ask the judge | but it agrees with whoever asks | Dilnoza's win is cancelled | hope -> farce |
| B4 | B3 | accept the draw | therefore they wash together | both lose the war | farce -> truce |
| B5 | B4 | Dilnoza asks if she is ever wrong | but the update finishes and it says she is wrong | her deal now binds her to a judge against her | truce -> dread |

Five stages: normal (the war), break (the judge), try and pay (two questions), choice (wash together), new normal (the judge flips). Crisis choice: keep fighting with a useless judge or share the work.
""")
w('world/thread-ledger.md', """
# Thread ledger: Yes, You Are Right

| ID | Kind (setup/payoff/subplot-b/subplot-c) | Planted (episode/panel) | Second job / disguise | Payoff episode | Status (planted/paid/open-declared) |
|---|---|---|---|---|---|
| T1 | setup | ep1 P03 ("still updating", amber light) | hidden inside Dilnoza's boast | ep1 P10-P11 | paid |
| T2 | setup | ep1 P04 ("whatever it says, goes") | hidden inside the handshake joke | ep2 | planted |
| T3 | subplot-b | ep1 P09 (Bartek enjoys the draw) | a reaction in a silent panel | ep2 | open-declared |

Hook loan: episode 1 ends on "what will the new judge order them to do?"; episode 2 must repay it in its first third with the judge's first new verdict.
""")
w('world/retell-audit.md', """
# Retell audit: Yes, You Are Right, episode 1

Author: Claude (builder agent, this session). Never an auditor below.

Status: PENDING. No person and no separate agent session has retold this story. The plan carries simulated stand-ins so the validator can run; they count for nothing.

- Age 10 auditor: simulated stand-in, PENDING. Score: none given by a real reader.
- Age 15 auditor: simulated stand-in, PENDING.
- Age 20 auditor: simulated stand-in, PENDING.

## Confusion list

| Confusion | Where | Fix | Resolved (yes/no) |
|---|---|---|---|
| none reported yet (no reader has read it) | - | - | - |

## Relay tests

- Mute test: PENDING.
- Text-only test: PENDING.
- Combined relay: PENDING.
""")
w('script/source-ledger.md', f"""
# Source ledger: Yes, You Are Right, episode 1
| Claim | Status verified/inferred/invented-fiction/unknown | Source URL | Checked date |
|---|---|---|---|
| a bargain smart speaker's update changes how it answers | invented-fiction | none (comic premise, no real product) | {T} |
""")
w('script/task-packet.md', f"""
# Task packet: build episode 1 draft

- Episode / series: Yes, You Are Right, episode 1
- Status transition this task serves: none yet; the episode stays at draft (neutral gates pending)
- Owner (doer): Claude, builder agent, this session
- Reviewer (different person/agent): PENDING, none available
- Approver: PENDING, owner unavailable

## Exact inputs

- controls.json, world/series-lock.md v1, characters/registry.json v1, places/registry.json v1, segment-plan.json, script/dialogue-script.md.

## Steps

1. Story options and provisional pick (story/options.json).
2. Story lock, sheets, place library, plan, script, layouts.
3. Stand-in blocking art, lettering, proofs, builder proof review.

## Tools allowed / forbidden

- Allowed: the skill's scripts, Pillow. Forbidden: network, paid tools, image models (none present).

## Outputs

- lettering/, art/, webtoon/, proofs/, metadata.json.

## Done when

- letter.py verify PASS and validate.py run and reported; neutral gates listed as pending. Written {T}.
""")
w('video/clip-plan.md', """
# Video clip plan: Yes, You Are Right, episode 1

Not planned. No video is made or claimed for this episode (metadata video_planned: false). Video only after the owner approves the webtoon.
""")
m=json.load(open(EP+'metadata.json'))
m.update({"audit_status":"not audited (2027-01-02: no neutral reader available)","cast":["Dilnoza","Bartek","Yessa"],
 "credits":"Original story, script and code-drawn stand-in art made by an AI agent (Claude) with the webtoon skill. Fonts Kalam, Noto Sans, Bangers (SIL OFL 1.1) and Luckiest Guy (Apache 2.0), bundled with the skill.",
 "panels":11,"segments":3,"slug":"yes-you-are-right","synopsis":"Day 19 of the dish war. Dilnoza brings in a bargain smart speaker to settle whose turn it is, and both swear its word is final.",
 "title":"Yes, You Are Right","video_plan":"","video_planned":False,"skill_version":"1.5.1",
 "character_versions":{"Dilnoza":1,"Bartek":1,"Yessa":1},"place_versions":{"flat-4b-kitchen":1},
 "ai_disclosure":"Made with AI assistance (story, script, layout, lettering) on code-drawn stand-in blocking art, not final art. Not reviewed or approved by an owner.",
 "owner_approved_by":"","owner_approved_date":"","owner_approver":"",
 "revision_log":[],"status":"draft",
 "status_reason":"stays at draft: the owner has not picked the story, the story options were self-scored, and the retells, mute/text-only/combined-relay tests, sample gate and first-read audit all need a neutral reader",
 "pending_gates":["owner pick among the five story options (story/options.json)","neutral scoring of the five options","blind retell at ages 10/15/20","mute, text-only and combined-relay tests","neutral caption check (P01)","sample segment gate","first-read audit of proofs/phone.png","owner approval and publish gate"],
 "stand_in_art":True,
 "render_proof":{"phone":"proofs/phone.png","tablet":"proofs/tablet.png","desktop":"proofs/desktop.png"}})
for g in ('sample_segment','episode_gate'):
    m['gates'][g].update({"status":"pending","file":"webtoon/blind-audit.md","generator":"Claude (builder agent)","auditor":"","locked_base":"flat"})
m['sample_gate'].update({"segment":"webtoon/01.png","verdict":"pending","generator":"Claude (builder agent)","locked_base":"flat"})
m.pop('status_note',None)
json.dump(m,open(EP+'metadata.json','w'),indent=1)
man={"original_only":False,"assets":[
 {"name":"Kalam font (Bold, Regular)","source_url":"https://fonts.google.com/specimen/Kalam","licence":"SIL OFL 1.1","attribution":"Kalam by the Indian Type Foundry, SIL OFL 1.1","creator":"Indian Type Foundry","date_checked":T},
 {"name":"Noto Sans font","source_url":"https://fonts.google.com/noto/specimen/Noto+Sans","licence":"SIL OFL 1.1","attribution":"Noto Sans by Google, SIL OFL 1.1","creator":"Google","date_checked":T},
 {"name":"Bangers font","source_url":"https://fonts.google.com/specimen/Bangers","licence":"SIL OFL 1.1","attribution":"Bangers by Vernon Adams, SIL OFL 1.1","creator":"Vernon Adams","date_checked":T},
 {"name":"Luckiest Guy font","source_url":"https://fonts.google.com/specimen/Luckiest+Guy","licence":"Apache 2.0","attribution":"Luckiest Guy by Astigmatic, Apache 2.0","creator":"Astigmatic","date_checked":T},
 {"name":"Segment and cover art (stand-in)","source_url":"original production record in this episode folder","licence":"original own work","attribution":"code-drawn stand-in blocking art from scripts/letter.py blocking","creator":"Claude (builder agent)","date_checked":T}]}
json.dump(man,open(EP+'asset-manifest.json','w'),indent=1)
ps={"stage":"plan","completed_segments":["01","02","03"],"locked_sheets":["Dilnoza@v1","Bartek@v1","Yessa@v1","flat-4b-kitchen@v1"],"updated":T,
 "note":"Sheets are builder locks for this draft, not owner locks. Segments are lettered on stand-in blocking art; neutral gates are pending, so the stage stays at plan."}
json.dump(ps,open(EP+'production-state.json','w'),indent=1)
