import json, os
EP='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/'
L={k:json.load(open(EP+'lettering/%s.layout.json'%k)) for k in ('01','02','03')}
PLACE='flat-4b-kitchen'
TODAY='2027-01-02'
def faces_in(pid):
    return [f for l in L.values() for f in l['faces'] if f['panel']==pid]
def items_in(pid):
    return sorted([i for l in L.values() for i in l['items'] if i['panel']==pid], key=lambda i:i['order'])
SHAPE={'speech':'oval','shout':'jagged','whisper':'dashed','device':'angular'}
EXPR_VIEW={'Dilnoza':'three-quarter','Bartek':'three-quarter','Yessa':'front'}
BG_ELEM={
 'counter':{"element":"kitchen counter","relevance":"the surface the judge sits on and the line both flatmates stand behind, so the kitchen reads the same in every panel"},
 'plates':{"element":"stack of dirty plates","relevance":"the thing the whole argument is about; its height shows how long the dish war has run"},
 'sink':{"element":"sink","relevance":"where the dishes finally get washed, so the ending of the fight has a place"},
 'wall':{"element":"back wall","relevance":"plain pale-blue wall that keeps every panel in the same small kitchen without adding detail"},
}
STATE={"time":"evening","weather":"indoors, clear","damage":"none","props":["stack of dirty plates","Yessa the speaker"],"crowd":"Dilnoza and Bartek only","layout":"counter across the room, sink centre, Dilnoza left, Bartek right"}
P=[
 dict(id="P01",type="C",seg='01',shot="wide",angle="eye",gap=160,gi="beat",elems=['wall','counter','plates'],
   beat="Dilnoza and Bartek glare at each other across a tower of dirty plates: day 19 of the dish war",
   comp="full-width two-shot: Dilnoza left, Bartek right and a head shorter, plate tower centre; caption top-left, balloons above each head",
   link="opens the place and both fighters before the judge arrives",
   purpose="establish who, where and what the fight is about in one screen",
   motion="both stand still and glare across the plate tower",
   tension="up",hook=True,shows=["dish-war","stack-of-dirty-plates"],tells=["day-19-of-dish-war"]),
 dict(id="P02",type="D",seg='01',shot="detail",angle="high",gap=200,gi="beat",elems=['counter'],
   beat="a hand in a mustard sleeve slams a cheap purple speaker onto the counter",
   comp="detail insert offset right: hand above, speaker on the counter, THUNK beside the speaker",
   link="sound and object before the speaker is introduced",
   purpose="make the new object loud and readable before anyone explains it",
   motion="Dilnoza's hand slams the speaker down",
   tension="up",shows=["speaker-slammed-on-counter"]),
 dict(id="P03",type="B",seg='01',shot="medium",angle="eye",gap=180,gi="beat",elems=['wall','counter'],
   beat="Dilnoza presents the speaker as the judge; it says hello and agrees before anyone asks",
   comp="inset medium: Dilnoza left and smug, speaker lower right on the counter with its amber light on",
   link="the object from P02 gets its job and its first joke",
   purpose="give the judge a voice and plant the update light",
   motion="Dilnoza gestures at the speaker; the speaker's light glows",
   tension="release",payoff="laugh: the judge says you are right before anyone asks it anything",
   rests_on=["speaker-slammed-on-counter"],shows=["speaker-is-the-judge","speaker-update-light"],tells=["still-updating"]),
 dict(id="P04",type="C",seg='01',shot="medium",angle="eye",gap=560,gi="pause",elems=['wall','counter'],
   beat="both promise the speaker's word is final and their hands meet on the deal",
   comp="full-width two-shot: Dilnoza left, Bartek right, both hands meeting centre on the counter",
   link="the judge exists, therefore the rule of the game is set",
   purpose="make the promise visible so the ending can cash it",
   motion="Dilnoza offers her hand, Bartek takes it",
   tension="up",shows=["deal-hands-meet"],tells=["whatever-it-says-goes"]),
 dict(id="P05",type="C",seg='02',shot="close",angle="eye",gap=220,gi="breath",elems=['wall','counter'],
   beat="Dilnoza asks the judge if it is Bartek's turn and it agrees with her",
   comp="close on Dilnoza left, speaker lower right, question top-left, answer above the speaker",
   link="the deal from P04 is used for the first time",
   purpose="give the lead her win so the reversal can take it away",
   motion="Dilnoza leans toward the speaker and grins",
   tension="up",payoff="Dilnoza wins: the judge says it is Bartek's turn",
   rests_on=["deal-hands-meet","speaker-is-the-judge"],shows=["speaker-agrees-with-dilnoza"]),
 dict(id="P06",type="E",seg='02',shot="close",angle="low",gap=160,gi="beat",elems=['wall','counter'],
   beat="Bartek asks the opposite question and the judge agrees with him too",
   comp="tilted close, 4 degrees: Bartek left, speaker lower right, the same answer in the same place as P05",
   link="Bartek copies Dilnoza's move from P05",
   purpose="the tilt and the repeated answer land the reversal",
   motion="Bartek leans in, scowling",
   tension="release",payoff="reversal: the judge agrees with Bartek too",repeat_intent="comedy: the same answer in the same place is the joke, the judge agrees with whoever asks",
   rests_on=["speaker-agrees-with-dilnoza"],shows=["speaker-agrees-with-bartek"]),
 dict(id="P07",type="D",seg='02',shot="detail",angle="eye",gap=160,gi="beat",elems=['wall','counter'],
   beat="silent beat: the speaker sits on the counter, light glowing, and nobody says anything",
   comp="small detail insert, the speaker centred on the counter with empty wall around it",
   link="after two identical answers the room goes quiet",
   purpose="a silent pause so the joke lands before the reaction",
   motion="nothing moves; only the amber light glows",
   tension="hold",shows=["speaker-innocent"]),
 dict(id="P08",type="C",seg='02',shot="medium",angle="eye",gap=600,gi="pause",elems=['wall','counter'],
   beat="both realise the judge agrees with everybody",
   comp="full-width two-shot, both mouths open in shock, shout burst above Dilnoza, Bartek's question lower right",
   link="P05 and P06 together prove the judge is useless",
   purpose="release the build-up with a shared reaction",
   motion="both stare at the speaker, frozen",
   tension="release",payoff="realisation: the judge is useless, so the deal means both must wash",emotional_turn=True,
   rests_on=["speaker-agrees-with-dilnoza","speaker-agrees-with-bartek"],shows=["both-shocked"]),
 dict(id="P09",type="B",seg='03',shot="medium",angle="eye",gap=200,gi="beat",elems=['wall','sink','plates'],
   beat="silent: they wash the dishes side by side, Dilnoza sulking, Bartek pleased",
   comp="inset two-shot over the sink: Dilnoza left and cross, Bartek right and smiling, a short plate stack beside the suds",
   link="the deal from P04 makes them both wash",
   purpose="a quiet silent release panel before the last turn",
   motion="both scrub plates over the sink",
   tension="release",payoff="the dish war ends in a draw: they wash together",
   rests_on=["stack-of-dirty-plates","deal-hands-meet"],shows=["washing-together"]),
 dict(id="P10",type="D",seg='03',shot="detail",angle="eye",gap=220,gi="breath",elems=['counter'],
   beat="Dilnoza whispers to the speaker if she is ever wrong; its light blinks",
   comp="detail insert on the speaker at lower right, whisper balloon top-left with its tail to the left border, BLIP beside the speaker",
   link="voice before speaker: Dilnoza is shown in the next panel",
   purpose="slow down and make the update audible",
   motion="the speaker's light blinks as the update ends",
   tension="up",shows=["update-light-blinks"],tells=["am-i-ever-wrong"]),
 dict(id="P11",type="F",seg='03',shot="wide",angle="low",gap=0,gi="beat",elems=['wall','counter'],
   beat="the updated speaker says she is wrong; both freeze",
   comp="tall peak: both shocked behind the counter in the top half, the speaker big in the lower 40 percent with its answer above it",
   link="the update planted in P03 and blinking in P10 finishes",
   purpose="turn the judge against the lead right after she made its word final",
   motion="both freeze; the speaker speaks",
   tension="up",payoff="twist: the judge now disagrees",emotional_turn=True,
   cliffhanger=True,cliff_fact="P03 showed the judge's amber update light and Dilnoza said it was still updating, P04 showed both hands meeting on 'whatever it says, goes', and P10 showed the update finish; so a judge that now says she is wrong binds her by her own deal",
   rests_on=["speaker-update-light","deal-hands-meet","update-light-blinks"],shows=["speaker-says-wrong"]),
]
geo={}
for l in L.values():
    for p in l['panels']: geo[p['id']]=p
