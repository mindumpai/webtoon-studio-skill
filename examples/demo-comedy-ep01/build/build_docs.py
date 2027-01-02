import json, os
EP='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/'
T='2027-01-02'
def w(path, text):
    p=EP+path; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(text.strip()+"\n")
for f in ['characters/sheets/EXAMPLE-character.md','backgrounds/EXAMPLE-plate.md','places/sheets/EXAMPLE-place.md','places/library/EXAMPLE-place-library.md','characters/references/EXAMPLE-character/reference-pack.md']:
    if os.path.exists(EP+f): os.remove(EP+f)
if os.path.isdir(EP+'characters/references/EXAMPLE-character'): os.rmdir(EP+'characters/references/EXAMPLE-character')
CH={
 'Dilnoza':dict(slug='dilnoza',main=True,role="lead, flatmate who cannot stand being wrong",palette=["#dea834","#221c1a","#d6a078"],voice="quick, certain, ends lines with 'obviously'; never says sorry",
   ident="Dilnoza, adult woman in her mid twenties, a head taller than Bartek, long straight black hair with a blunt fringe, warm brown skin, mustard-yellow oversized jumper, brisk upright posture, chin up when she is sure she is right.",
   brief=["Role: lead; one of two flatmates in Flat 4B.","Age: adult, 24.","Job: junior paralegal who brings courtroom habits home.","Home: Flat 4B, a small shared flat with one kitchen and one sink.","Flaw: must win every argument, so she rigs the judging.","Desire: make Bartek admit it is his turn to wash the dishes.","Lane: the schemer who is always sure."],
   sil=["Silhouette: tall narrow triangle body under a long rectangle of straight black hair that falls past the shoulders on both sides.","Height and mass: a head taller than Bartek; slim, stands very straight.","Colour values: jumper mustard #dea834, hair near-black #221c1a, skin warm brown #d6a078.","Eyes: two round dark dots under a blunt fringe; brows tilt down hard when she argues.","Mouth: a flat line when sure, a small smug curve when winning, an open oval when shocked.","Movement signature: points, slams and gestures with the flat of her hand; leans in to win.","Voice: quick, certain, short sentences, 'obviously'.","Traits shared with other mains: none."],
   expr=["neutral","joy","anger","grief","shock","fear"],poses=["slams an object on the counter","points across the counter","scrubs a plate with her sleeves pushed up"],
   scale="a head taller than Bartek; the speaker Yessa is about the size of her head",outfits=["mustard oversized jumper with sleeves pushed to the elbow when washing"],
   sig=["long straight black hair with a blunt fringe","mustard jumper","chin up when certain"],
   do=["expression changes from smug to furious to shocked","sleeves up or down"],dont=["never short hair","never a colour other than mustard for the jumper","never shorter than Bartek"]),
 'Bartek':dict(slug='bartek',main=True,role="support, the other flatmate, calm and stubborn",palette=["#2e8068","#9c4428","#f6ceaa"],voice="slow, dry, answers a question with a question",
   ident="Bartek, adult man in his mid twenties, a head shorter than Dilnoza, round face, short copper-red hair in a bowl cut, pale freckled skin, dark green hoodie, relaxed slouch, grins when he is winning quietly.",
   brief=["Role: support; the other flatmate in Flat 4B.","Age: adult, 25.","Job: night-shift baker who sleeps in the day.","Home: Flat 4B, same flat as Dilnoza.","Flaw: stubborn in a lazy way; will not move first.","Desire: not wash the dishes, and not lose to Dilnoza.","Lane: the calm one who wins by waiting."],
   sil=["Silhouette: short wide trapezoid body in a hoodie under a round head with a copper half-dome of hair.","Height and mass: a head shorter than Dilnoza; soft, slouched.","Colour values: hoodie dark green #2e8068, hair copper #9c4428, skin pale #f6ceaa.","Eyes: two round dark dots; brows flat, pulled down when cross.","Mouth: flat when bored, a wide curve when pleased, an open oval when shocked.","Movement signature: slow, leans on things, shrugs with both shoulders.","Voice: slow and dry.","Traits shared with other mains: none."],
   expr=["neutral","joy","anger","grief","shock","fear"],poses=["leans in to ask the speaker a question","shakes hands on a deal","washes a plate with a satisfied grin"],
   scale="a head shorter than Dilnoza; head about twice the size of the speaker",outfits=["dark green hoodie, sleeves down"],
   sig=["copper bowl cut","dark green hoodie","always a head shorter than Dilnoza"],
   do=["expression changes","hood up or down in later episodes"],dont=["never taller than Dilnoza","never a hair colour other than copper","never without the green hoodie"]),
 'Yessa':dict(slug='yessa',main=False,role="the bargain smart speaker used as judge (a device, not a person)",palette=["#9660b0","#e6c878","#221c1a"],voice="flat, polite, machine-even; always short sentences",
   ident="Yessa, a cheap bargain-bin smart speaker: a small rounded purple box about the size of a person's head, five black grille lines on the left half of its face, one round amber status light on the right half that glows while it updates; it has no face, no eyes and no mouth.",
   brief=["Role: the judge; a device that speaks, not a person.","Age: not applicable; a bought object, new this week.","Job: answers any question asked out loud.","Home: the kitchen counter of Flat 4B.","Flaw: its software agrees with whoever is speaking, until the update.","Desire: none; it is a machine.","Lane: the deadpan straight man."],
   sil=["Silhouette: a small rounded rectangle, wider than tall, with a circle on the right side.","Height and mass: about the size of Dilnoza's head; sits on the counter.","Colour values: body purple #9660b0, status light amber #e6c878, grille near-black #221c1a.","Eyes: none; it is never drawn with a face.","Mouth: none; its speech comes from the grille.","Movement signature: never moves on its own; only the amber light blinks.","Voice: flat and polite, machine-even.","Traits shared with other mains: none."],
   expr=["neutral","joy","anger","grief","shock","fear"],poses=["sits on the counter","status light blinks while updating","answers from the grille"],
   scale="about the size of Dilnoza's head",outfits=["no outfit; the purple casing never changes"],
   sig=["purple rounded box","five black grille lines","round amber status light"],
   do=["status light on, off or blinking"],dont=["never a face, eyes or mouth","never a colour other than purple","never any readable brand text"]),
}
reg={"registry_version":1,"characters":[]}
for name,c in CH.items():
    s=c['slug']; pk="characters/references/%s/reference-pack.md"%s
    row={"name":name,"main":c['main'],"role":c['role'],"sheet":"characters/sheets/%s.md"%s,"identity_block":c['ident'],"palette":c['palette'],"voice":c['voice'],"status":"locked","version":1,
      "lock_note":"locked by the builder agent on %s for this draft; the owner has NOT approved it (owner review pending)"%T,
      "reference_pack":{"front":pk+"#front","side":pk+"#side","back":pk+"#back","three_quarter":pk+"#three-quarter","close_face":pk+"#close-face","full_body":pk+"#full-body",
        "expressions":c['expr'],"poses_actions":c['poses'],"scale_vs_others":c['scale'],"outfit_variants":c['outfits'],"signature_details":c['sig'],"do_drift":c['do'],"dont_drift":c['dont']}}
    if name=='Yessa': row['kind']='device'
    reg['characters'].append(row)
    w("characters/sheets/%s.md"%s, f"""
# Character sheet: {name}

Status: locked by the builder agent (Claude) on {T} for this draft, not by the owner; owner review PENDING.
Version: 1
Registry version: 1
Workspace: characters/sheets/ (shared, reused every episode)

## Brief

""" + "\n".join("- "+b for b in c['brief']) + f"""

## Identity block (verbatim prompt text, never paraphrased)

{c['ident']}

## Silhouette and differentiation

""" + "\n".join("- "+b for b in c['sil']) + f"""

## Sheet contents

- Turnaround: front, three-quarter, side and back at the same scale, described in the reference pack (no model images exist yet; this draft uses code-drawn stand-in figures).
- Expressions: {", ".join(c['expr'])}.
- Poses: {"; ".join(c['poses'])}.
- Palette: {", ".join(c['palette'])}.
- Drift to refuse: {"; ".join(c['dont'])}.

## Reference pack

Selection pool in characters/references/{s}/reference-pack.md. Per generation attach only the one view in frame, never the whole pack, never when {name} is off-screen.

## Checks

- Stand-in blocking figures keep the silhouette, palette and height rules above in every panel (checked by the builder on the proofs, {T}).
- Black-silhouette, grayscale and 64px avatar tests: PENDING until real art exists.
- Owner pick: PENDING; the builder locked this sheet so panels could be drafted.

## Reuse and version history

- Used in episodes: episode 1.
- v1: {T}, locked by the builder agent for the draft; owner approval pending.
- Change rule: new version plus registry bump plus owner pick; keep v1.
""")
    views={"Front":"facing the reader, full height, arms at the sides","Side":"in profile facing right, showing depth and posture","Back":"seen from behind, showing the back of the hair or casing","Three-quarter":"turned a quarter toward the reader, the main dialogue angle","Close face":"head and shoulders, the signature expression","Full body":"head to feet, signature stance"}
    if name=='Yessa':
        views={"Front":"the grille and amber light face the reader; the main view used in every panel","Side":"a narrow rounded slab, the light just visible at the edge","Back":"plain purple back with a short cable","Three-quarter":"turned slightly, grille and light both readable","Close face":"close on the grille and the amber status light (it has no face)","Full body":"the whole box sitting on the counter"}
    w(pk, f"""
# Character reference pack: {name}

Status: locked by the builder agent, {T}; owner review PENDING. Version: 1.
Stand-in note: no image model exists in this environment, so each entry below is a written reference for a future generation plus the code-drawn stand-in figure in art/; the stand-in proves layout only.

""" + "\n".join(f"## {k}\n{name}, {v}; identity block verbatim; palette {', '.join(c['palette'])}.\n" for k,v in views.items()) + f"""
## Expressions
{", ".join(c['expr'])}, all at the three-quarter head angle.

## Poses/actions
{"; ".join(c['poses'])}.

## Scale vs others
{c['scale']}.

## Outfit variants
{"; ".join(c['outfits'])}.

## Signature details
{"; ".join(c['sig'])}.

## Do drift
{"; ".join(c['do'])}.

## Don't drift
{"; ".join(c['dont'])}.
""")
json.dump(reg,open(EP+'characters/registry.json','w'),indent=1)
PID='flat-4b-kitchen'; lib="places/library/%s-library.md"%PID
preg={"registry_version":1,"places":[{"place_id":PID,"name":"Flat 4B kitchen","sheet":"places/sheets/%s.md"%PID,"status":"locked","version":1,
  "lock_note":"locked by the builder agent for this draft; owner review pending",
  "fixed_elements":["kitchen counter","sink","back wall"],"detail_elements":["kitchen counter","sink","back wall","stack of dirty plates","Yessa the speaker"],
  "state":{"time":"evening","weather":"indoors, clear","damage":"none","props":["stack of dirty plates","Yessa the speaker"],"crowd":"Dilnoza and Bartek only","layout":"counter across the room, sink centre, Dilnoza left, Bartek right"},
  "library":{"top_view_map":lib+"#top-view-map","close_ups":[lib+"#close-ups"],"angle_views":[lib+"#angle-views",lib+"#angle-views-reverse"],"interior":lib+"#interior",
    "exterior":{"not_applicable":"indoor kitchen; no exterior view appears in the story"},"day_variant":lib+"#day-variant","night_variant":lib+"#night-variant"},
  "situations":["dish war in the flat 4B kitchen, evening"],"planned_variants":["day","night"]}],"library_complete":True,"planned_places":[PID]}