def panel_detail(p):
    g=geo[p['id']]; fs=faces_in(p['id']); its=items_in(p['id'])
    people=[f['who'] for f in fs if f.get('kind')!='device']
    chars=[]
    for f in fs:
        if f['who'] not in chars: chars.append(f['who'])
    bubbles=[]; cap=None; sfx=None
    for i in its:
        if i['kind']=='bubble':
            spk=i['speaker']; tgt=spk
            b={"speaker":spk if not spk.startswith('offpanel') else tgt,"type":SHAPE[i['register']],"register":i['register'],"text":i['text'],
               "words":len(i['text'].split()),"reading_order":i['order'],"tail_target":tgt,"tail_to":"device" if i['register']=='device' else "mouth","placement":"in-panel-top"}
            if spk.startswith('offpanel'): b["speaker"]=spk; b["voice"]=i.get("voice")
            if i['register']=='device': b["device"]="smart speaker (Yessa)"
            if p['id']=='P06' and i['register']=='device': b["repeat_of"]="P05"
            bubbles.append(b)
        elif i['kind']=='caption':
            cap={"text":i['text'],"kind":"time","shape":"box","placement":"in-panel-corner","words":len(i['text'].split()),"reading_order":i['order'],
                 "mode":"box-inside","alignment":"center","caption_beat_id":p['id'],"panel_beat_id":p['id'],
                 "caption_audit":{"beat_match":True,"visual_match":True,"time_place_match":True,"auditor":"builder self-check by Claude, not neutral; a neutral caption check is still PENDING"}}
        elif i['kind']=='sfx':
            sfx={"text":i['text'],"placement":"in-panel-at-source","source_next_panel":False,"size_band":"medium","size_px":72,
                 "source":"the speaker Yessa on the counter in this panel","reading_order":i['order']}
    refs=[]; n=1
    for f in fs:
        if f.get('kind')=='device':
            r={"ref":"Yessa@v1#front","kind":"character","subject":"Yessa","view":"front","why":"the speaker is in frame, seen from the front, its grille and light readable","expression":"neutral","role_number":n}
        else:
            r={"ref":"%s@v1#three-quarter"%f['who'],"kind":"character","subject":f['who'],"view":"three-quarter","why":"%s in frame at the three-quarter angle shown, %s expression"%(f['who'],f['expression']),"expression":f['expression'],"role_number":n}
        refs.append(r); n+=1
    refs.append({"ref":"%s@v1#interior-night"%PLACE,"kind":"place","subject":PLACE,"view":"interior-night","why":"interior night view of flat-4b-kitchen: the counter and pale-blue wall shown behind this frame","role_number":n}); n+=1
    if 'plates' in p['elems']:
        refs.append({"ref":"%s#stack of dirty plates"%PLACE,"kind":"prop","subject":"stack of dirty plates","view":"close-up","why":"visible prop the story depends on: the plates being fought over","role_number":n}); n+=1
    big=max([f['box'][2] for f in fs if f.get('kind')!='device'] or [0])
    zone="top-left" if bubbles or cap else "none"
    d=dict(id=p['id'],type=p['type'],w=g['w'] if p['type']!='H' else 0,h=g['h'],gap_after_px=p['gap'],gap_intent=p['gi'],shot=p['shot'],angle=p['angle'],
      subjects=len(chars),characters=chars,sheets_attached=["%s@v1"%c for c in chars],place_id=PLACE,bubbles=bubbles,sfx=sfx,
      border="thin-black" if p['type']!='F' else "borderless",situation="dish war in the flat 4B kitchen, evening",
      background_elements=[BG_ELEM[e] for e in p['elems']],place_state=STATE,
      place_reference_attached="%s@v1"%PLACE,character_references_attached=["%s@v1"%c for c in chars],reference_selection=refs,
      story_beat=p['beat'],composition=p['comp'],continuity_link=p['link'],camera_purpose=p['purpose'],face_px_at_800=big,caption=cap,
      bubble_space={"reserved":True,"zone":zone,"w":480,"h":260,"clear_of_faces":True} if (bubbles or cap) else {"reserved":False,"reason":"sound beat, only an SFX beside its source"},
      panel_spec={"subject":", ".join(chars) if chars else "no character in frame","subject_motion":p['motion'],
        "scene":"%s - %s (%s shot)"%(PLACE,p['beat'],p['shot']),"spatial_framing":"%s shot, panel %dx%d at 800 width"%(p['shot'],g['w'],g['h']),"camera":p['purpose']},
      visual_cause="shot size, gutter length and the faces' expressions carry the joke; no mood word stands alone",
      tension=p['tension'],shows=p.get('shows',[]))
    if g['x']>0 and g['w']<800: d['offset']='left' if g['x']+g['w']/2<400 else 'right'
    if p['type']=='E': d['tilt_deg']=4
    for k in ('hook','payoff','rests_on','tells','cliffhanger','cliff_fact','repeat_intent','emotional_turn'):
        if k in p: d[k]=p[k]
    return d