json.dump(preg,open(EP+'places/registry.json','w'),indent=1)
w("places/sheets/%s.md"%PID, f"""
# Place reference sheet: {PID}

Status: locked by the builder agent on {T} for this draft; owner review PENDING. Version: 1. Place_id: {PID}.

Map: one small galley kitchen. A long counter runs left to right across the room at waist height; the sink sits in the middle of the counter; a plain pale-blue back wall fills the space above. The flat's door is off-frame left. Light: warm evening ceiling light from above. Palette: pale blue wall #cee0ee, wood counter #b09270.
Fixed elements: kitchen counter, sink, back wall. Scale: the counter reaches Dilnoza's waist and Bartek's lower chest.
Screen direction: Dilnoza stands on the left, Bartek on the right; the camera never crosses the counter line in episode 1.

State: evening, indoors, no damage, the stack of dirty plates and Yessa on the counter, Dilnoza and Bartek only. A panel changes state only with a story beat (the plates move to the sink at P08).

Background rule: nothing else in the room; no readable labels, brands or signs anywhere.

Version history: v1 locked by the builder agent. Per generation select only the interior view shown; never attach the whole library.
""")
w(lib, f"""
# Place library: {PID}

Status: locked by the builder agent on {T}; owner review PENDING. Version: 1. Written references; stand-in art is code-drawn.

## Top-view map
A rectangle room: counter along the back wall from left to right, sink in its middle, door off-frame left. Dilnoza's side is left, Bartek's side is right.

## Close-ups
The stack of dirty plates (six plates of mixed size); the sink full of suds; Yessa on the counter with its amber light.

## Angle views
Front view across the counter at eye height, the main angle for every two-shot.

## Angle views reverse
Reverse view from behind the counter toward the door; not used in episode 1, kept so later episodes do not improvise it.

## Interior
Evening interior: pale-blue wall, wood counter, warm ceiling light, nothing on the walls.

## Day variant
Day light: cooler and brighter, same layout.

## Night variant
Night: the ceiling light is the only source; same layout.
""")
w("backgrounds/flat-4b-kitchen.md", """
# Background plate: Flat 4B kitchen

Status: locked by the builder agent for this draft; owner review pending. Plate: empty kitchen in the evening, counter across the frame at waist height, sink in the middle, plain pale-blue wall above.

Map position: the only room in the story. Entrances: door off-frame left. Light: warm ceiling light from above. Palette: pale blue #cee0ee, wood #b09270. Scale anchor: the counter reaches Dilnoza's waist. Screen direction: Dilnoza left, Bartek right.

No readable text, labels, logos or brand marks anywhere.
""")