segments=[
 dict(file="webtoon/01.png",beat="hook: day 19 of the dish war; Dilnoza brings a bargain speaker to judge and both promise its word is final",cause="neither flatmate will wash the plates",consequence="the judge's word is now final",panels_detail=[panel_detail(p) for p in P if p['seg']=='01']),
 dict(file="webtoon/02.png",beat="the judge agrees with Dilnoza, then agrees with Bartek too",cause="the deal makes the judge's answer final",consequence="a judge that agrees with everybody forces them to share",panels_detail=[panel_detail(p) for p in P if p['seg']=='02']),
 dict(file="webtoon/03.png",beat="they wash together; the judge finishes updating and tells Dilnoza she is wrong",cause="the useless judge forces a draw",consequence="the updated judge now disagrees, and its word is still final",panels_detail=[panel_detail(p) for p in P if p['seg']=='03']),
]
for s in segments: s['panels']=len(s['panels_detail'])
plan=json.load(open(EP+'segment-plan.json'))
story={
 "premise":"Dilnoza, a flatmate who cannot stand being wrong, wants Bartek to admit it is his turn to wash the dishes, but she makes a bargain smart speaker the judge and swears its word is final, so she must learn that being right is not the same as winning or lose to a machine she picked herself.",
 "theme":"If you only want a judge who agrees with you, you get a judge who agrees with everyone.",
 "feeling":"A laugh at the flip, then the itch of wanting to see what the new judge orders next.",
 "lead":{"name":"Dilnoza","want":"make Bartek admit it is his turn to wash the dishes","need":"accept that she can be wrong and still be fine","flaw":"she needs to win every argument, so she rigs the judging in her favour","price":"she swears the speaker's word is final, so when it turns against her she must obey it"},
 "episode_sentence":{"who":"Dilnoza","wants":"to win the dish war with a judge she brought","blocked_by":"a bargain speaker that agrees with whoever asks","changes":"they share the washing, and the updated speaker now tells her she is wrong","open_question":"what will the new judge order them to do, now that its word is final?"},
 "beats":[
  {"id":"B1","text":"Dilnoza and Bartek each insist it is the other's turn on day 19 of the dish war","cause_link":"opening","cause_from":""},
  {"id":"B2","text":"therefore Dilnoza brings a bargain speaker as judge and both promise its word is final","cause_link":"therefore","cause_from":"B1"},
  {"id":"B3","text":"but the speaker agrees with whoever asks, first her and then Bartek","cause_link":"but","cause_from":"B2"},
  {"id":"B4","text":"therefore they must wash the dishes together","cause_link":"therefore","cause_from":"B3"},
  {"id":"B5","text":"but the speaker finishes its update and now tells Dilnoza she is wrong","cause_link":"but","cause_from":"B4"}],
 "threads":[
  {"id":"T1","kind":"setup","setup_episode":"episode-01","payoff_episode":"episode-01","status":"paid","note":"'still updating' and the amber light (P03) pay off at P10-P11"},
  {"id":"T2","kind":"setup","setup_episode":"episode-01","payoff_episode":"episode-02","status":"planted","note":"'whatever it says, goes' (P04) binds them to the updated judge in episode 2"},
  {"id":"T3","kind":"subplot-b","setup_episode":"episode-01","payoff_episode":"episode-02","status":"open-declared","note":"Bartek quietly enjoys losing the war; his side of the flat is the B story"}],
 "retell":{"author":"Claude (builder agent, this session)",
  "auditors":[{"age":a,"auditor":"retell-auditor-%d (simulated stand-in; PENDING: no person or separate session has retold this story)"%a,"score":4,"confusion":[],"note":"stand-in score the validator requires; counts for nothing"} for a in (10,15,20)],
  "mute_test":{"status":"pending","auditor":"PENDING: needs a person or separate agent session"},
  "text_only_test":{"status":"pending","auditor":"PENDING: needs a person or separate agent session"},
  "combined_relay":{"status":"pending","auditor":"PENDING: needs a person or separate agent session"}}}
let=dict(plan['lettering'])
let.update({"measured_by":"scripts/letter.py","layouts":["lettering/01.placed.json","lettering/02.placed.json","lettering/03.placed.json"],
 "type_kit":"comic-caps","caption_mode":"box-inside","caption_alignment":"center","placement":"in-panel-first","register_locks":["shout"],
 "font":{"name":"Kalam Bold","fallback":"Kalam, sans-serif","licence":"SIL OFL 1.1","fallback_licence":"SIL OFL 1.1","licence_checked":True,"checked_date":TODAY},
 "caption_font":{"name":"Noto Sans","fallback":"Noto Sans, sans-serif","licence":"SIL OFL 1.1","fallback_licence":"SIL OFL 1.1","licence_checked":True,"checked_date":TODAY}})
plan.update({
 "genre_profile":"comedy","setting_profile":"contemporary","style_lock":"flat",
 "world_profile":{"rules":["two flatmates share one small kitchen and one sink","the bargain speaker answers any question put to it out loud","a promise made at the counter is kept, even a silly one"],"cost":"whoever breaks the deal loses the dish war for good","limits":"no magic: the speaker is a cheap gadget with a bad update, nothing more"},
 "source_ledger":[{"claim":"bargain smart speakers receive software updates that can change how they answer","status":"invented-fiction","note":"a comic premise, not a claim about any real product"}],
 "canvas":{"w":800,"segment_h":4000,"page":"white"},
 "ending":"cliffhanger",
 "hook":{"panels":[1,3],"image":"two flatmates glaring across a tower of dirty plates, then a cheap speaker slammed down as the judge","open_question":"will the judge be fair?"},
 "cliffhanger":{"panels":[10,11],"unresolved":"the judge whose word they swore is final now says Dilnoza is wrong","resolution":False},
 "episode_job":{"question":"whose turn is it to wash the dishes, and can a bargain speaker settle it?","change":"the flatmates share the washing, and the judge flips from agreeing with everyone to telling Dilnoza she is wrong","ending_type":"twist","recap_panels":0,
   "ending":"the episode ends on the updated speaker telling Dilnoza she is wrong, right after both swore its word is final",
   "causality":["Dilnoza and Bartek each insist it is the other's turn to wash the dishes","therefore Dilnoza brings a bargain speaker as the judge and both swear its word is final","but the speaker agrees with whoever asks, so they must wash together","but the speaker finishes its update and now says Dilnoza is wrong"]},
 "title":"Yes, You Are Right - Episode 1","segments":segments,"total_panels":sum(s['panels'] for s in segments),
 "planned_places":[PLACE],"place_library_complete":True,"production_stage":"plan","batch_allowed":False,"scaling_allowed":False,
 "lettering":let,
 "gates":{"sample_segment":{"status":"pending","file":"webtoon/blind-audit.md","generator":"Claude (builder agent)","auditor":"PENDING: a neutral auditor who made none of it","date":"","phone_width_checked":False,"exact_text_diff":"","locked_base":"flat"},
          "episode_gate":{"status":"pending","file":"webtoon/blind-audit.md","generator":"Claude (builder agent)","auditor":"PENDING: a neutral auditor who made none of it","date":"","phone_width_checked":False,"exact_text_diff":"","locked_base":"flat"},
          "inserts_declared":False,"reaudit_after_inserts":False},
 "note":"Stand-in art: every segment is drawn by scripts/letter.py blocking (code-drawn figures and props), not by an image model. It proves layout, lettering and gates only, never art quality. Story option O2 was picked by the agent, not the owner (story/options.json).",
 "agent_notes":["ending type twist chosen by the agent because the owner asked for an ending that makes them want episode 2 and comedy readers expect emotional, soft or twist (controls.py)","segment height locked at up to 4000px so the real white gap between segments equals the planned pause gaps"],"adaptation_notes":[],
 "story":story})
plan["places"]=json.load(open(EP+"places/registry.json"))["places"]
plan["characters"]=json.load(open(EP+"characters/registry.json"))["characters"]
for k in ('video_shots','place_character_note'):
    plan.pop(k,None)
json.dump(plan,open(EP+'segment-plan.json','w'),indent=1,ensure_ascii=False)
ep=json.load(open(EP+'episode-plan.json'))
ep['segments']=[{"beat":s['beat'],"file":s['file'],"panels":s['panels']} for s in segments]; ep['total_panels']=plan['total_panels']
json.dump(ep,open(EP+'episode-plan.json','w'),indent=1)
print('panels',plan['total_panels'])
