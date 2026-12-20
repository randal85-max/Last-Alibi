#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE LAST ALIBI  -  a detective game.

Run:   python the_last_alibi.py          (needs:  pip install pygame)

THE SOLUTION IS FIXED.  The murderer never changes between playthroughs:
every clue, statement and finding below is written around one fixed truth.

THE TRUTH (timeline, Friday evening, Blackwood Manor)
  7:30  Edmund confronts Eleanor Voss (CFO) in the study about the forensic audit.
  8:30  Eleanor leaves dinner for the library; call with London office 8:30-8:52.
  8:35  Julian leaves dinner.  8:40 Victoria leaves.  8:42 Edmund goes to the study.
  8:45  Victoria and Edmund quarrel in the study (Thomas overhears). She leaves 8:55.
  9:02  Victoria phones her solicitors from the bedroom (until 9:41).
  9:05  Hale begins dressing the cook's scalded hand in the kitchen (until 9:32).
  9:05  Julian meets Crane's man at the east gate (until 9:35).
  9:10  Eleanor, having invented a 9:00-9:30 call, takes the library service door and
        the back stairs towards the study.  Thomas sees her.
  9:12  Thomas leaves the coffee tray outside the study.  Edmund: "I'm in conference."
  9:15  Thomas is in the kitchen (until 9:30).
  9:17  ELEANOR kills Edmund with the bronze falcon.  His pocket watch stops.
  9:19  She opens the safe with the CFO code, takes the audit binder, burns pages.
  9:21  She hurries down the back stairs and back through the library service door.
  ~9:25 She buries the falcon in the conservatory planter and hides her wrap.
  9:40  Thomas finds the body.
"""
import sys, os, math, random, time, array

# --------------------------------------------------------------------------
#  DIFFICULTY
# --------------------------------------------------------------------------
DIFFS = {
    'rookie': dict(name='ROOKIE', time=40 * 60, hint_cost=25, hints=99, mult=0.75, wrong_cmp=0,
                   lead_detail=True, locked_hint=True,
                   tag='A long clock, cheap hints and gentle guidance.'),
    'detective': dict(name='DETECTIVE', time=30 * 60, hint_cost=50, hints=6, mult=1.0, wrong_cmp=0,
                      lead_detail=True, locked_hint=False,
                      tag='Standard clock. Hints cost points.'),
    'chief': dict(name='CHIEF INSPECTOR', time=18 * 60, hint_cost=100, hints=3, mult=1.5, wrong_cmp=10,
                  lead_detail=False, locked_hint=False,
                  tag='Short clock, costly hints, no hand-holding.'),
}

# --------------------------------------------------------------------------
#  SUSPECTS
# --------------------------------------------------------------------------
SUSPECT_ORDER = ['victoria', 'julian', 'hale', 'eleanor', 'thomas']
KILLER = 'eleanor'
SUSPECTS = {
    'victoria': dict(name='Lady Victoria Blackwood', short='Victoria', role='The Wife', age=54,
                     bio='Married to Sir Edmund for thirty-one years. Cool, composed and, '
                         'by all accounts, recently furious.',
                     skin=(226, 190, 165), hair=(176, 176, 182), outfit=(112, 22, 44)),
    'julian': dict(name='Julian Blackwood', short='Julian', role='The Son', age=29,
                   bio='Heir apparent, failed investor, and a regular at the wrong kind of card table.',
                   skin=(232, 202, 178), hair=(72, 46, 30), outfit=(38, 52, 86)),
    'hale': dict(name='Dr. Marcus Hale', short='Dr. Hale', role='Family Physician', age=58,
                 bio="Edmund's friend of forty years and the family's doctor. Steady hands. Nervous eyes.",
                 skin=(222, 188, 160), hair=(196, 196, 196), outfit=(60, 78, 62)),
    'eleanor': dict(name='Eleanor Voss', short='Eleanor', role='Chief Financial Officer', age=45,
                    bio="Edmund's right hand for twenty years. She knows where every pound in "
                        "Blackwood Holdings is, and where it went.",
                    skin=(228, 196, 172), hair=(34, 28, 34), outfit=(52, 54, 62)),
    'thomas': dict(name='Thomas Grey', short='Thomas', role='The Butler', age=63,
                   bio='Forty-one years in service. Sees everything, says very little.',
                   skin=(224, 192, 168), hair=(226, 226, 230), outfit=(24, 24, 28)),
}

# --------------------------------------------------------------------------
#  ROOMS  (map rect in screen coordinates; objects in room-canvas coordinates 850x556)
# --------------------------------------------------------------------------
ROOMS = {
    'study': dict(name='The Study', floor='G', map=(520, 100, 270, 215), floorcol=(58, 36, 26),
                  desc="Sir Edmund's private study. A dying fire, a toppled chair, and a man who "
                       "will never leave this room.",
                  lamps=[(425, 70, (255, 150, 60)), (160, 330, (255, 200, 120))],
                  objects=[
                      dict(id='rug', kind='rug', label='Persian rug', x=250, y=190, w=350, h=230, flavor="A heavy Persian rug. Whoever stood here didn't scuff it."),
                      dict(id='mantel', kind='mantel', label='Mantelpiece', x=300, y=14, w=250, h=36, clue='S3'),
                      dict(id='hearth', kind='hearth', label='Hearth', x=325, y=54, w=200, h=70, clue='S6'),
                      dict(id='safe', kind='safe', label='Wall safe', x=690, y=40, w=116, h=116, clue='S4'),
                      dict(id='keypad', kind='keypad', label='Safe keypad', x=706, y=166, w=84, h=46, clue='S5'),
                      dict(id='body', kind='body', label='The body', x=330, y=250, w=170, h=84, clue='S1'),
                      dict(id='watch', kind='watch', label='Pocket watch', x=528, y=318, w=48, h=40, clue='S2'),
                      dict(id='desk', kind='desk', label='Mahogany desk', x=70, y=250, w=210, h=110, clue='S7'),
                      dict(id='drawer', kind='drawer', label='Locked drawer', x=70, y=380, w=110, h=44, clue='S8'),
                      dict(id='tray', kind='tray', label='Letter tray', x=200, y=380, w=90, h=44, clue='S9'),
                      dict(id='shelves', kind='shelves', label='Bookcase', x=20, y=20, w=240, h=60, flavor='Leather-bound ledgers and company histories. Nothing out of place.'),
                      dict(id='chair', kind='armchair', label='Reading chair', x=620, y=410, w=120, h=90, flavor='A half-finished crossword rests on the arm. Edmund never finished it.'),
                  ]),
    'library': dict(name='The Library', floor='G', map=(220, 100, 230, 215), floorcol=(34, 48, 40),
                    desc='Floor-to-ceiling shelves and green-shaded lamps. Guests retire here to talk business '
                         'and hide from small talk.',
                    lamps=[(180, 170, (120, 255, 160)), (500, 300, (255, 190, 110))],
                    objects=[
                        dict(id='shelves', kind='shelves', label='Bookshelves', x=20, y=20, w=520, h=70, flavor='Thousands of books. A ladder on a brass rail.'),
                        dict(id='table', kind='table', label='Reading table', x=120, y=130, w=260, h=150, flavor='A reading table with two coffee rings. The lamp is still on.'),
                        dict(id='phone', kind='phone', label='Telephone (Ext. 12)', x=160, y=140, w=84, h=46, clue='L4'),
                        dict(id='case', kind='case', label='Leather briefcase', x=270, y=198, w=108, h=62, clue='L2'),
                        dict(id='seat', kind='seat', label='Window seat', x=290, y=440, w=250, h=80, clue='L3'),
                        dict(id='door', kind='door', label='Service door', x=800, y=190, w=38, h=130, clue='L1'),
                        dict(id='globe', kind='globe', label='Globe', x=600, y=130, w=80, h=80, flavor='An antique globe. Several countries no longer exist.'),
                        dict(id='gdoor', kind='glassdoor', label='Glass door (to conservatory)', x=10, y=380, w=40, h=130, flavor='Glass double doors lead through to the conservatory.'),
                    ]),
    'dining': dict(name='The Dining Room', floor='G', map=(390, 365, 200, 215), floorcol=(48, 30, 30),
                   desc='The long table is still laid. The candles have burned low.',
                   lamps=[(425, 270, (255, 170, 80))],
                   objects=[
                       dict(id='table', kind='longtable', label='Dining table', x=150, y=190, w=520, h=160, flavor='Eight places. Two untouched. Candles burned to stubs.'),
                       dict(id='sideboard', kind='desk', label='Sideboard', x=90, y=40, w=170, h=100, flavor=''),
                       dict(id='chart', kind='paper', label='Seating chart', x=110, y=48, w=130, h=76, clue='D1'),
                       dict(id='tray', kind='tray', label='Silver tray', x=660, y=70, w=120, h=56, clue='D2'),
                       dict(id='chandelier', kind='lamp', label='Chandelier', x=390, y=64, w=70, h=70, flavor='Crystal throws tiny rainbows on the ceiling.'),
                   ]),
    'kitchen': dict(name='The Kitchen', floor='G', map=(590, 365, 200, 215), floorcol=(40, 40, 44),
                    desc='Copper pans, a scalded cook, and the foot of the back staircase.',
                    lamps=[(425, 260, (255, 230, 170))],
                    objects=[
                        dict(id='range', kind='range', label='Range', x=30, y=300, w=200, h=100, flavor='Still warm. Something with onions was burned tonight.'),
                        dict(id='log', kind='book', label='First-aid logbook', x=90, y=60, w=130, h=64, clue='K1'),
                        dict(id='cook', kind='person', label='Mrs. Pritchard', x=400, y=230, w=110, h=120, clue='K2'),
                        dict(id='stairs', kind='stairs', label='Back staircase', x=690, y=70, w=130, h=270, clue='K3'),
                        dict(id='block', kind='table', label='Prep table', x=300, y=380, w=240, h=100, flavor='Chopping blocks and a tray of untouched petits fours.'),
                    ]),
    'conserv': dict(name='The Conservatory', floor='G', map=(30, 100, 190, 215), floorcol=(30, 52, 44),
                    desc='A glass-walled garden room. Rain drums on the roof.',
                    lamps=[(425, 300, (140, 220, 255))],
                    objects=[
                        dict(id='palms', kind='plant', label='Potted palms', x=40, y=40, w=130, h=130, flavor='Palms and orchids. Someone watered them recently.'),
                        dict(id='planter', kind='planter', label='Large fern planter', x=300, y=170, w=190, h=120, clue='C1'),
                        dict(id='soil', kind='soil', label='Spilled soil', x=330, y=310, w=130, h=70, clue='C2'),
                        dict(id='gdoor', kind='door', label='Garden door', x=790, y=200, w=44, h=140, clue='C3'),
                        dict(id='bench', kind='sofa', label='Wicker bench', x=560, y=420, w=180, h=70, flavor='A wicker bench, damp from the humid air.'),
                    ]),
    'bedroom': dict(name='The Master Bedroom', floor='U', map=(840, 100, 380, 215), floorcol=(52, 30, 44),
                    desc='The master suite. Two wardrobes, one bed, and a marriage that ended some time ago.',
                    lamps=[(140, 160, (255, 180, 150)), (680, 330, (255, 220, 160))],
                    objects=[
                        dict(id='bed', kind='bed', label='Four-poster bed', x=300, y=170, w=260, h=250, flavor='Only one side has been slept in. For years.'),
                        dict(id='writing', kind='desk', label='Writing desk', x=70, y=70, w=190, h=104, clue='M1'),
                        dict(id='notepad', kind='paper', label='Bedside notepad', x=610, y=290, w=100, h=58, clue='M2'),
                        dict(id='vanity', kind='vanity', label='Vanity', x=640, y=60, w=150, h=84, flavor='A string of pearls with one broken strand. Fresh tear-streaks in the powder.'),
                        dict(id='wardrobe', kind='shelves', label='Wardrobe', x=70, y=440, w=240, h=80, flavor='Dresses, mostly black. Nothing in the pockets.'),
                    ]),
    'billiards': dict(name='The Billiards Room', floor='G', map=(30, 365, 190, 215), floorcol=(34, 44, 36),
                      desc='Green baize, cue racks and cigar smoke that never quite leaves.',
                      lamps=[(425, 270, (130, 255, 160))],
                      objects=[
                          dict(id='table', kind='billiard', label='Billiard table', x=220, y=160, w=360, h=220, clue='B3'),
                          dict(id='bureau', kind='desk', label="Julian's bureau", x=650, y=60, w=150, h=84, clue='B1'),
                          dict(id='sofa', kind='sofa', label='Leather sofa', x=640, y=330, w=170, h=80, clue='B2'),
                          dict(id='rack', kind='shelves', label='Cue rack', x=60, y=40, w=240, h=44, flavor='Twelve cues. All in their slots.'),
                          dict(id='bar', kind='bar', label='Drinks trolley', x=70, y=400, w=160, h=70, flavor='Whisky, two glasses, one empty. Nothing unusual.'),
                      ]),
    'foyer': dict(name='The Entrance Hall', floor='G', map=(220, 365, 170, 215), floorcol=(44, 40, 34),
                  desc='The entrance hall. A grandfather clock ticks over the security panel and the telephone closet.',
                  lamps=[(425, 180, (255, 210, 130))],
                  objects=[
                      dict(id='panel', kind='panel', label='Alarm panel', x=90, y=70, w=90, h=110, clue='F3'),
                      dict(id='gatemon', kind='monitor', label='Gate monitor', x=250, y=60, w=120, h=80, clue='F2'),
                      dict(id='closet', kind='cabinet', label='Telephone closet (PBX)', x=690, y=60, w=120, h=120, clue='F1'),
                      dict(id='clock', kind='clock', label='Grandfather clock', x=440, y=30, w=70, h=160, flavor='It chimes ten as you look at it. Edmund has been dead for over forty minutes.'),
                      dict(id='stairs', kind='staircase', label='Main staircase', x=220, y=330, w=420, h=170, flavor='The main staircase sweeps up to the bedrooms.'),
                      dict(id='coats', kind='plant', label='Coat stand', x=720, y=330, w=90, h=130, flavor='Wet coats. Rain on every one. Nobody has been out except Julian.'),
                  ]),
}
ROOM_ORDER = ['conserv', 'library', 'study', 'billiards', 'foyer', 'dining', 'kitchen', 'bedroom']

# --------------------------------------------------------------------------
#  CLUES   (hidden clues carry requirements: clue ids, or 'q:suspect:topic' for questions asked)
# --------------------------------------------------------------------------
def _m(h, m):
    return h * 60 + m

CLUES = {
    # ---------------- STUDY ----------------
    'S1': dict(room='study', title='The Body of Sir Edmund', hidden=False, req=[],
               text="Sir Edmund Blackwood lies face-down beside his desk. One crushing blow to the back of the "
                    "skull, struck from behind. No defensive wounds, nothing overturned but the chair: he turned his "
                    "back on whoever killed him. He wasn't afraid of them."),
    'S2': dict(room='study', title='Smashed Pocket Watch', hidden=False, req=[], tl=(_m(21, 17), "Sir Edmund is struck down; his watch stops at 9:17."),
               text="His gold pocket watch lies shattered under the desk, hands frozen at 9:17 PM. It fell when he did. "
                    "Body temperature agrees: Sir Edmund died at about 9:17."),
    'S3': dict(room='study', title='The Empty Mantel', hidden=False, req=[],
               text="A clean rectangle in the dust marks where a bronze falcon statuette stood: three kilos of solid "
                    "metal with swept-back wings. The wound on Edmund's skull matches that wing-edge. The weapon "
                    "has been taken away."),
    'S4': dict(room='study', title='The Open Safe', hidden=False, req=[],
               text="The wall safe stands open, undamaged: no drill marks, no forced lock. Cash and jewels untouched. "
                    "Only one thing is missing, a binder labelled 'AUDIT Q3 - ORIGINAL'. Whoever did this wasn't after "
                    "money. The keypad beneath it is blinking; keypads keep logs."),
    'S5': dict(room='study', title='Keypad Access Log', hidden=True, req=['S4', 'q:eleanor:safe'], tl=(_m(21, 19), "The safe is opened with the CFO's code at 9:19."),
               text="The keypad's memory: 'OWNER code accepted 6:02 PM.  CFO code accepted 9:19 PM.'  The CFO has a "
                    "separate code. Someone opened the safe two minutes after Edmund died, using the Chief Financial "
                    "Officer's code."),
    'S6': dict(room='study', title='Burnt Audit Fragment', hidden=True, req=['S4'],
               text="In the ashes, one scrap survived: 'Blackwood Holdings - Forensic Audit (DRAFT) ... Payee: EV "
                    "Holdings Ltd (Jersey) ... 26 payments ... GBP 2,300,000 ... Authorised by:' and the rest is "
                    "charred. Someone burned the audit pages in a hurry."),
    'S7': dict(room='study', title="Sir Edmund's Desk Diary", hidden=True, req=['S2'], tl=(_m(21, 15), "Edmund's diary: a 9:15 meeting with the CFO about the audit."),
               text="Today's page:\n  8:45  Victoria - the papers. Her answer is final.\n  9:15  CFO - the audit. No more excuses.\n"
                    "  Fri   Tell Marcus about the Council's letter (in the drawer).\n  Fri   Grey - notice re estate sale (tray)."),
    'S8': dict(room='study', title='Medical Council Letter', hidden=True, req=['S7'],
               text="A letter from the Medical Council: Edmund's complaint about Dr. Hale's certification of Sir Roland "
                    "Ashby's death will go to hearing on 12 January. A note in Edmund's hand: 'Marcus to be told "
                    "Friday. God forgive me, but he lied.' Hale could lose his licence."),
    'S9': dict(room='study', title='Draft Notice to Staff', hidden=True, req=['S7'],
               text="An unsent notice: Blackwood Manor is to be sold in the new year; household staff released on "
                    "31 December, pensions reduced. Thomas Grey's name is circled: 'Forty years. Be gentle.'"),
    # ---------------- LIBRARY ----------------
    'L1': dict(room='library', title='The Service Door', hidden=False, req=[],
               text="A narrow door at the back of the library opens onto the back staircase, which climbs to the "
                    "corridor outside the study. It can be walked in about ninety seconds without crossing the main "
                    "hall. Its latch makes a distinct click."),
    'L2': dict(room='library', title='EV Holdings Certificate', hidden=True, req=['S6'],
               text="Inside the briefcase: a Jersey company-registry certificate. EV Holdings Ltd - sole director and "
                    "shareholder: Eleanor Voss. The 2.3 million pounds on the burnt audit page flowed into her own "
                    "shell company."),
    'L3': dict(room='library', title='Hidden Grey Wrap', hidden=True, req=['C2'],
               text="Jammed under the window-seat cushion: a grey cashmere wrap. Dark spatter on the hem, flecks of "
                    "bronze-green patina in the weave, and one pulled thread. It was used to carry something heavy "
                    "and bloody."),
    'L4': dict(room='library', title='Library Telephone', hidden=False, req=[],
               text="Extension 12. A card beside it: 'All calls are logged by the house exchange (hall telephone "
                    "closet).' Whoever used this phone tonight left a record."),
    # ---------------- DINING ----------------
    'D1': dict(room='dining', title='Dinner Seating Chart', hidden=False, req=[], tl=(_m(20, 30), "Eleanor leaves dinner for a call from the library."),
               text="Thomas's neat annotations:\n  8:30  Miss Voss withdrew to the library for a London call. She wore "
                    "her grey cashmere wrap.\n  8:35  Mr Julian excused himself.\n  8:40  Lady Blackwood withdrew.\n"
                    "  8:42  Sir Edmund to his study.\n  8:55  Dr Hale finished his port."),
    'D2': dict(room='dining', title="Thomas's Service Notebook", hidden=True, req=['q:thomas:alibi'], tl=(_m(21, 10), "Thomas sees Eleanor on the back stair; at 9:12 Edmund says he is 'in conference'."),
               text="A pocket notebook, timed to the minute:\n  9:10  Back stair with tray: Miss Voss going up ahead, grey wrap.\n"
                    "  9:12  Tray left at study door. Sir E: 'Leave it outside, Thomas. I'm in conference.'\n"
                    "  9:15  Kitchen. Mrs P's hand."),
    # ---------------- KITCHEN ----------------
    'K1': dict(room='kitchen', title='First-Aid Logbook', hidden=False, req=[],
               text="'9:05 PM - Mrs. Pritchard, scald, left hand. Dressed by Dr. M. Hale. Observation until 9:32 PM. "
                    "Signed: M. Hale.'  Dr. Hale was in this kitchen right through the time of the murder."),
    'K2': dict(room='kitchen', title="Mrs. Pritchard's Testimony", hidden=True, req=['K1'], tl=(_m(21, 21), "Hurried steps down the back stair; the library door clicks."),
               text="Mrs. Pritchard: 'The doctor never left my side from five past nine. Thomas came in about a quarter "
                    "past and stayed till half past, fussing. And about twenty past, twenty-one, someone came tearing "
                    "down the back stairs, and then I heard the library door click. I thought, who runs in this "
                    "house?'"),
    'K3': dict(room='kitchen', title='Foot of the Back Stairs', hidden=False, req=[],
               text="The back staircase lands in the kitchen passage. The treads creak: every step above is audible "
                    "down here. The only other exit from the staircase is the library service door."),
    # ---------------- CONSERVATORY ----------------
    'C1': dict(room='conserv', title='Freshly Turned Soil', hidden=False, req=[],
               text="The big fern planter has been dug up and patted flat. Damp soil spills over the tiles though "
                    "no gardener has worked tonight. A glass door connects this room to the library."),
    'C2': dict(room='conserv', title='The Buried Falcon', hidden=True, req=['C1'], tl=(_m(21, 25), "The falcon is buried in the conservatory planter."),
               text="A hand's depth down: the bronze falcon. Blood and hair on one wing, and grey cashmere fibres "
                    "caught in the feathers. The murder weapon."),
    'C3': dict(room='conserv', title='Garden Door', hidden=False, req=[],
               text="Bolted from the inside, cobwebs unbroken across the frame. Nobody came or went this way tonight."),
    # ---------------- BEDROOM ----------------
    'M1': dict(room='bedroom', title='Divorce Papers and Draft Will', hidden=False, req=[],
               text="Divorce papers drafted by Lady Blackwood's solicitors, and beside them Edmund's new will, cutting "
                    "her to a small annuity. She had every reason to hate him."),
    'M2': dict(room='bedroom', title="Victoria's Notepad", hidden=True, req=['q:victoria:alibi'],
               text="In Lady Blackwood's hand: '9:02 - Mr Finch (Marlow & Finch) on the line. Says: say nothing more to "
                    "E., everything in writing. Stayed on till nearly 9:40.'  She was on the telephone with her "
                    "solicitor at the time of the murder."),
    # ---------------- BILLIARDS ----------------
    'B1': dict(room='billiards', title="Crane's IOUs", hidden=False, req=[],
               text="IOUs signed by Julian Blackwood totalling 480,000 pounds, owed to R. Crane. A note stapled on: "
                    "'FINAL. Midnight Friday.'  Julian had plenty to gain from his father's death."),
    'B2': dict(room='billiards', title="Julian's Burner Phone", hidden=True, req=['B1'],
               text="Wedged into the sofa: a cheap prepaid phone with one text from an unknown number: 'East gate, "
                    "9:05. Alone. Bring cash or collateral.'  Julian was meeting someone tonight."),
    'B3': dict(room='billiards', title='The Untouched Table', hidden=False, req=[],
               text="The balls are still racked in their triangle, the chalk unused, the baize undisturbed. Nobody "
                    "has played billiards in this room tonight."),
    # ---------------- FOYER ----------------
    'F1': dict(room='foyer', title='Telephone Exchange Log', hidden=True, req=['q:eleanor:alibi'], tl=(_m(20, 52), "Eleanor's only call of the night ends at 8:52."),
               text="The house exchange log:\n  Ext. 12 (Library)  -  London Office   8:30 PM - 8:52 PM\n"
                    "  Ext. 21 (Master Bedroom)  -  Marlow & Finch Solicitors   9:02 PM - 9:41 PM\n"
                    "  Ext. 5 (Kitchen)  -  no calls.\nNo other calls on any extension tonight."),
    'F2': dict(room='foyer', title='East Gate Log', hidden=True, req=['B3'],
               text="Gate controller: east gate opened with fob J.B. at 9:05 PM, closed at 9:35 PM. A CCTV still shows "
                    "Julian in the rain, talking to a man in a dark coat."),
    'F3': dict(room='foyer', title='Alarm Panel', hidden=False, req=[],
               text="All external doors and windows were armed at 8:00 PM. No alarms tripped; only the east gate "
                    "(fob-authorised) opened. Nobody came in from outside. The killer was already in the house."),
}
for _cid, _c in CLUES.items():
    _c['id'] = _cid
    _c['pts'] = 100 if _c['hidden'] else 40

# --------------------------------------------------------------------------
#  INTERVIEW QUESTIONS     (topic, label, answer, requirements)
# --------------------------------------------------------------------------
QUESTIONS = {
    'victoria': [
        ('alibi', 'Where were you between 8:45 and 9:30?',
         "I left the table feeling unwell and went straight upstairs. I lay down in the dark with a migraine and "
         "spoke to no one. I never saw Edmund after dinner.", []),
        ('relation', 'How was your marriage?',
         "Thirty-one years. A civilised arrangement. Edmund was not an easy man, but I would never have raised a "
         "hand against him.", []),
        ('witness', 'Did you see or hear anything unusual?',
         "My room is in the east wing. I heard nothing. Perhaps the rain.", []),
        ('will', "Your solicitors have drafted divorce papers.",
         "Yes. Edmund was cutting me out of everything. I wanted my lawyers to take it from him in public, "
         "not for him to die. Dead, he is no use to me at all.", ['M1']),
    ],
    'julian': [
        ('alibi', 'Where were you between 8:45 and 9:30?',
         "I skipped dessert and went to the billiards room. I played alone until Thomas came hammering on the "
         "door about Dad. Ask anyone.", []),
        ('relation', 'How did you get along with your father?',
         "He cut my allowance in the spring and called me a disappointment on Sunday. It's hardly news in this "
         "house.", []),
        ('witness', 'Did you see or hear anything unusual?',
         "Around half past seven, passing the study, I heard Dad say 'The numbers don't lie, Eleanor.' She said "
         "she'd 'explain everything by the end of the night.' She came out white as chalk.", []),
        ('debt', 'Tell me about R. Crane.',
         "Fine. I owe Crane four hundred and eighty thousand. But a dead father doesn't pay it before the will is "
         "read. If you think I'd kill for that, you don't know how probate works.", ['B1']),
        ('gate', 'The gate log says you left the house at 9:05.',
         "All right. I wasn't in the billiards room. Crane's man was at the east gate at nine. I had nothing to "
         "give him, so I begged for time. I stood out there in the rain until 9:35. I lied because I'm terrified.", ['F2']),
    ],
    'hale': [
        ('alibi', 'Where were you between 8:45 and 9:30?',
         "From five past nine I was in the kitchen, dressing Mrs. Pritchard's scalded hand. I never left until "
         "half past. Ask her.", []),
        ('relation', 'How was your friendship with Edmund?',
         "He was my closest friend for forty years. We never had a cross word.", []),
        ('witness', 'Did you see or hear anything unusual?',
         "Nothing. The kitchen is at the far end of the house. I'm a doctor, Inspector. I notice pulses, "
         "not footsteps.", []),
        ('council', "There's a letter from the Medical Council.",
         "Edmund reported me over Roland Ashby's death certificate. Yes, I signed it carelessly. Yes, I might lose "
         "my licence. But I wouldn't hurt him, and at nine-seventeen I was holding a cook's hand.", ['S8']),
    ],
    'eleanor': [
        ('alibi', 'Where were you between 8:45 and 9:30?',
         "In the library, on a call with our London office, from nine until half past. We were reviewing the "
         "quarter. I never left the room. Check the phone records if you like.", []),
        ('relation', 'How was your working relationship with Edmund?',
         "Edmund and I built Blackwood Holdings together. Twenty years. I'm devastated.", []),
        ('witness', 'Did you see or hear anything unusual?',
         "Nothing. The library is quiet. That's why I chose it for the call.", []),
        ('audit', 'Tell me about the audit.',
         "The Q3 audit is routine. Edmund liked theatre. He'd call me in to be lectured about decimals. I'd "
         "have skipped the nine-fifteen if I could. I never went, I was on the phone.", ['S7']),
        ('safe', 'Who knows the safe codes?',
         "Two codes: Edmund's, and the CFO's. Mine. I never opened that safe tonight. I'd no reason to.", ['S4']),
    ],
    'thomas': [
        ('alibi', 'Walk me through your evening.',
         "Dinner ended at ten to nine. At twelve past I left the coffee tray outside the study. Sir Edmund told me "
         "to leave it. I was in the kitchen by a quarter past, helping with Mrs. Pritchard's hand until half past, "
         "then the cellar for the port. At twenty to ten I went to collect the tray and found him.", []),
        ('relation', 'How did you find working for Sir Edmund?',
         "Forty-one years in this house. Sir Edmund was a fair master. I have no complaint.", []),
        ('argument', 'Did you hear any arguments tonight?',
         "At a quarter to nine, passing the study, I heard Lady Blackwood shout 'You'll regret this', and Sir "
         "Edmund shouting back. She left in tears at five to nine and went upstairs.", []),
        ('witness', 'Did you see anyone near the study?',
         "At ten past nine, bringing the tray round by the back stairs, I met Miss Voss going up ahead of me in her "
         "grey wrap. She looked startled. And at twelve past, Sir Edmund called through the door: 'Leave it outside, "
         "Thomas. I'm in conference.' He never said 'conference' for a family chat.", []),
        ('dismissal', 'There is a notice about the household staff.',
         "Yes, I knew. Sir Edmund told me himself last week. Forty-one years and a reduced pension. It hurt. But "
         "I'd sooner cut off my hand than lift it against him.", ['S9']),
    ],
}

# --------------------------------------------------------------------------
#  PRESENTING EVIDENCE TO SUSPECTS
# --------------------------------------------------------------------------
PRESENT = {
    ('eleanor', 'S4'): "A safe. Edmund's. I'd never open that without him present.",
    ('eleanor', 'S5'): "(She goes very still.) Codes can be watched. Anyone could have seen me punch it in at a meeting.",
    ('eleanor', 'S6'): "Draft audits are burned every quarter. A shredder would have been tidier, but Edmund liked fires.",
    ('eleanor', 'S7'): "A nine-fifteen. Yes. I'd have been late, and then I was on the phone. He'd have been furious.",
    ('eleanor', 'F1'): "The exchange clock must be wrong. Or I misjudged the time; a call can feel longer than it ran.",
    ('eleanor', 'L2'): "A holding company, for tax reasons. Edmund knew all about it. Ask his lawyers.",
    ('eleanor', 'C2'): "Someone buried it? Then someone is trying to frame me, Inspector. That is evidence of a plot, not of me.",
    ('eleanor', 'L3'): "(A long silence.) ...I think I would like to speak to a solicitor now.",
    ('eleanor', 'D2'): "A servant's scribbles. Thomas has been confused for years.",
    ('eleanor', 'D1'): "I wore a wrap. So did half the guests.",
    ('victoria', 'M1'): "Yes, he was leaving me with nothing. That's a reason to hate him, Inspector, not to kill him.",
    ('victoria', 'F1'): "...Very well. I phoned my solicitors from the bedroom at two minutes past nine and stayed on until "
                        "nearly twenty to ten. I didn't tell you because I'd rather the household heard of the divorce "
                        "from me. Mr Finch will confirm it.",
    ('victoria', 'M2'): "My solicitor's advice, written down as he said it. Call Mr Finch in the morning.",
    ('julian', 'B1'): "Crane is a thug. He's the one you ought to be worried about.",
    ('julian', 'B3'): "So I didn't play. I didn't kill Dad either.",
    ('julian', 'F2'): "That's me. That's all I was doing: standing in the rain begging a man for another week.",
    ('hale', 'S8'): "(He pales.) Then you know. Yes, Edmund had me before the Council. But I was with Mrs Pritchard.",
    ('hale', 'K1'): "My own signature. I never left that woman's side. Ask her.",
    ('thomas', 'S9'): "Forty-one years and a month's notice. I won't pretend it didn't sting, sir.",
    ('thomas', 'D2'): "Habit. A butler notes everything, so as never to be caught out.",
}
PRESENT_DEFAULT = "I can't see what that has to do with me, Inspector."

# --------------------------------------------------------------------------
#  FINDINGS   (pairs of evidence/statement ids the player can connect)
#  kind: 'contradiction' (red) / 'link' (gold) / 'alibi' (green: clears a suspect)
# --------------------------------------------------------------------------
FINDINGS = {
    'f1': dict(a='eleanor:alibi', b='F1', kind='contradiction', key=True, pts=150, title='The Phantom Call',
               text="Eleanor says she was on a call from nine until half past. The exchange log shows her only call on "
                    "Ext. 12 ended at 8:52 PM. At 9:17 she has NO ALIBI."),
    'f2': dict(a='eleanor:alibi', b='thomas:witness', kind='contradiction', key=True, pts=150, title='Seen on the Back Stairs',
               text="She swears she never left the library, but Thomas met her on the back stairs at ten past nine, "
                    "heading for the study."),
    'f3': dict(a='eleanor:safe', b='S5', kind='contradiction', key=True, pts=150, title="The CFO's Code",
               text="Eleanor says only she and Edmund held safe codes and that she never opened it. The keypad log shows "
                    "the CFO code accepted at 9:19 PM, after Edmund was dead."),
    'f4': dict(a='S6', b='L2', kind='link', key=True, pts=100, title='EV is Eleanor Voss',
               text="The burnt audit page shows 2.3 million pounds paid to EV Holdings Ltd. The registry certificate "
                    "makes Eleanor Voss its sole owner. She was robbing the company, and Edmund's audit had caught her. "
                    "MOTIVE."),
    'f5': dict(a='C2', b='L3', kind='link', key=True, pts=100, title='Fibres and Fabric',
               text="Grey cashmere fibres on the buried falcon match the grey wrap hidden in the library window seat, "
                    "spattered with blood and bronze patina. The wrap carried the weapon."),
    'f6': dict(a='S2', b='S5', kind='link', key=True, pts=100, title='Two Minutes',
               text="The watch stopped at 9:17. The CFO code opened the safe at 9:19. The killer stayed to rob the safe "
                    "two minutes after the murder, and knew the CFO's code."),
    'f7': dict(a='L1', b='K2', kind='link', key=True, pts=100, title='The Escape Route',
               text="The library service door and back stairs form a hidden route between library and study. At 9:21 "
                    "the cook heard someone hurry down the stairs and the library door click."),
    'f8': dict(a='S2', b='S7', kind='link', key=True, pts=100, title='The Nine-Fifteen',
               text="Edmund's diary: 9:15, meeting with the CFO about the audit. Two minutes later he was dead. The last "
                    "person he planned to see was Eleanor."),
    'f19': dict(a='S3', b='C2', kind='link', key=True, pts=100, title='Weapon Recovered',
                text="The falcon missing from the mantel was buried in the conservatory planter, blood on its wing. The "
                     "conservatory connects to the library through a glass door."),
    'f21': dict(a='D1', b='L3', kind='link', key=True, pts=100, title='Whose Wrap?',
                text="Thomas's chart notes that Eleanor wore a grey cashmere wrap at dinner. The blood-spattered grey "
                     "wrap in the library is hers."),
    'f20': dict(a='D2', b='thomas:witness', kind='link', key=True, pts=80, title='A Reliable Witness',
                text="Thomas's timed notebook matches his statement: 9:10 Eleanor on the back stair; 9:12 Edmund 'in "
                     "conference'. Someone was in the study with Edmund by 9:12."),
    'f9': dict(a='julian:alibi', b='B3', kind='contradiction', key=False, pts=120, title='The Unplayed Game',
               text="Julian said he played billiards alone. The rack is untouched, the baize undisturbed. He lied about "
                    "where he was."),
    'f10': dict(a='julian:alibi', b='F2', kind='alibi', key=False, pts=150, clears='julian', title='Julian at the Gate',
                text="Gate log and CCTV put Julian at the east gate from 9:05 to 9:35. He lied, but it places him "
                     "outside the house at 9:17. CLEARED."),
    'f18': dict(a='B2', b='F2', kind='alibi', key=False, pts=100, clears='julian', title="Crane's Rendezvous",
                text="The burner text arranged an east-gate meeting at 9:05; the gate log shows it happened. Julian's "
                     "real alibi is confirmed."),
    'f11': dict(a='victoria:alibi', b='thomas:argument', kind='contradiction', key=False, pts=120, title='The Argument She Skipped',
                text="Victoria claims she never saw Edmund after dinner. Thomas heard them shouting in the study at 8:45."),
    'f12': dict(a='victoria:alibi', b='F1', kind='alibi', key=False, pts=150, clears='victoria', title='A Call to the Solicitors',
                text="She said she spoke to no one. The log shows a 9:02-9:41 call from the bedroom to Marlow & Finch. "
                     "She hid it, but it places her upstairs on the phone at 9:17. CLEARED."),
    'f17': dict(a='M2', b='F1', kind='alibi', key=False, pts=100, clears='victoria', title='Mr. Finch on the Line',
                text="Victoria's notes and the exchange log agree: on the phone with her solicitor from 9:02 till 9:41."),
    'f13': dict(a='K1', b='hale:alibi', kind='alibi', key=False, pts=150, clears='hale', title='Dr. Hale in the Kitchen',
                text="The logbook puts Dr. Hale at Mrs. Pritchard's side from 9:05 to 9:32. At 9:17 he was in the "
                     "kitchen. CLEARED."),
    'f14': dict(a='hale:relation', b='S8', kind='contradiction', key=False, pts=120, title='A Cross Word',
                text="Hale says they never had a cross word, yet Edmund had reported him to the Medical Council. A "
                     "motive he hid, but he is alibied."),
    'f15': dict(a='thomas:relation', b='S9', kind='contradiction', key=False, pts=120, title='No Complaint?',
                text="Thomas claims no complaint, yet Edmund was about to dismiss him and cut his pension. A motive he "
                     "hid, but see the kitchen."),
    'f16': dict(a='K2', b='thomas:alibi', kind='alibi', key=False, pts=150, clears='thomas', title='Thomas in the Kitchen',
                text="The cook puts Thomas in the kitchen from a quarter past nine until half past. The back stairs "
                     "take two minutes. At 9:17 he could not have been in the study. CLEARED."),
}
for _fid, _f in FINDINGS.items():
    _f['id'] = _fid
KEY_FINDINGS = [f for f, d in FINDINGS.items() if d['key']]
CLEAR_FINDINGS = {s: [f for f, d in FINDINGS.items() if d.get('clears') == s] for s in SUSPECT_ORDER}
BREAKERS = ['f1', 'f2', 'f3']   # findings that destroy Eleanor's alibi / show she lied

# --------------------------------------------------------------------------
#  HINT PATH  (ordered goals; the first undone, reachable one is offered)
#  token types: clue id, 'q:suspect:topic', finding id
# --------------------------------------------------------------------------
HINT_GOALS = [
    ('S1', "The scene of the crime is the best place to start.", "Open the Study on the map and examine the body."),
    ('S2', "The time of death matters more than almost anything.", "Study: look at what lies on the carpet near the desk."),
    ('S3', "Murder needs a weapon. Was something taken from this room?", "Study: examine the mantelpiece."),
    ('S4', "Why would a killer linger in this room afterwards?", "Study: examine the wall safe."),
    ('S6', "Someone destroyed papers.", "Study: look closely at the hearth."),
    ('S7', "Men like Edmund kept a record of their day.", "Study: examine the desk."),
    ('q:eleanor:alibi', "Check alibis, starting with the people closest to the money.", "Interview Eleanor Voss: ask where she was."),
    ('q:thomas:alibi', "Butlers see everything.", "Interview Thomas Grey: ask him to walk through his evening."),
    ('q:thomas:witness', "Ask Thomas who he saw near the study.", "Interview Thomas Grey: ask if he saw anyone near the study."),
    ('F1', "Alibis can be checked against the house's own records.", "Entrance Hall: open the telephone closet."),
    ('f1', "Statements and evidence can be compared. Something does not agree.", "Notebook > Compare: Eleanor's alibi against the exchange log."),
    ('f2', "Eleanor's alibi against another statement?", "Notebook > Compare: Eleanor's alibi against Thomas's sighting."),
    ('q:eleanor:safe', "Who could open the safe?", "Interview Eleanor Voss: ask about the safe codes."),
    ('S5', "Keypads keep logs.", "Study: re-examine the safe keypad."),
    ('f3', "She said one thing about the safe; the keypad says another.", "Notebook > Compare: Eleanor on the safe against the keypad log."),
    ('f6', "How long after the murder was the safe opened?", "Notebook > Compare: the pocket watch and the keypad log."),
    ('f8', "Did Edmund expect a visitor?", "Notebook > Compare: the pocket watch and the desk diary."),
    ('L2', "Follow the money named on the burnt page.", "Library: the briefcase on the reading table."),
    ('f4', "Two pieces of paper tell one story about money.", "Notebook > Compare: the burnt audit page and the registry certificate."),
    ('C1', "A killer needs somewhere to put a weapon.", "Conservatory: the fern planter."),
    ('C2', "Fresh soil means something is buried.", "Conservatory: dig in the spilled soil."),
    ('L3', "The weapon carried fibres. Where is the cloth?", "Library: under the window-seat cushion."),
    ('D1', "Who wore what at dinner?", "Dining Room: the seating chart."),
    ('f5', "Fibres and fabric.", "Notebook > Compare: the buried falcon and the grey wrap."),
    ('f21', "Whose wrap is it?", "Notebook > Compare: the seating chart and the grey wrap."),
    ('f19', "Weapon and hiding place.", "Notebook > Compare: the empty mantel and the buried falcon."),
    ('L1', "How could someone move unseen between rooms?", "Library: the service door."),
    ('K1', "Check the other alibis. The doctor says he was in the kitchen.", "Kitchen: the first-aid logbook."),
    ('K2', "The cook may have heard something.", "Kitchen: talk to Mrs. Pritchard."),
    ('f7', "A door click and hurried steps.", "Notebook > Compare: the service door and the cook's testimony."),
    ('D2', "Is there a written record of Thomas's evening?", "Dining Room: the silver tray."),
    ('f20', "Does the notebook agree with Thomas?", "Notebook > Compare: Thomas's notebook and his sighting."),
    ('q:julian:alibi', "Clear the others. Julian next.", "Interview Julian Blackwood: ask for his alibi."),
    ('B3', "Was Julian really where he says he was?", "Billiards Room: the table."),
    ('F2', "If not in the billiards room, then where?", "Entrance Hall: the gate monitor."),
    ('f10', "Julian's story against the gate record.", "Notebook > Compare: Julian's alibi against the gate log."),
    ('q:victoria:alibi', "And Lady Blackwood?", "Interview Victoria: ask for her alibi."),
    ('f12', "Lady Blackwood's story against the exchange log.", "Notebook > Compare: Victoria's alibi against the exchange log."),
    ('f13', "Dr. Hale's story against the logbook.", "Notebook > Compare: the first-aid logbook and Hale's alibi."),
    ('f16', "Thomas's story against the cook's.", "Notebook > Compare: the cook's testimony and Thomas's alibi."),
]

# --------------------------------------------------------------------------
#  THE REVEAL  (explained step by step; 'ev' = clue/finding ids that prove it)
# --------------------------------------------------------------------------
TRUTH_STEPS = [
    ("THE MOTIVE", "For 26 months Eleanor Voss siphoned 2.3 million pounds out of Blackwood Holdings into a Jersey shell "
                   "company, EV Holdings, which she alone owned. Edmund's forensic audit found it. At 7:30 he warned her "
                   "that 'the numbers don't lie', and he summoned her to the study for 9:15.", ['S6', 'L2', 'S7']),
    ("THE FALSE ALIBI", "Her only call that night, to London, ran from 8:30 to 8:52. She then claimed to have been on the "
                        "phone from nine until half past, a call that never existed. At the time of the murder she was "
                        "accounted for by no one.", ['F1', 'D1']),
    ("THE APPROACH", "At about 9:10 she slipped out through the library's service door and climbed the back stairs. Thomas "
                     "met her on the way up. At 9:12 Edmund told Thomas through the study door that he was 'in conference': "
                     "someone was already in there with him.", ['L1', 'D2']),
    ("THE MURDER", "At 9:17 Edmund turned his back on a woman he trusted. She took the bronze falcon from the mantel and "
                   "struck him once. His pocket watch shattered on the floor and stopped.", ['S1', 'S2', 'S3']),
    ("THE COVER-UP", "Two minutes later, at 9:19, she opened the safe with the CFO code, took the original audit binder and "
                     "burned the loose pages in the hearth. One charred fragment survived with the name EV Holdings.",
     ['S4', 'S5', 'S6']),
    ("THE ESCAPE", "At about 9:21 she hurried down the back stairs. The cook heard her, and the library door click. In the "
                   "conservatory she buried the falcon in a fern planter, and stuffed her blood-spattered grey cashmere "
                   "wrap under the library window seat. Fibres from the wrap clung to the falcon's wing.",
     ['K2', 'K3', 'C1', 'C2', 'L3']),
    ("EVERYONE ELSE", "Victoria was on the telephone to her solicitors from 9:02 to 9:41. Julian stood at the east gate "
                      "with Crane's man from 9:05 to 9:35. Dr. Hale was dressing the cook's hand from 9:05 to 9:32, and "
                      "Thomas joined them at a quarter past. Every one of them lied about something; none of them killed "
                      "Sir Edmund.", ['F1', 'F2', 'K1', 'K2']),
]

WRONG_ACCUSED = {
    'victoria': "Lady Blackwood is led away in front of the household. Her solicitors will clear her within the week, "
                "but the papers will not forget the photograph.",
    'julian': "Julian is arrested in the rain. Crane's men are delighted: a debtor in custody is a debtor who can be "
              "'persuaded' by his friends inside.",
    'hale': "Dr. Hale's hearing before the Medical Council is suddenly the least of his problems. He is released, and "
            "ruined, by lunchtime.",
    'thomas': "Forty-one years of service end with handcuffs. The household stands silent as Thomas Grey is led out.",
}

# ==========================================================================
#  ENGINE: helpers, audio, game rules
# ==========================================================================
import pygame

W, H = 1280, 720
GOLD = (214, 178, 98); GOLD_D = (140, 112, 58); CRIM = (186, 40, 52); CRIM_D = (96, 20, 28)
PAPER = (228, 214, 182); PAPER_D = (196, 180, 144); INK = (46, 34, 26); BG = (9, 9, 13)
WHITE = (236, 232, 222); GREY = (140, 138, 146); GREY_D = (84, 82, 92); GREEN = (96, 176, 116)
BLUE = (110, 150, 200); AMBER = (255, 190, 90)
KIND_COL = {'contradiction': (210, 60, 64), 'link': (214, 178, 98), 'alibi': (96, 176, 116)}

_FC = {}
def F(size, bold=False, italic=False, kind='serif'):
    key = (size, bold, italic, kind)
    f = _FC.get(key)
    if f is None:
        names = {'serif': 'georgia,palatinolinotype,timesnewroman,liberationserif,dejavuserif',
                 'sans': 'segoeui,calibri,arial,liberationsans,dejavusans',
                 'mono': 'couriernew,consolas,liberationmono,dejavusansmono'}[kind]
        f = pygame.font.SysFont(names, size, bold=bold, italic=italic)
        _FC[key] = f
    return f

def draw_text(surf, s, font, col, pos, anchor='topleft', shadow=None, alpha=None):
    img = font.render(s, True, col)
    if alpha is not None:
        img.set_alpha(alpha)
    r = img.get_rect()
    setattr(r, anchor, pos)
    if shadow:
        sh = font.render(s, True, shadow)
        if alpha is not None:
            sh.set_alpha(alpha)
        surf.blit(sh, (r.x + 2, r.y + 2))
    surf.blit(img, r)
    return r

def wrap(s, font, width):
    out = []
    for para in s.split('\n'):
        if not para.strip():
            out.append('')
            continue
        lead = len(para) - len(para.lstrip(' '))
        indent = ' ' * lead
        words = para.strip().split(' ')
        line = ''
        first = True
        for w in words:
            test = (line + ' ' + w) if line else w
            if font.size(indent + test if first else test)[0] <= width:
                line = test
            else:
                out.append((indent if first else '') + line)
                first = False
                line = w
        out.append((indent if first else '') + line)
    return out

def draw_lines(surf, lines, font, col, pos, lh, nchars=None, shadow=None):
    x, y = pos
    left = nchars
    for ln in lines:
        if left is not None:
            if left <= 0:
                break
            part = ln[:left]
            left -= len(ln) + 1
        else:
            part = ln
        if part:
            if shadow:
                surf.blit(font.render(part, True, shadow), (x + 1, y + 1))
            surf.blit(font.render(part, True, col), (x, y))
        y += lh
    return y

_PC = {}
def panel(surf, rect, fill=(16, 15, 20, 228), border=(120, 98, 58), radius=10, bw=2):
    rect = pygame.Rect(rect)
    key = (rect.w, rect.h, fill, border, radius, bw)
    s = _PC.get(key)
    if s is None:
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(s, fill, s.get_rect(), border_radius=radius)
        if border:
            pygame.draw.rect(s, border, s.get_rect(), bw, border_radius=radius)
        _PC[key] = s
    surf.blit(s, rect.topleft)

_GC = {}
def radial(radius, color, strength=255, power=2.0):
    key = (radius, color, strength, power)
    s = _GC.get(key)
    if s is None:
        n = 40
        small = pygame.Surface((n, n), pygame.SRCALPHA)
        c = (n - 1) / 2
        for y in range(n):
            for x in range(n):
                d = math.hypot(x - c, y - c) / c
                a = max(0.0, 1 - d) ** power
                small.set_at((x, y), (color[0], color[1], color[2], int(strength * a)))
        s = pygame.transform.smoothscale(small, (radius * 2, radius * 2))
        _GC[key] = s
    return s

_AC = {}
def radial_add(radius, color, power=2.0):
    key = (radius, color, power)
    s = _AC.get(key)
    if s is None:
        n = 40
        small = pygame.Surface((n, n))
        c = (n - 1) / 2
        for y in range(n):
            for x in range(n):
                d = math.hypot(x - c, y - c) / c
                a = max(0.0, 1 - d) ** power
                small.set_at((x, y), (int(color[0] * a), int(color[1] * a), int(color[2] * a)))
        s = pygame.transform.smoothscale(small, (radius * 2, radius * 2))
        _AC[key] = s
    return s

def add_glow(surf, pos, radius, color, power=2.0, k=1.0):
    g = radial_add(int(radius), tuple(int(c * k) for c in color), power)
    surf.blit(g, (pos[0] - radius, pos[1] - radius), special_flags=pygame.BLEND_RGB_ADD)

_VIG = None
def vignette(surf, strength=210):
    global _VIG
    if _VIG is None:
        n_w, n_h = 64, 36
        small = pygame.Surface((n_w, n_h), pygame.SRCALPHA)
        for y in range(n_h):
            for x in range(n_w):
                dx = (x - n_w / 2) / (n_w / 2); dy = (y - n_h / 2) / (n_h / 2)
                d = min(1.0, math.hypot(dx, dy) / 1.2)
                small.set_at((x, y), (0, 0, 0, int(strength * d ** 2.4)))
        _VIG = pygame.transform.smoothscale(small, (W, H))
    surf.blit(_VIG, (0, 0))

def v_gradient(w, h, top, bottom):
    s = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        pygame.draw.line(s, tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)), (0, y), (w, y))
    return s

def lerp(a, b, t):
    return a + (b - a) * t

def clamp(v, a, b):
    return max(a, min(b, v))

def fmt_time(t):
    t = max(0, int(t))
    return '%02d:%02d' % (t // 60, t % 60)

def clock_str(minute):
    h, m = divmod(minute, 60)
    return '%d:%02d PM' % (h - 12 if h > 12 else h, m)

# --------------------------------------------------------------------------
#  AUDIO  (everything is synthesised, so the game ships as a single file)
# --------------------------------------------------------------------------
class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.snd = {}
        self.rain_ch = None
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
            pygame.mixer.init(22050, -16, 1, 512)
            self.ok = True
        except Exception:
            return
        try:
            self._build()
        except Exception:
            self.ok = False

    def _mk(self, samples, vol=0.5):
        a = array.array('h', [int(clamp(s, -1, 1) * 32000) for s in samples])
        snd = pygame.mixer.Sound(buffer=a.tobytes())
        snd.set_volume(vol)
        return snd

    def _build(self):
        sr = 22050
        def tone(freqs, dur, decay, vol=0.5, noise=0.0):
            n = int(sr * dur); out = []
            for i in range(n):
                t = i / sr
                env = math.exp(-t * decay) * min(1.0, i / 60.0)
                v = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
                if noise:
                    v += (random.random() * 2 - 1) * noise
                out.append(v * env)
            return out
        self.snd['click'] = self._mk(tone([1500, 900], 0.05, 70), 0.30)
        self.snd['tick'] = self._mk(tone([2200], 0.02, 160), 0.12)
        self.snd['chime'] = self._mk(tone([660, 990, 1320], 0.7, 5), 0.38)
        self.snd['good'] = self._mk(tone([523, 659, 784], 0.6, 5), 0.42)
        self.snd['bad'] = self._mk(tone([196, 185], 0.5, 6, noise=0.05), 0.45)
        self.snd['sting'] = self._mk(tone([110, 131, 165, 82], 1.8, 1.6, noise=0.02), 0.55)
        self.snd['paper'] = self._mk([ (random.random() * 2 - 1) * math.exp(-i / 900.0) * 0.5 for i in range(int(sr * 0.16))], 0.35)
        self.snd['alarm'] = self._mk(tone([880], 0.12, 22), 0.25)
        # thunder: low-passed noise with long decay
        n = int(sr * 3.0); out = []; lp = 0.0
        for i in range(n):
            lp += ((random.random() * 2 - 1) - lp) * 0.03
            env = math.exp(-i / sr * 1.1) * min(1.0, i / 3000.0)
            out.append(lp * 9 * env)
        self.snd['thunder'] = self._mk(out, 0.65)
        # rain loop: bright noise
        n = sr * 2; out = []; lp = 0.0
        for i in range(n):
            x = random.random() * 2 - 1
            lp += (x - lp) * 0.5
            out.append((x - lp) * 0.28)
        self.snd['rain'] = self._mk(out, 0.20)

    def play(self, name, vol=1.0):
        if self.ok and not self.muted and name in self.snd:
            ch = self.snd[name].play()
            if ch:
                ch.set_volume(vol)

    def start_rain(self):
        if self.ok and self.rain_ch is None and not self.muted:
            self.rain_ch = self.snd['rain'].play(loops=-1)

    def toggle(self):
        self.muted = not self.muted
        if self.ok:
            if self.muted:
                pygame.mixer.stop()
                self.rain_ch = None
            else:
                self.start_rain()
        return self.muted

AUDIO = None
def sfx(name, vol=1.0):
    if AUDIO:
        AUDIO.play(name, vol)

# --------------------------------------------------------------------------
#  ATMOSPHERE
# --------------------------------------------------------------------------
class Rain:
    def __init__(self, w=W, h=H, n=170, slope=0.22):
        self.w, self.h, self.slope = w, h, slope
        self.d = [[random.uniform(0, w), random.uniform(0, h), random.uniform(500, 900), random.uniform(8, 20)] for _ in range(n)]
    def update(self, dt):
        for d in self.d:
            d[1] += d[2] * dt
            d[0] += d[2] * self.slope * dt * -1
            if d[1] > self.h:
                d[1] = -20; d[0] = random.uniform(0, self.w + 200)
    def draw(self, surf, bright=1.0):
        for x, y, sp, ln in self.d:
            c = int(60 + (sp - 500) / 400 * 70)
            c = int(c * bright)
            pygame.draw.line(surf, (c - 20, c, c + 30), (x, y), (x + ln * self.slope, y - ln))

class Lightning:
    def __init__(self):
        self.timer = random.uniform(3, 8); self.flash = 0.0; self.surf = pygame.Surface((W, H)); self.surf.fill((190, 205, 255))
        self.queue = []
    def update(self, dt):
        strike = False
        self.timer -= dt
        if self.timer <= 0:
            self.timer = random.uniform(7, 15)
            self.queue = [0.0, 0.12, 0.2]
            self.flash = 1.0
            strike = True
        self.flash = max(0.0, self.flash - dt * 2.8)
        return strike
    def draw(self, surf, k=0.55):
        if self.flash > 0.02:
            self.surf.set_alpha(int(255 * self.flash * k))
            surf.blit(self.surf, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

class Typer:
    def __init__(self, text, cps=70):
        self.text = text; self.t = 0.0; self.cps = cps
    def update(self, dt):
        self.t += dt * self.cps
    @property
    def n(self):
        return min(len(self.text), int(self.t))
    @property
    def done(self):
        return self.n >= len(self.text)
    def skip(self):
        self.t = len(self.text) + 5

class Toasts:
    def __init__(self):
        self.items = []
    def add(self, text, col=GOLD, life=4.2):
        self.items.append(dict(text=text, col=col, t=0.0, life=life))
        if len(self.items) > 5:
            self.items.pop(0)
    def update(self, dt):
        for it in self.items:
            it['t'] += dt
        self.items = [i for i in self.items if i['t'] < i['life']]
    def draw(self, surf):
        y = 62
        for it in self.items:
            a = min(1.0, it['t'] / 0.25, (it['life'] - it['t']) / 0.5)
            f = F(16, kind='sans')
            lines = wrap(it['text'], f, 330)
            h = 16 + 22 * len(lines)
            r = pygame.Rect((W - 352) // 2, y - int((1 - min(1.0, it['t'] / 0.25)) * 20), 352, h)
            tmp = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            pygame.draw.rect(tmp, (18, 16, 22, 235), tmp.get_rect(), border_radius=8)
            pygame.draw.rect(tmp, it['col'], tmp.get_rect(), 2, border_radius=8)
            pygame.draw.rect(tmp, it['col'], (0, 0, 6, r.h), border_top_left_radius=8, border_bottom_left_radius=8)
            for i, ln in enumerate(lines):
                tmp.blit(f.render(ln, True, WHITE), (16, 8 + 22 * i))
            tmp.set_alpha(int(255 * max(0, a)))
            surf.blit(tmp, r.topleft)
            y += h + 8

class Button:
    def __init__(self, rect, label, cb, kind='gold', size=20, enabled=True, sub=None):
        self.rect = pygame.Rect(rect); self.label = label; self.cb = cb; self.kind = kind
        self.size = size; self.enabled = enabled; self.active = False; self.sub = sub; self.pulse = False
    def draw(self, surf, mouse, t):
        hov = self.enabled and self.rect.collidepoint(mouse)
        pal = {'gold': (GOLD, (28, 24, 18)), 'red': (CRIM, (40, 12, 16)), 'green': (GREEN, (14, 34, 22)),
               'ghost': (GREY, (14, 14, 18)), 'tab': (GOLD_D, (18, 16, 18))}[self.kind]
        col, fill = pal
        if not self.enabled:
            col = GREY_D; fill = (16, 16, 18)
        if hov or self.active:
            fill = tuple(min(255, c + 22) for c in fill)
            col = tuple(min(255, c + 36) for c in col)
        if self.pulse and self.enabled:
            k = 0.5 + 0.5 * math.sin(t * 5)
            col = tuple(int(c + (255 - c) * 0.35 * k) for c in col)
        if hov:
            add_glow(surf, self.rect.center, max(self.rect.w, 60) // 2 + 40, col, 2.4, 0.22)
        panel(surf, self.rect, fill + (240,), col, 8, 2)
        f = F(self.size, bold=True, kind='serif')
        tcol = col if not (hov or self.active) else WHITE
        if not self.enabled:
            tcol = GREY_D
        if self.sub:
            draw_text(surf, self.label, f, tcol, (self.rect.centerx, self.rect.centery - 8), 'center')
            draw_text(surf, self.sub, F(13, kind='sans'), GREY, (self.rect.centerx, self.rect.centery + 12), 'center')
        else:
            draw_text(surf, self.label, f, tcol, self.rect.center, 'center')
    def click(self, pos):
        if self.enabled and self.rect.collidepoint(pos):
            sfx('click')
            if self.cb:
                self.cb()
            return True
        return False

class Scroller:
    """Vertical scroll helper for lists."""
    def __init__(self, rect):
        self.rect = pygame.Rect(rect); self.off = 0; self.content = 0
    def wheel(self, dy):
        self.off = clamp(self.off - dy * 46, 0, max(0, self.content - self.rect.h))
    def clampit(self):
        self.off = clamp(self.off, 0, max(0, self.content - self.rect.h))
    def draw_bar(self, surf):
        if self.content > self.rect.h:
            k = self.rect.h / self.content
            bh = max(30, int(self.rect.h * k))
            by = self.rect.y + int((self.rect.h - bh) * (self.off / max(1, self.content - self.rect.h)))
            pygame.draw.rect(surf, (60, 54, 44), (self.rect.right + 4, self.rect.y, 6, self.rect.h), border_radius=3)
            pygame.draw.rect(surf, GOLD_D, (self.rect.right + 4, by, 6, bh), border_radius=3)

# --------------------------------------------------------------------------
#  GAME RULES  (pure logic, no drawing)
# --------------------------------------------------------------------------
MOTIVE_CLUE = {'victoria': 'M1', 'julian': 'B1', 'hale': 'S8', 'thomas': 'S9', 'eleanor': 'L2'}

def stmt_id(sid, topic):
    return '%s:%s' % (sid, topic)

class Game:
    def __init__(self, diff):
        self.diff = diff
        self.cfg = DIFFS[diff]
        self.time_left = float(self.cfg['time'])
        self.score = 0
        self.found = []
        self.asked = []
        self.statements = []
        self.findings = []
        self.hints_used = 0
        self.hint_count = {}
        self.wrong_compares = 0
        self.tried = set()
        self.visited = set()
        self.presented = set()
        self.examined = set()
        self.active = False
        self.accused = None
        self.timed_out = False
        self.parts = dict(clues=0, statements=0, findings=0, hints=0, penalties=0)
        self.board_pos = {}
        self.log = []

    # ---- state queries
    def has(self, tok):
        return (tok in self.asked) if tok.startswith('q:') else (tok in self.found)
    def req_ok(self, reqs):
        return all(self.has(r) for r in reqs)
    def clue_open(self, cid):
        return self.req_ok(CLUES[cid]['req'])
    def questions(self, sid):
        out = []
        for topic, label, ans, req in QUESTIONS[sid]:
            out.append(dict(topic=topic, label=label, answer=ans, req=req,
                            open=self.req_ok(req), done=('q:' + stmt_id(sid, topic)) in self.asked))
        return out
    def item_ok(self, item):
        if ':' in item:
            return ('q:' + item) in self.asked
        return item in self.found
    def items(self):
        return list(self.found) + [s['id'] for s in self.statements]
    def snapshot(self):
        s = set()
        for cid in CLUES:
            if cid not in self.found and self.clue_open(cid):
                s.add(('c', cid))
        for sid in SUSPECT_ORDER:
            for q in self.questions(sid):
                if q['open'] and not q['done']:
                    s.add(('q', sid, q['topic']))
        return s
    def describe_lead(self, lead, detail=True):
        if lead[0] == 'c':
            c = CLUES[lead[1]]
            if not c['hidden']:
                return None
            if detail:
                obj = [o for o in ROOMS[c['room']]['objects'] if o.get('clue') == lead[1]][0]
                return 'New lead: examine the %s (%s).' % (obj['label'].lower(), ROOMS[c['room']]['name'])
            return 'A hidden detail has come within reach...'
        sid, topic = lead[1], lead[2]
        lab = [q for q in QUESTIONS[sid] if q[0] == topic][0][1]
        if detail:
            return 'New question for %s: "%s"' % (SUSPECTS[sid]['short'], lab)
        return 'A suspect has something new to answer for...'

    # ---- actions
    def find_clue(self, cid):
        if cid in self.found:
            return 0
        self.found.append(cid)
        p = CLUES[cid]['pts']
        self.score += p; self.parts['clues'] += p
        return p
    def ask(self, sid, topic):
        for t, label, ans, req in QUESTIONS[sid]:
            if t == topic:
                tok = 'q:' + stmt_id(sid, topic)
                new = tok not in self.asked
                if new:
                    self.asked.append(tok)
                    self.statements.append(dict(id=stmt_id(sid, topic), suspect=sid, topic=topic, q=label, a=ans))
                    self.score += 10; self.parts['statements'] += 10
                return ans, new
        return '', False
    def present(self, sid, cid):
        new = (sid, cid) not in self.presented
        self.presented.add((sid, cid))
        return PRESENT.get((sid, cid), PRESENT_DEFAULT), new
    def compare(self, a, b):
        pair = frozenset((a, b))
        for fid, f in FINDINGS.items():
            if frozenset((f['a'], f['b'])) == pair:
                if fid in self.findings:
                    return 'dup', f
                self.findings.append(fid)
                self.score += f['pts']; self.parts['findings'] += f['pts']
                return 'new', f
        if pair not in self.tried:
            self.tried.add(pair)
            self.wrong_compares += 1
            pen = self.cfg['wrong_cmp']
            if pen:
                self.score -= pen; self.parts['penalties'] += pen
        return 'none', None
    def suspect_status(self, sid):
        if any(f in self.findings for f in CLEAR_FINDINGS.get(sid, [])):
            return 'cleared'
        if sid == KILLER and any(f in self.findings for f in BREAKERS):
            return 'broken'
        return 'open'
    def goal_done(self, tok):
        if tok in FINDINGS:
            return tok in self.findings
        return self.has(tok)
    def goal_ready(self, tok):
        if tok in FINDINGS:
            f = FINDINGS[tok]
            return self.item_ok(f['a']) and self.item_ok(f['b'])
        if tok.startswith('q:'):
            _, sid, topic = tok.split(':')
            for t, l, a, req in QUESTIONS[sid]:
                if t == topic:
                    return self.req_ok(req)
            return False
        return self.clue_open(tok)
    def hint(self):
        """returns (text, cost, tag)  tag in ok/limit/none"""
        if self.hints_used >= self.cfg['hints']:
            return "You have used every hint available on this difficulty.", 0, 'limit'
        for tok, h1, h2 in HINT_GOALS:
            if self.goal_done(tok) or not self.goal_ready(tok):
                continue
            n = self.hint_count.get(tok, 0)
            self.hint_count[tok] = n + 1
            cost = self.cfg['hint_cost'] * (2 if n >= 1 else 1)
            self.hints_used += 1
            self.score -= cost; self.parts['hints'] += cost
            return (h2 if n >= 1 else h1), cost, 'ok'
        return ("The main thread of the case is laid out. Anything left is detail: review the board and your "
                "notebook, and when you are certain, make your accusation."), 0, 'none'
    def key_count(self):
        return sum(1 for f in KEY_FINDINGS if f in self.findings)
    def cleared_count(self):
        return sum(1 for s in SUSPECT_ORDER if s != KILLER and self.suspect_status(s) == 'cleared')
    def ending(self):
        if self.timed_out and self.accused is None:
            return 'timeout'
        if self.accused != KILLER:
            return 'wrong'
        k = self.key_count()
        if k >= 8 and self.cleared_count() >= 3:
            return 'perfect'
        if k >= 4 and any(f in self.findings for f in BREAKERS):
            return 'solid'
        return 'weak'
    def final(self):
        e = self.ending()
        bonus = {'perfect': 2000, 'solid': 1200, 'weak': 300, 'wrong': -400, 'timeout': 0}[e]
        tb = int(self.time_left) * 2 if e in ('perfect', 'solid', 'weak') else 0
        base = self.score
        total = max(0, int((base + bonus + tb) * self.cfg['mult']))
        rank = 'S' if total >= 6500 else 'A' if total >= 5000 else 'B' if total >= 3500 else 'C' if total >= 2000 else 'D'
        if e in ('wrong', 'timeout'):
            rank = 'D' if total < 2500 else 'C'
        if e == 'weak' and rank in ('S', 'A'):
            rank = 'B'
        return dict(base=base, bonus=bonus, time_bonus=tb, mult=self.cfg['mult'], total=total, rank=rank, ending=e)

ENDINGS = {
    'perfect': ("CASE CLOSED", "THE LAST ALIBI", GREEN,
                "Confronted with the wrap, the falcon, the keypad and the phone log, Eleanor Voss stops denying and "
                "starts bargaining; then she simply stops. She confesses before dawn. The audit binder is recovered "
                "from her car. Every thread you pulled was the right one, and every other suspect walks free, "
                "their secrets intact but their names clear."),
    'solid': ("JUSTICE SERVED", "A SOLID CASE", GREEN,
              "Eleanor Voss is arrested at the manor. The alibi collapses, the physical evidence holds, and a jury "
              "takes under two hours. You did not unravel every thread, but you pulled the right ones."),
    'weak': ("INSUFFICIENT EVIDENCE", "THE RIGHT PERSON, THE WRONG CASE", AMBER,
             "You named the killer, but your file could not carry it. Eleanor Voss's solicitor takes the case "
             "apart in forty minutes; the charge is dropped. She boards a flight to Jersey that night. You were "
             "right. It simply does not matter."),
    'wrong': ("A WRONG ARREST", "THE KILLER WALKS", CRIM,
              "While you fill in the paperwork on the wrong person, Eleanor Voss calmly collects her coat. By the time "
              "the error is understood, the audit binder is ash and its owner is in Jersey."),
    'timeout': ("TIME HAS RUN OUT", "THE TRAIL GOES COLD", CRIM,
                "Dawn breaks over Blackwood Manor. The guests are free to leave, and one of them does so with a "
                "quiet smile. Without an arrest, the case grows cold."),
}

HOWTO = ("HOW TO PLAY\n\n"
         "Sir Edmund Blackwood is dead. One of five people did it. The solution is fixed: every clue points to the "
         "same truth, so work out who from the evidence.\n\n"
         "MAP  - click a room to investigate. Click objects in the room to examine them. Some details stay hidden "
         "until you learn what to look for.\n"
         "SUSPECTS  - interview them from the map. Ask questions, and present evidence to see how they react. New "
         "questions unlock as you find clues.\n"
         "NOTEBOOK  - evidence, statements and the timeline are recorded automatically. In COMPARE, pick two items "
         "to expose a contradiction or confirm an alibi.\n"
         "BOARD  - drag cards around the detective board. Red string means a contradiction, gold a link, green a "
         "cleared alibi.\n"
         "HINTS cost points. The clock never stops (except on PAUSE).\n"
         "ACCUSE when you are sure. You get one shot.\n\n"
         "Keys: N notebook, B board, M map, Esc pause, S sound, F11 fullscreen.")

# ==========================================================================
#  ART: furniture painters and suspect portraits (all procedural)
# ==========================================================================
WOOD = (96, 60, 38); WOOD_D = (56, 34, 22); WOOD_L = (140, 94, 58); BRASS = (190, 150, 70)

def _wood(s, r, base=WOOD, rad=6):
    pygame.draw.rect(s, (24, 16, 12), r.inflate(6, 6), border_radius=rad + 2)
    pygame.draw.rect(s, base, r, border_radius=rad)
    pygame.draw.rect(s, tuple(min(255, c + 22) for c in base), (r.x + 3, r.y + 3, r.w - 6, 4), border_radius=2)

def p_rug(s, r, t, o):
    pygame.draw.rect(s, (84, 26, 34), r, border_radius=4)
    pygame.draw.rect(s, (160, 118, 64), r.inflate(-16, -16), 3, border_radius=4)
    pygame.draw.rect(s, (124, 62, 50), r.inflate(-46, -46), 2)
    pygame.draw.ellipse(s, (108, 40, 46), r.inflate(-int(r.w * .5), -int(r.h * .45)))

def p_mantel(s, r, t, o):
    _wood(s, r, WOOD_L, 3)
    for x in (r.x + 22, r.right - 22):
        pygame.draw.rect(s, BRASS, (x - 3, r.y - 10, 6, 22))
        pygame.draw.circle(s, (250, 220, 150), (x, r.y - 14), 3)
    pygame.draw.rect(s, (112, 92, 76), (r.centerx - 28, r.y + 7, 56, r.h - 12), 1)   # dust outline of missing statue
    pygame.draw.line(s, (112, 92, 76), (r.centerx - 28, r.y + 9), (r.centerx + 28, r.y + 9), 1)

def p_hearth(s, r, t, o):
    pygame.draw.rect(s, (46, 36, 34), r.inflate(20, 12), border_radius=4)
    pygame.draw.rect(s, (12, 8, 8), r)
    k = 0.75 + 0.25 * math.sin(t * 9 + 1) + 0.08 * math.sin(t * 23)
    for i in range(7):
        x = r.x + 20 + i * (r.w - 40) / 6
        pygame.draw.circle(s, (int(220 * k), int(90 * k), 20), (int(x), r.bottom - 14 - (i % 3) * 5), 6)
    pygame.draw.ellipse(s, (70, 66, 64), (r.x + 28, r.bottom - 24, r.w - 56, 14))
    pygame.draw.rect(s, (34, 26, 22), (r.x + 50, r.bottom - 16, r.w - 100, 6))
    add_glow(s, r.center, 130, (255, 110, 30), 2.0, 0.55 * k)

def p_safe(s, r, t, o):
    pygame.draw.rect(s, (20, 22, 26), r.inflate(8, 8), border_radius=6)
    pygame.draw.rect(s, (10, 10, 12), r, border_radius=4)
    pygame.draw.polygon(s, (100, 106, 114), [(r.x - 6, r.y + 6), (r.x + 38, r.y + 18), (r.x + 38, r.bottom - 18), (r.x - 6, r.bottom - 6)])
    pygame.draw.circle(s, (170, 176, 184), (r.x + 16, r.centery), 9, 2)
    pygame.draw.rect(s, (60, 64, 70), (r.x + 52, r.y + 20, r.w - 70, 22))
    pygame.draw.rect(s, (60, 64, 70), (r.x + 52, r.y + 52, r.w - 70, 22))   # empty shelves
    pygame.draw.rect(s, (130, 40, 40), (r.x + 52, r.bottom - 38, r.w - 70, 12), 1)

def p_keypad(s, r, t, o):
    pygame.draw.rect(s, (24, 26, 30), r, border_radius=5)
    pygame.draw.rect(s, (90, 94, 100), r, 1, border_radius=5)
    for i in range(3):
        for j in range(4):
            pygame.draw.circle(s, (130, 134, 140), (r.x + 12 + i * 11, r.y + 8 + j * 9), 3)
    led = (255, 60, 50) if int(t * 2) % 2 == 0 else (90, 20, 20)
    pygame.draw.circle(s, led, (r.right - 16, r.y + 12), 5)
    pygame.draw.rect(s, (20, 70, 40), (r.right - 36, r.y + 24, 28, 14))

def p_body(s, r, t, o):
    pygame.draw.ellipse(s, (88, 8, 12), (r.x - 8, r.y + 4, 70, r.h - 6))                 # blood pool
    for dx, w in ((0, 1), ):
        pass
    pygame.draw.rect(s, (30, 30, 40), (r.x + 36, r.y + 14, 96, r.h - 28), border_radius=14)  # torso
    pygame.draw.rect(s, (24, 24, 32), (r.x + 128, r.y + 20, 44, 20), border_radius=8)    # legs
    pygame.draw.rect(s, (24, 24, 32), (r.x + 128, r.y + r.h - 40, 44, 20), border_radius=8)
    pygame.draw.circle(s, (210, 176, 150), (r.x + 28, r.centery), 22)                    # head
    pygame.draw.circle(s, (210, 210, 218), (r.x + 28, r.centery), 22, 1)
    pygame.draw.circle(s, (170, 170, 176), (r.x + 20, r.centery - 4), 12)                # grey hair
    pygame.draw.line(s, (30, 30, 40), (r.x + 56, r.y + 16), (r.x + 20, r.y - 4), 8)      # arms
    pygame.draw.line(s, (30, 30, 40), (r.x + 56, r.bottom - 16), (r.x + 20, r.bottom + 4), 8)
    pygame.draw.rect(s, (230, 230, 236), r.inflate(8, 8), 1, border_radius=20)           # chalk outline

def p_watch(s, r, t, o):
    pygame.draw.circle(s, (40, 30, 10), r.center, 21)
    pygame.draw.circle(s, (212, 176, 72), r.center, 18)
    pygame.draw.circle(s, (240, 232, 208), r.center, 14)
    pygame.draw.line(s, (30, 30, 30), r.center, (r.centerx + 2, r.centery - 11), 2)
    pygame.draw.line(s, (30, 30, 30), r.center, (r.centerx - 8, r.centery - 3), 2)
    pygame.draw.line(s, (60, 60, 60), (r.centerx - 10, r.centery - 12), (r.centerx + 8, r.centery + 12), 1)
    pygame.draw.line(s, (60, 60, 60), (r.centerx + 8, r.centery - 12), (r.centerx - 6, r.centery + 10), 1)

def p_desk(s, r, t, o):
    _wood(s, r, WOOD)
    pygame.draw.rect(s, (30, 52, 44), r.inflate(-26, -30), border_radius=3)
    pygame.draw.rect(s, (226, 214, 184), (r.x + 28, r.y + 22, 52, 36))
    pygame.draw.rect(s, (200, 186, 150), (r.x + 36, r.y + 30, 52, 36))
    pygame.draw.circle(s, (240, 200, 90), (r.right - 36, r.y + 28), 11)
    pygame.draw.circle(s, (80, 60, 30), (r.right - 36, r.y + 28), 11, 2)
    add_glow(s, (r.right - 36, r.y + 28), 70, (255, 190, 90), 2.0, 0.5)

def p_drawer(s, r, t, o):
    _wood(s, r, WOOD_D, 4)
    pygame.draw.rect(s, BRASS, (r.centerx - 14, r.centery - 3, 28, 6), border_radius=3)
    pygame.draw.circle(s, (20, 14, 8), (r.centerx, r.y + 10), 3)

def p_tray(s, r, t, o):
    pygame.draw.rect(s, (110, 110, 118), r, border_radius=6)
    pygame.draw.rect(s, (170, 172, 180), r, 2, border_radius=6)
    pygame.draw.rect(s, (226, 214, 184), (r.x + 10, r.y + 8, r.w - 24, r.h - 18))
    pygame.draw.rect(s, (206, 192, 156), (r.x + 16, r.y + 12, r.w - 24, r.h - 18))

def p_shelves(s, r, t, o):
    _wood(s, r, WOOD_D, 3)
    rng = random.Random(o['id'] + str(r.x))
    x = r.x + 5
    while x < r.right - 8:
        w = rng.randint(4, 9)
        c = rng.choice([(110, 30, 34), (30, 60, 90), (40, 80, 50), (120, 90, 40), (80, 50, 90), (60, 40, 30)])
        pygame.draw.rect(s, c, (x, r.y + 6, w, r.h - 12))
        x += w + 1

def p_armchair(s, r, t, o):
    pygame.draw.rect(s, (28, 16, 14), r.inflate(6, 6), border_radius=18)
    pygame.draw.rect(s, (92, 36, 30), r, border_radius=18)
    pygame.draw.rect(s, (112, 48, 38), r.inflate(-30, -30), border_radius=12)
    pygame.draw.rect(s, (130, 60, 44), (r.x + 4, r.y + 4, 16, r.h - 8), border_radius=8)
    pygame.draw.rect(s, (130, 60, 44), (r.right - 20, r.y + 4, 16, r.h - 8), border_radius=8)

def p_table(s, r, t, o):
    _wood(s, r, WOOD, 10)
    pygame.draw.circle(s, (240, 200, 90), (r.x + r.w // 4, r.y + r.h // 3), 9)
    add_glow(s, (r.x + r.w // 4, r.y + r.h // 3), 60, (255, 190, 90), 2.0, 0.4)
    pygame.draw.rect(s, (230, 216, 186), (r.centerx, r.centery - 10, 36, 24))

def p_longtable(s, r, t, o):
    pygame.draw.rect(s, (22, 16, 14), r.inflate(8, 8), border_radius=10)
    pygame.draw.rect(s, (214, 206, 190), r, border_radius=8)
    pygame.draw.rect(s, (190, 180, 164), r.inflate(-14, -14), 1, border_radius=6)
    for i in range(4):
        for yy in (r.y + 22, r.bottom - 22):
            pygame.draw.circle(s, (240, 238, 232), (r.x + 50 + i * (r.w - 100) // 3, yy), 14)
            pygame.draw.circle(s, (170, 168, 160), (r.x + 50 + i * (r.w - 100) // 3, yy), 14, 1)
    for i in range(3):
        cx = r.x + 110 + i * 150
        pygame.draw.rect(s, (240, 230, 200), (cx - 3, r.centery - 12, 6, 18))
        fl = 0.8 + 0.2 * math.sin(t * 10 + i)
        pygame.draw.circle(s, (255, int(180 * fl), 70), (cx, r.centery - 16), 4)
        add_glow(s, (cx, r.centery - 14), 60, (255, 170, 80), 2.0, 0.45 * fl)

def p_phone(s, r, t, o):
    pygame.draw.rect(s, (20, 20, 22), r, border_radius=8)
    pygame.draw.rect(s, (60, 60, 66), r, 1, border_radius=8)
    pygame.draw.rect(s, (36, 36, 40), (r.x + 6, r.y - 8, r.w - 12, 14), border_radius=7)
    for i in range(3):
        for j in range(3):
            pygame.draw.circle(s, (130, 130, 136), (r.centerx - 14 + i * 14, r.centery - 8 + j * 9), 3)

def p_case(s, r, t, o):
    pygame.draw.rect(s, (24, 14, 8), r.inflate(6, 6), border_radius=8)
    pygame.draw.rect(s, (112, 66, 34), r, border_radius=7)
    pygame.draw.rect(s, (80, 46, 24), (r.x, r.centery - 2, r.w, 4))
    pygame.draw.rect(s, BRASS, (r.centerx - 8, r.centery - 6, 16, 12), border_radius=2)
    pygame.draw.rect(s, (80, 46, 24), (r.centerx - 16, r.y - 7, 32, 8), 3, border_radius=4)

def p_seat(s, r, t, o):
    pygame.draw.rect(s, (24, 16, 12), r.inflate(8, 8), border_radius=10)
    pygame.draw.rect(s, (46, 84, 90), r, border_radius=10)
    pygame.draw.rect(s, (66, 110, 116), (r.x + 8, r.y + 8, r.w // 2 - 12, r.h - 16), border_radius=8)
    pygame.draw.rect(s, (66, 110, 116), (r.x + r.w // 2 + 4, r.y + 8, r.w // 2 - 12, r.h - 16), border_radius=8)
    pygame.draw.circle(s, (30, 56, 60), (r.centerx, r.centery), 4)

def p_door(s, r, t, o):
    pygame.draw.rect(s, (22, 14, 10), r.inflate(8, 8), border_radius=3)
    pygame.draw.rect(s, (86, 54, 34), r, border_radius=3)
    for i in range(2):
        pygame.draw.rect(s, (66, 40, 26), (r.x + 5, r.y + 8 + i * (r.h // 2 - 4), r.w - 10, r.h // 2 - 16), 2)
    pygame.draw.circle(s, BRASS, (r.x + 8 if r.x > 400 else r.right - 8, r.centery), 4)

def p_glassdoor(s, r, t, o):
    pygame.draw.rect(s, (30, 56, 66), r, border_radius=3)
    pygame.draw.rect(s, (120, 170, 190), r, 2, border_radius=3)
    pygame.draw.line(s, (120, 170, 190), (r.centerx, r.y), (r.centerx, r.bottom), 2)

def p_globe(s, r, t, o):
    pygame.draw.circle(s, (24, 16, 12), r.center, r.w // 2 + 4)
    pygame.draw.circle(s, (40, 80, 110), r.center, r.w // 2)
    pygame.draw.ellipse(s, (70, 120, 70), (r.x + 14, r.y + 16, 26, 22))
    pygame.draw.ellipse(s, (70, 120, 70), (r.x + 40, r.y + 38, 20, 24))
    pygame.draw.ellipse(s, (160, 200, 230), r.inflate(-30, 0), 1)

def p_paper(s, r, t, o):
    pygame.draw.rect(s, (40, 34, 28), r.inflate(5, 5), border_radius=3)
    pygame.draw.rect(s, (230, 218, 186), r, border_radius=2)
    for i in range(4):
        pygame.draw.line(s, (120, 108, 90), (r.x + 8, r.y + 12 + i * 12), (r.right - 10 - (i % 2) * 14, r.y + 12 + i * 12), 1)

def p_book(s, r, t, o):
    pygame.draw.rect(s, (24, 14, 12), r.inflate(6, 6), border_radius=4)
    pygame.draw.rect(s, (120, 28, 30), r, border_radius=4)
    pygame.draw.rect(s, (230, 220, 196), (r.x + 8, r.y + 4, r.w - 12, r.h - 8))
    pygame.draw.rect(s, (200, 40, 40), (r.x + 12, r.y + 12, 22, 20))

def p_range(s, r, t, o):
    pygame.draw.rect(s, (18, 18, 20), r.inflate(6, 6), border_radius=6)
    pygame.draw.rect(s, (52, 54, 60), r, border_radius=6)
    for i in range(4):
        pygame.draw.circle(s, (20, 20, 22), (r.x + 30 + i * 46, r.y + 30), 18)
        pygame.draw.circle(s, (90, 40, 30), (r.x + 30 + i * 46, r.y + 30), 18, 2)
    pygame.draw.circle(s, (160, 104, 60), (r.x + 30, r.y + 30), 15)

def p_person(s, r, t, o):
    b = math.sin(t * 2) * 1.5
    pygame.draw.ellipse(s, (14, 14, 18), (r.x - 4, r.y + r.h - 28, r.w + 8, 30))
    pygame.draw.ellipse(s, (230, 230, 236), (r.x + 8, r.y + 38 + b, r.w - 16, r.h - 44))
    pygame.draw.circle(s, (222, 186, 160), (r.centerx, r.y + 30 + b), 24)
    pygame.draw.circle(s, (210, 210, 220), (r.centerx, r.y + 18 + b), 20, 0, True, True, False, False)
    pygame.draw.line(s, (180, 70, 70), (r.centerx - 32, r.centery + 12), (r.centerx - 26, r.centery + 30), 6)
    pygame.draw.rect(s, (240, 240, 244), (r.centerx - 38, r.centery + 22, 22, 18), border_radius=3)

def p_stairs(s, r, t, o):
    pygame.draw.rect(s, (20, 16, 14), r.inflate(8, 8), border_radius=3)
    for i in range(12):
        y = r.y + i * r.h // 12
        c = 60 + i * 5
        pygame.draw.rect(s, (c, c - 20, c - 34), (r.x, y, r.w, r.h // 12 - 2))
    pygame.draw.polygon(s, (200, 180, 120), [(r.centerx, r.y + 8), (r.centerx - 8, r.y + 24), (r.centerx + 8, r.y + 24)])

def p_staircase(s, r, t, o):
    for i in range(10):
        y = r.bottom - (i + 1) * r.h // 10
        pygame.draw.rect(s, (70 + i * 6, 52 + i * 4, 40 + i * 3), (r.x + i * 14, y, r.w - i * 28, r.h // 10 - 2))
    pygame.draw.rect(s, (30, 20, 16), r, 2)

def p_plant(s, r, t, o):
    rng = random.Random(o['id'])
    for i in range(14):
        cx = r.x + rng.randint(10, r.w - 10); cy = r.y + rng.randint(10, r.h - 10)
        pygame.draw.circle(s, (30 + rng.randint(0, 30), 80 + rng.randint(0, 60), 40), (cx, cy), rng.randint(10, 22))
    pygame.draw.circle(s, (130, 72, 44), r.center, 14)

def p_planter(s, r, t, o):
    pygame.draw.ellipse(s, (16, 12, 10), r.inflate(10, 10))
    pygame.draw.ellipse(s, (140, 74, 46), r)
    pygame.draw.ellipse(s, (60, 36, 26), r.inflate(-20, -20))
    rng = random.Random(41)
    for i in range(20):
        a = rng.uniform(0, 6.28); l = rng.randint(30, 60)
        pygame.draw.line(s, (50 + rng.randint(0, 40), 130 + rng.randint(0, 50), 60), r.center, (r.centerx + math.cos(a) * l, r.centery + math.sin(a) * l * 0.7), 3)

def p_soil(s, r, t, o):
    rng = random.Random(77)
    for i in range(46):
        pygame.draw.circle(s, (50 + rng.randint(0, 20), 34 + rng.randint(0, 14), 24), (r.x + rng.randint(4, r.w - 4), r.y + rng.randint(4, r.h - 4)), rng.randint(3, 8))

def p_sofa(s, r, t, o):
    pygame.draw.rect(s, (18, 12, 10), r.inflate(6, 6), border_radius=14)
    pygame.draw.rect(s, (86, 44, 30), r, border_radius=14)
    pygame.draw.rect(s, (106, 58, 40), (r.x + 8, r.y + 6, r.w - 16, r.h // 2), border_radius=10)
    for i in range(1, 3):
        pygame.draw.line(s, (60, 30, 20), (r.x + i * r.w // 3, r.y + 10), (r.x + i * r.w // 3, r.bottom - 8), 2)

def p_bed(s, r, t, o):
    pygame.draw.rect(s, (22, 14, 12), r.inflate(8, 8), border_radius=8)
    pygame.draw.rect(s, (92, 40, 52), r, border_radius=8)
    pygame.draw.rect(s, (230, 220, 214), (r.x + 12, r.y + 10, r.w // 2 - 18, 40), border_radius=10)
    pygame.draw.rect(s, (230, 220, 214), (r.x + r.w // 2 + 6, r.y + 10, r.w // 2 - 18, 40), border_radius=10)
    pygame.draw.rect(s, (130, 62, 76), (r.x + 8, r.y + 70, r.w - 16, r.h - 80), border_radius=6)

def p_vanity(s, r, t, o):
    _wood(s, r, WOOD_L, 5)
    pygame.draw.ellipse(s, (160, 190, 210), (r.centerx - 30, r.y + 6, 60, 46))
    pygame.draw.ellipse(s, (210, 190, 120), (r.centerx - 30, r.y + 6, 60, 46), 2)
    for i in range(7):
        pygame.draw.circle(s, (236, 230, 220), (r.x + 18 + i * 12, r.bottom - 16), 4)

def p_billiard(s, r, t, o):
    pygame.draw.rect(s, (22, 12, 8), r.inflate(10, 10), border_radius=12)
    pygame.draw.rect(s, (80, 46, 28), r, border_radius=12)
    pygame.draw.rect(s, (22, 100, 58), r.inflate(-30, -30), border_radius=4)
    for dx in (0, 1):
        for dy in (0, 1):
            pygame.draw.circle(s, (10, 10, 10), (r.x + 18 + dx * (r.w - 36), r.y + 18 + dy * (r.h - 36)), 8)
    bx, by = r.right - 100, r.centery
    cols = [(220, 40, 40), (230, 200, 40), (40, 90, 220), (240, 240, 240), (150, 40, 160), (240, 120, 40)]
    n = 0
    for row in range(3):
        for k in range(row + 1):
            pygame.draw.circle(s, cols[n % 6], (bx + row * 15, by - row * 8 + k * 16), 7)
            n += 1
    pygame.draw.circle(s, (240, 240, 240), (r.x + 90, r.centery), 7)

def p_bar(s, r, t, o):
    _wood(s, r, WOOD_D, 6)
    for i in range(3):
        pygame.draw.rect(s, (60 + i * 30, 100, 60), (r.x + 18 + i * 24, r.y + 8, 10, 30), border_radius=3)
    pygame.draw.circle(s, (20, 14, 10), (r.right - 14, r.bottom - 12), 8)

def p_panel(s, r, t, o):
    pygame.draw.rect(s, (24, 26, 30), r, border_radius=6)
    pygame.draw.rect(s, (96, 100, 108), r, 2, border_radius=6)
    pygame.draw.rect(s, (14, 44, 34), (r.x + 10, r.y + 10, r.w - 20, 30))
    for i in range(5):
        c = (70, 220, 120) if i < 4 else (220, 60, 60)
        pygame.draw.circle(s, c, (r.x + 16 + i * 14, r.y + 56), 4)
    for i in range(3):
        for j in range(3):
            pygame.draw.rect(s, (110, 114, 120), (r.x + 16 + i * 20, r.y + 70 + j * 12, 14, 8))

def p_monitor(s, r, t, o):
    pygame.draw.rect(s, (18, 18, 20), r.inflate(8, 8), border_radius=6)
    pygame.draw.rect(s, (6, 24, 22), r, border_radius=3)
    rng = random.Random(int(t * 12))
    for y in range(r.y + 4, r.bottom - 4, 4):
        pygame.draw.line(s, (20 + rng.randint(0, 30), 80 + rng.randint(0, 60), 70), (r.x + 4, y), (r.right - 4, y), 1)
    pygame.draw.rect(s, (200, 220, 210), (r.x + r.w // 2 - 14, r.y + 18, 28, 36), 1)

def p_cabinet(s, r, t, o):
    pygame.draw.rect(s, (18, 18, 20), r.inflate(8, 8), border_radius=4)
    pygame.draw.rect(s, (76, 82, 88), r, border_radius=4)
    pygame.draw.line(s, (40, 44, 50), (r.centerx, r.y + 4), (r.centerx, r.bottom - 4), 2)
    for i in range(6):
        pygame.draw.circle(s, (230, 220, 90) if i % 3 else (220, 60, 60), (r.x + 18 + i * 17, r.y + 18), 3)
    pygame.draw.circle(s, (160, 164, 170), (r.centerx + 18, r.centery + 12), 7)

def p_clock(s, r, t, o):
    _wood(s, r, WOOD, 6)
    pygame.draw.circle(s, (240, 230, 200), (r.centerx, r.y + 34), 22)
    pygame.draw.circle(s, BRASS, (r.centerx, r.y + 34), 22, 2)
    ang = t * 0.5
    pygame.draw.line(s, (20, 20, 20), (r.centerx, r.y + 34), (r.centerx, r.y + 18), 2)
    pygame.draw.line(s, (20, 20, 20), (r.centerx, r.y + 34), (r.centerx + 11, r.y + 34), 2)
    pygame.draw.line(s, BRASS, (r.centerx, r.y + 78), (r.centerx + math.sin(t * 3) * 14, r.y + 120), 2)
    pygame.draw.circle(s, BRASS, (int(r.centerx + math.sin(t * 3) * 14), r.y + 120), 6)

def p_lamp(s, r, t, o):
    pygame.draw.circle(s, (250, 220, 150), r.center, 14)
    for a in range(0, 360, 45):
        pygame.draw.line(s, (200, 180, 120), r.center, (r.centerx + math.cos(math.radians(a)) * 30, r.centery + math.sin(math.radians(a)) * 30), 2)
    add_glow(s, r.center, 100, (255, 200, 120), 2.0, 0.5)

PAINT = {k[2:]: v for k, v in list(globals().items()) if k.startswith('p_')}

def paint_obj(surf, o, r, t):
    PAINT.get(o['kind'], p_table)(surf, r, t, o)

# --------------------------------------------------------------------------
#  PORTRAITS
# --------------------------------------------------------------------------
_PORT = {}
def portrait(sid, mood=None):
    key = (sid, mood)
    if key in _PORT:
        return _PORT[key]
    S = SUSPECTS[sid]
    skin, hair, outfit = S['skin'], S['hair'], S['outfit']
    dk = lambda c, k: tuple(int(v * k) for v in c)
    p = pygame.Surface((300, 380), pygame.SRCALPHA)
    D = pygame.draw
    # --- back hair
    if sid == 'eleanor':
        D.polygon(p, hair, [(80, 130), (92, 70), (150, 52), (208, 70), (222, 130), (230, 235), (200, 250), (100, 250), (70, 235)])
    if sid == 'victoria':
        D.ellipse(p, hair, (96, 38, 108, 74))
    # --- torso
    D.polygon(p, outfit, [(8, 380), (36, 306), (100, 270), (200, 270), (264, 306), (292, 380)])
    if sid == 'thomas':
        D.polygon(p, (236, 236, 240), [(120, 272), (180, 272), (160, 380), (140, 380)])
        D.polygon(p, (14, 14, 16), [(100, 270), (140, 272), (130, 380), (70, 380)])
        D.polygon(p, (14, 14, 16), [(200, 270), (160, 272), (170, 380), (230, 380)])
    if sid == 'julian':
        D.polygon(p, (230, 230, 236), [(118, 272), (182, 272), (150, 330)])
        D.polygon(p, dk(skin, .9), [(130, 272), (170, 272), (150, 312)])
    if sid == 'victoria':
        D.polygon(p, dk(skin, .92), [(112, 272), (188, 272), (150, 322)])
    if sid == 'hale':
        D.polygon(p, (232, 232, 226), [(122, 272), (178, 272), (150, 330)])
        D.arc(p, (30, 30, 34), (104, 262, 92, 110), 3.5, 5.9, 5)
        D.rect(p, (30, 30, 34), (132, 322, 36, 8), border_radius=4)
    if sid == 'eleanor':
        D.polygon(p, (14, 14, 18), [(112, 272), (188, 272), (150, 318)])
        wrap_c = (152, 156, 168)
        D.polygon(p, wrap_c, [(8, 380), (30, 300), (98, 262), (150, 330), (110, 380)])
        D.polygon(p, wrap_c, [(292, 380), (270, 300), (202, 262), (150, 330), (190, 380)])
        D.line(p, (110, 114, 126), (60, 300), (80, 380), 3)
        D.line(p, (110, 114, 126), (240, 300), (220, 380), 3)
        D.line(p, (176, 180, 192), (40, 330), (100, 285), 2)
        D.line(p, (176, 180, 192), (260, 330), (200, 285), 2)
    # --- neck & head
    D.rect(p, dk(skin, .82), (124, 226, 52, 56))
    D.ellipse(p, skin, (88, 90, 124, 152))
    # --- hair (front)
    if sid == 'victoria':
        D.polygon(p, hair, [(90, 150), (92, 100), (150, 78), (208, 100), (210, 150), (196, 120), (150, 104), (104, 120)])
        for i in range(10):
            a = math.pi * (0.1 + 0.8 * i / 9)
            D.circle(p, (240, 236, 228), (int(150 + math.cos(a) * 36), int(280 + math.sin(a) * 28)), 5)
    elif sid == 'julian':
        D.polygon(p, hair, [(88, 150), (86, 98), (104, 70), (126, 80), (140, 56), (164, 76), (190, 62), (208, 94), (214, 150), (200, 118), (176, 108), (150, 118), (116, 108), (100, 124)])
    elif sid == 'hale':
        D.ellipse(p, hair, (82, 120, 22, 70)); D.ellipse(p, hair, (196, 120, 22, 70))
        D.polygon(p, hair, [(90, 120), (100, 96), (120, 92), (110, 118)]); D.polygon(p, hair, [(210, 120), (200, 96), (180, 92), (190, 118)])
    elif sid == 'eleanor':
        D.polygon(p, hair, [(88, 150), (92, 96), (150, 74), (208, 96), (212, 150), (200, 114), (150, 100), (100, 114)])
    elif sid == 'thomas':
        D.ellipse(p, hair, (82, 128, 20, 60)); D.ellipse(p, hair, (198, 128, 20, 60))
        D.arc(p, hair, (96, 84, 108, 50), 0.4, 2.8, 5)
    # --- face
    tense = (mood == 'tense')
    ey = 168
    for ex in (124, 176):
        D.ellipse(p, (240, 238, 232), (ex - 14, ey - 7, 28, 14))
        D.circle(p, (40, 34, 30), (ex + (2 if ex < 150 else -2), ey), 5)
        D.circle(p, (255, 255, 255), (ex + (4 if ex < 150 else 0), ey - 2), 1)
    bcol = dk(hair, .6) if sid != 'thomas' else (170, 170, 176)
    if tense:
        D.line(p, bcol, (108, ey - 20), (138, ey - 14), 4); D.line(p, bcol, (192, ey - 20), (162, ey - 14), 4)
    else:
        D.line(p, bcol, (108, ey - 18), (138, ey - 20), 4 if sid != 'thomas' else 7); D.line(p, bcol, (192, ey - 18), (162, ey - 20), 4 if sid != 'thomas' else 7)
    D.line(p, dk(skin, .7), (150, ey + 4), (145, ey + 34), 2)
    D.line(p, dk(skin, .7), (145, ey + 34), (156, ey + 34), 2)
    mc = (150, 40, 54) if sid in ('victoria', 'eleanor') else dk(skin, .55)
    if tense:
        D.arc(p, mc, (130, 214, 40, 18), 0.4, 2.7, 3)
    else:
        D.arc(p, mc, (130, 204, 40, 18), 3.6, 5.8, 3) if sid != 'thomas' else D.line(p, mc, (136, 218), (164, 218), 3)
    # --- accessories
    if sid == 'hale':
        D.circle(p, (210, 180, 90), (124, ey), 19, 2); D.circle(p, (210, 180, 90), (176, ey), 19, 2)
        D.line(p, (210, 180, 90), (143, ey), (157, ey), 2)
        D.polygon(p, hair, [(130, 200), (150, 196), (170, 200), (160, 208), (140, 208)])
    if sid == 'julian':
        s2 = pygame.Surface((124, 60), pygame.SRCALPHA); s2.fill((20, 14, 10, 40)); p.blit(s2, (88, 196))
    if sid == 'thomas':
        D.polygon(p, (240, 240, 244), [(134, 284), (150, 292), (134, 302)]); D.polygon(p, (240, 240, 244), [(166, 284), (150, 292), (166, 302)])
        D.circle(p, (210, 210, 216), (150, 292), 4)
        for y in (136, 148):
            D.line(p, dk(skin, .8), (104, y), (120, y + 2), 1); D.line(p, dk(skin, .8), (196, y), (180, y + 2), 1)
    if sid in ('victoria', 'eleanor'):
        for ex in (92, 208):
            D.circle(p, (240, 236, 220) if sid == 'victoria' else (200, 200, 210), (ex, 196), 5)
    # --- noir shading: darken right side
    sh = pygame.Surface((300, 380), pygame.SRCALPHA)
    for x in range(300):
        v = int(clamp(255 - max(0, x - 120) * 0.95, 70, 255))
        pygame.draw.line(sh, (v, v, v, 255), (x, 0), (x, 380))
    p.blit(sh, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    _PORT[key] = p
    return p

def draw_portrait(surf, sid, rect, mood=None, bob=0.0, bgcol=None):
    rect = pygame.Rect(rect)
    if bgcol:
        pygame.draw.rect(surf, bgcol, rect)
    p = portrait(sid, mood)
    sc = rect.h / 380.0
    img = pygame.transform.smoothscale(p, (int(300 * sc), rect.h))
    surf.blit(img, (rect.centerx - img.get_width() // 2, rect.y + bob))

def mansion_backdrop():
    """Static silhouette used on title/difficulty/briefing screens."""
    s = v_gradient(W, H, (6, 8, 16), (18, 22, 34))
    # moon behind cloud
    s.blit(radial(220, (150, 170, 210), 120, 2.2), (910 - 220, 120 - 220))
    pygame.draw.circle(s, (176, 190, 214), (910, 120), 40)
    pygame.draw.circle(s, (150, 168, 196), (898, 112), 8)
    pygame.draw.circle(s, (150, 168, 196), (922, 134), 5)
    for i in range(7):
        c = pygame.Surface((420, 90), pygame.SRCALPHA)
        pygame.draw.ellipse(c, (14, 18, 28, 150), c.get_rect())
        s.blit(c, (i * 210 - 120, 60 + (i % 3) * 36))
    k = (4, 5, 8)
    D = pygame.draw
    # hills
    D.polygon(s, (8, 10, 14), [(0, 520), (200, 470), (420, 500), (700, 450), (980, 490), (1280, 440), (1280, 720), (0, 720)])
    # manor
    D.rect(s, k, (260, 380, 760, 220))
    D.polygon(s, k, [(560, 270), (720, 270), (740, 380), (540, 380)])           # central gable
    D.polygon(s, k, [(540, 380), (640, 230), (740, 380)])
    D.rect(s, k, (230, 330, 90, 270)); D.polygon(s, k, [(220, 330), (275, 270), (330, 330)])    # towers
    D.rect(s, k, (960, 330, 90, 270)); D.polygon(s, k, [(950, 330), (1005, 270), (1060, 330)])
    for cx in (400, 880):
        D.rect(s, k, (cx, 330, 26, 60))
    D.polygon(s, k, [(250, 380), (640, 330), (1030, 380)])
    D.rect(s, k, (630, 220, 6, 50))
    # foreground trees
    for cx, h in ((60, 300), (150, 240), (1180, 320), (1100, 220), (30, 400)):
        D.rect(s, (2, 3, 4), (cx - 6, 720 - h, 12, h))
        D.circle(s, (3, 5, 6), (cx, 720 - h), 70)
        D.circle(s, (3, 5, 6), (cx - 40, 720 - h + 40), 50); D.circle(s, (3, 5, 6), (cx + 40, 720 - h + 40), 50)
    D.rect(s, (2, 3, 4), (0, 640, W, 80))
    return s

WINDOWS = [(300, 410), (350, 410), (300, 470), (350, 470), (440, 430), (500, 430), (440, 500), (500, 500), (580, 300), (680, 300),
           (580, 420), (630, 420), (680, 420), (780, 430), (840, 430), (780, 500), (840, 500), (910, 410), (960, 410), (910, 470),
           (250, 350), (990, 350), (250, 410), (990, 410)]

# ==========================================================================
#  APPLICATION SHELL: scenes, modals, HUD, transitions
# ==========================================================================
RX, RY, RW, RH = 24, 84, 850, 556        # room canvas rectangle

def draw_spaced(surf, text, font, col, center, spacing=6, shadow=None, alpha=None):
    widths = [font.size(c)[0] for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center[0] - total // 2
    for c, w in zip(text, widths):
        img = font.render(c, True, col)
        if alpha is not None:
            img.set_alpha(alpha)
        if shadow:
            sh = font.render(c, True, shadow)
            if alpha is not None:
                sh.set_alpha(alpha)
            surf.blit(sh, (x + 3, center[1] - img.get_height() // 2 + 3))
        surf.blit(img, (x, center[1] - img.get_height() // 2))
        x += w + spacing

_DIM = {}
def dim(surf, a=175):
    s = _DIM.get(a)
    if s is None:
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, a))
        _DIM[a] = s
    surf.blit(s, (0, 0))

def req_text(tok):
    if tok.startswith('q:'):
        _, sid, topic = tok.split(':')
        lab = [q[1] for q in QUESTIONS[sid] if q[0] == topic][0]
        return 'ask %s: "%s"' % (SUSPECTS[sid]['short'], lab)
    return 'find: ' + CLUES[tok]['title']

class Scene:
    name = ''
    hud = False
    def __init__(self, app):
        self.app = app
        self.g = app.game
        self.btns = []
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.btns:
                if b.click(e.pos):
                    return True
        return False
    def update(self, dt):
        pass
    def draw(self, s):
        pass
    def draw_btns(self, s):
        for b in self.btns:
            b.draw(s, self.app.mouse, self.app.t)

# --------------------------------------------------------------------------
#  MODALS
# --------------------------------------------------------------------------
class Modal:
    def __init__(self, app):
        self.app = app; self.t = 0.0; self.btns = []
    def close(self):
        if self in self.app.modals:
            self.app.modals.remove(self)
    def update(self, dt):
        self.t += dt
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.btns:
                if b.click(e.pos):
                    return True
        return True
    def draw(self, s):
        pass

class TextModal(Modal):
    def __init__(self, app, title, body, buttons=None, w=720, size=18, col=GOLD, kind='sans'):
        super().__init__(app)
        self.title = title; self.col = col
        f = F(size, kind=kind)
        self.lines = wrap(body, f, w - 70)
        self.f = f; self.lh = size + 7
        h = min(600, 150 + len(self.lines) * self.lh + 40)
        self.r = pygame.Rect((W - w) // 2, (H - h) // 2, w, h)
        buttons = buttons or [('CLOSE', None, 'gold')]
        n = len(buttons); bw = 190
        gap = 16
        x0 = self.r.centerx - (n * bw + (n - 1) * gap) // 2
        for i, (lab, cb, kind) in enumerate(buttons):
            def mk(cb=cb):
                def go():
                    self.close()
                    if cb:
                        cb()
                return go
            self.btns.append(Button((x0 + i * (bw + gap), self.r.bottom - 62, bw, 44), lab, mk(), kind, 18))
    def draw(self, s):
        dim(s)
        k = min(1.0, self.t / 0.18)
        r = self.r
        panel(s, r, (14, 13, 18, 245), self.col, 12, 2)
        draw_text(s, self.title, F(30, bold=True), self.col, (r.centerx, r.y + 40), 'center')
        pygame.draw.line(s, GOLD_D, (r.x + 40, r.y + 72), (r.right - 40, r.y + 72), 1)
        draw_lines(s, self.lines, self.f, WHITE, (r.x + 35, r.y + 90), self.lh)
        for b in self.btns:
            b.draw(s, self.app.mouse, self.app.t)

class ClueModal(Modal):
    def __init__(self, app, cid, new=True):
        super().__init__(app)
        self.c = CLUES[cid]; self.new = new
        self.r = pygame.Rect(300, 84, 680, 560)
        self.idx = app.game.found.index(cid) + 1 if cid in app.game.found else 0
        f = F(20, kind='serif')
        self.lines = wrap(self.c['text'], f, 600)
        self.btns = [Button((self.r.centerx - 100, self.r.bottom - 66, 200, 46), 'CLOSE', self.close, 'gold', 20)]
        if new:
            self.btns.append(Button((self.r.right - 230, self.r.bottom - 66, 190, 46), 'NOTEBOOK', lambda: (self.close(), app.go('notebook')), 'ghost', 18))
    def draw(self, s):
        dim(s, 190)
        r = self.r
        k = min(1.0, self.t / 0.25)
        # parchment
        pygame.draw.rect(s, (20, 14, 10), r.inflate(14, 14), border_radius=8)
        pygame.draw.rect(s, PAPER, r, border_radius=6)
        pygame.draw.rect(s, PAPER_D, r.inflate(-24, -24), 2, border_radius=4)
        add_glow(s, r.center, 360, (60, 44, 20), 2.5, 0.35)
        tag = 'HIDDEN DETAIL UNLOCKED' if self.c['hidden'] and self.new else 'EVIDENCE'
        draw_text(s, '%s  #%d' % (tag, self.idx), F(15, bold=True, kind='sans'), CRIM_D if self.c['hidden'] else GREY_D, (r.x + 40, r.y + 34))
        draw_text(s, ROOMS[self.c['room']]['name'].upper(), F(14, kind='sans'), GREY_D, (r.right - 40, r.y + 36), 'topright')
        draw_text(s, self.c['title'], F(32, bold=True), INK, (r.x + 40, r.y + 66))
        pygame.draw.line(s, (150, 120, 80), (r.x + 40, r.y + 116), (r.right - 40, r.y + 116), 2)
        draw_lines(s, self.lines, F(20), INK, (r.x + 40, r.y + 134), 28)
        if self.new:
            draw_text(s, '+%d  Logged in your notebook' % self.c['pts'], F(16, bold=True, kind='sans'), (40, 110, 60), (r.x + 40, r.bottom - 100))
            sc = 1.0 + max(0, 1 - self.t / 0.3) * 1.2
            st = F(34, bold=True, kind='sans').render('NEW' if not self.c['hidden'] else 'HIDDEN CLUE', True, (170, 30, 40))
            st = pygame.transform.rotate(st, 12)
            st = pygame.transform.smoothscale(st, (int(st.get_width() * sc), int(st.get_height() * sc)))
            st.set_alpha(int(220 * k))
            s.blit(st, st.get_rect(center=(r.right - 120, r.y + 70)))
        for b in self.btns:
            b.draw(s, self.app.mouse, self.app.t)

class EvidencePicker(Modal):
    def __init__(self, app, cb, title='PRESENT WHICH EVIDENCE?'):
        super().__init__(app)
        self.cb = cb; self.title = title
        self.r = pygame.Rect(150, 80, 980, 560)
        self.sc = Scroller((self.r.x + 30, self.r.y + 90, self.r.w - 70, self.r.h - 160))
        self.items = list(app.game.found)
        self.cw, self.ch = 290, 62
        rows = (len(self.items) + 2) // 3
        self.sc.content = rows * (self.ch + 10)
        self.btns = [Button((self.r.centerx - 100, self.r.bottom - 58, 200, 42), 'CANCEL', self.close, 'ghost', 18)]
    def event(self, e):
        if e.type == pygame.MOUSEWHEEL:
            self.sc.wheel(e.y); return True
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.btns[0].click(e.pos):
                return True
            if self.sc.rect.collidepoint(e.pos):
                for i, cid in enumerate(self.items):
                    rr = self.item_rect(i)
                    if rr.collidepoint(e.pos):
                        sfx('click'); self.close(); self.cb(cid); return True
        return True
    def item_rect(self, i):
        col, row = i % 3, i // 3
        return pygame.Rect(self.sc.rect.x + col * (self.cw + 12), self.sc.rect.y + row * (self.ch + 10) - self.sc.off, self.cw, self.ch)
    def draw(self, s):
        dim(s)
        panel(s, self.r, (14, 13, 18, 248), GOLD, 12, 2)
        draw_text(s, self.title, F(26, bold=True), GOLD, (self.r.centerx, self.r.y + 40), 'center')
        old = s.get_clip(); s.set_clip(self.sc.rect)
        for i, cid in enumerate(self.items):
            rr = self.item_rect(i)
            if rr.bottom < self.sc.rect.y or rr.y > self.sc.rect.bottom:
                continue
            hov = rr.collidepoint(self.app.mouse) and self.sc.rect.collidepoint(self.app.mouse)
            panel(s, rr, (44, 38, 28, 240) if hov else (26, 24, 24, 240), GOLD if hov else GOLD_D, 6, 2)
            ln = wrap(CLUES[cid]['title'], F(16, kind='sans'), self.cw - 20)[:2]
            for j, t in enumerate(ln):
                draw_text(s, t, F(16, kind='sans'), WHITE, (rr.x + 10, rr.y + 10 + j * 20))
            draw_text(s, ROOMS[CLUES[cid]['room']]['name'], F(12, kind='sans'), GREY, (rr.x + 10, rr.bottom - 18))
        s.set_clip(old)
        self.sc.draw_bar(s)
        for b in self.btns:
            b.draw(s, self.app.mouse, self.app.t)

class PauseModal(Modal):
    def __init__(self, app):
        super().__init__(app)
        app.paused = True
        self.r = pygame.Rect(440, 130, 400, 470)
        def resume():
            self.close()
        self.btns = [Button((480, 258, 320, 50), 'RESUME', resume, 'gold', 22),
                     Button((480, 320, 320, 46), 'SOUND: ON', self.snd, 'ghost', 18),
                     Button((480, 378, 320, 46), 'HOW TO PLAY', lambda: app.modals.append(TextModal(app, 'HOW TO PLAY', HOWTO.split('\n', 2)[2], w=860, size=17)), 'ghost', 18),
                     Button((480, 436, 320, 46), 'ABANDON CASE', self.abandon, 'red', 18),
                     Button((480, 494, 320, 46), 'QUIT GAME', app.quit, 'ghost', 18)]
    def snd(self):
        self.app.audio.toggle()
    def abandon(self):
        self.close(); self.app.game = None; self.app.go('title')
    def close(self):
        self.app.paused = False
        super().close()
    def draw(self, s):
        dim(s, 215)
        panel(s, self.r, (14, 13, 18, 250), GOLD, 14, 2)
        draw_text(s, 'PAUSED', F(40, bold=True), GOLD, (self.r.centerx, self.r.y + 56), 'center')
        draw_text(s, 'The clock is stopped.', F(16, italic=True), GREY, (self.r.centerx, self.r.y + 96), 'center')
        self.btns[1].label = 'SOUND: OFF' if self.app.audio.muted else 'SOUND: ON'
        for b in self.btns:
            b.draw(s, self.app.mouse, self.app.t)
    def event(self, e):
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.close(); return True
        return super().event(e)

# --------------------------------------------------------------------------
#  APP
# --------------------------------------------------------------------------
class App:
    def __init__(self):
        global AUDIO
        pygame.init()
        pygame.display.set_caption('THE LAST ALIBI')
        try:
            self.screen = pygame.display.set_mode((W, H), pygame.RESIZABLE | pygame.SCALED)
        except Exception:
            self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        AUDIO = Audio(); self.audio = AUDIO
        self.audio.start_rain()
        self.toasts = Toasts()
        self.t = 0.0
        self.game = None
        self.scene = None
        self.modals = []
        self.paused = False
        self.running = True
        self.mouse = (0, 0)
        self.fade = 1.0; self.fade_state = 'in'; self.pending = None
        self.rain = Rain(); self.light = Lightning()
        self.backdrop = mansion_backdrop()
        self.fadesurf = pygame.Surface((W, H)); self.fadesurf.fill((0, 0, 0))
        self.last_sec = None
        self._mk_hud()
        self.scene = TitleScene(self)

    # ---- HUD
    def _mk_hud(self):
        def tab(name):
            return lambda: self.go(name) if (self.scene and self.scene.name != name) else None
        y = 10
        self.hud_btns = {
            'map': Button((624, y, 72, 32), 'MAP', tab('map'), 'tab', 16),
            'notebook': Button((702, y, 114, 32), 'NOTEBOOK', tab('notebook'), 'tab', 16),
            'board': Button((822, y, 78, 32), 'BOARD', tab('board'), 'tab', 16),
            'hint': Button((906, y, 112, 32), 'HINT', self.do_hint, 'green', 16),
            'accuse': Button((1024, y, 106, 32), 'ACCUSE', tab('accuse'), 'red', 16),
            'pause': Button((1136, y, 84, 32), 'PAUSE', self.do_pause, 'ghost', 16),
        }
    def draw_hud(self, s):
        g = self.game
        pygame.draw.rect(s, (7, 7, 10), (0, 0, W, 52))
        pygame.draw.line(s, GOLD_D, (0, 52), (W, 52), 1)
        draw_text(s, 'THE LAST ALIBI', F(20, bold=True), GOLD, (18, 8))
        draw_text(s, g.cfg['name'] + ' MODE', F(12, bold=True, kind='sans'), GREY, (20, 33))
        # clock icon
        cx, cy = 262, 27
        low = g.time_left < 120
        col = (CRIM if low and int(self.t * 2) % 2 == 0 else (255, 90, 90)) if low else WHITE
        pygame.draw.circle(s, col, (cx, cy), 13, 2)
        ang = -self.t if g.active else 0
        pygame.draw.line(s, col, (cx, cy), (cx, cy - 9), 2)
        pygame.draw.line(s, col, (cx, cy), (cx + 6, cy + 3), 2)
        draw_text(s, fmt_time(g.time_left), F(32, bold=True, kind='mono'), col, (284, 8))
        draw_text(s, 'SCORE', F(12, bold=True, kind='sans'), GREY, (430, 10))
        draw_text(s, '{:,}'.format(g.score), F(24, bold=True), GOLD, (430, 22))
        draw_text(s, 'EVIDENCE %d/%d' % (len(g.found), len(CLUES)), F(12, bold=True, kind='sans'), GREY, (520, 10))
        draw_text(s, 'LINKS %d/%d' % (len(g.findings), len(FINDINGS)), F(12, bold=True, kind='sans'), GREY, (520, 28))
        left = g.cfg['hints'] - g.hints_used
        hb = self.hud_btns['hint']
        hb.label = 'HINT  -%d' % g.cfg['hint_cost']
        hb.enabled = left > 0
        for k, b in self.hud_btns.items():
            b.active = (self.scene.name == k) or (k == 'map' and self.scene.name == 'room')
            b.draw(s, self.mouse, self.t)

    def do_hint(self):
        g = self.game
        text, cost, tag = g.hint()
        if tag == 'ok':
            sfx('chime')
            body = text + '\n\n(-%d points. Hints used: %d%s)' % (cost, g.hints_used, '' if g.cfg['hints'] > 50 else ' of %d' % g.cfg['hints'])
        else:
            body = text
        self.modals.append(TextModal(self, 'DETECTIVE\'S INSTINCT', body, w=640, size=19, col=GREEN, kind='serif'))
    def do_pause(self):
        if not self.paused:
            self.modals.append(PauseModal(self))

    # ---- flow
    def go(self, name, **kw):
        if self.fade_state == 'out':
            return
        self.pending = (name, kw); self.fade_state = 'out'
    def start_case(self, diff):
        self.game = Game(diff)
        self.go('briefing')
    def begin_investigation(self):
        self.game.active = True
        self.go('map')
        self.toasts.add('The clock is running. Start with the study.', GOLD)
    def time_up(self):
        g = self.game
        g.active = False; g.timed_out = True
        self.modals.clear(); self.paused = False
        sfx('bad')
        self.go('reveal', accused=None)
    def leads_toast(self, before):
        g = self.game
        new = g.snapshot() - before
        msgs = []
        for lead in sorted(new, key=str):
            msg = g.describe_lead(lead, g.cfg['lead_detail'])
            if msg:
                msgs.append(msg)
        if msgs:
            text = '\n'.join(msgs[:3]) + ('\n(+%d more leads)' % (len(msgs) - 3) if len(msgs) > 3 else '')
            self.toasts.add(text, BLUE, 6.0)
            sfx('chime', 0.8)
    def quit(self):
        self.running = False

    def build(self, name, kw):
        cls = SCENES[name]
        return cls(self, **kw)

    # ---- loop
    def handle(self, e):
        if e.type == pygame.QUIT:
            self.running = False; return
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_F11:
                pygame.display.toggle_fullscreen(); return
            if e.key == pygame.K_s and not self.modals:
                self.audio.toggle(); self.toasts.add('Sound %s' % ('off' if self.audio.muted else 'on'), GREY, 1.5); return
        if self.fade_state == 'out':
            return
        if self.modals:
            self.modals[-1].event(e); return
        g = self.game
        sc = self.scene
        if sc.hud and g:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for b in self.hud_btns.values():
                    if b.click(e.pos):
                        return
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    self.do_pause(); return
                if e.key == pygame.K_n and sc.name != 'notebook':
                    self.go('notebook'); return
                if e.key == pygame.K_b and sc.name != 'board':
                    self.go('board'); return
                if e.key == pygame.K_m and sc.name != 'map':
                    self.go('map'); return
                if e.key == pygame.K_h:
                    self.do_hint(); return
        sc.event(e)

    def update(self, dt):
        self.t += dt
        self.mouse = pygame.mouse.get_pos()
        self.rain.update(dt)
        if self.light.update(dt):
            sfx('thunder', 0.7)
        # fade state machine
        if self.fade_state == 'out':
            self.fade = min(1.0, self.fade + dt / 0.22)
            if self.fade >= 1.0:
                name, kw = self.pending
                self.modals.clear(); self.paused = False
                self.scene = self.build(name, kw)
                self.pending = None; self.fade_state = 'in'
        elif self.fade_state == 'in':
            self.fade = max(0.0, self.fade - dt / 0.35)
            if self.fade <= 0:
                self.fade_state = None
        g = self.game
        if g and g.active and not self.paused and self.fade_state != 'out' and self.scene.hud:
            g.time_left -= dt
            sec = int(g.time_left)
            if g.time_left < 10 and sec != self.last_sec and g.time_left > 0:
                sfx('alarm')
            self.last_sec = sec
            if g.time_left <= 0:
                g.time_left = 0
                self.time_up()
        if self.modals:
            self.modals[-1].update(dt)
        elif self.fade_state != 'out':
            self.scene.update(dt)
        self.toasts.update(dt)

    def draw(self):
        s = self.screen
        s.fill(BG)
        self.scene.draw(s)
        if self.scene.hud and self.game:
            self.draw_hud(s)
        for m in self.modals:
            m.draw(s)
        self.toasts.draw(s)
        if self.fade > 0.01:
            self.fadesurf.set_alpha(int(255 * self.fade))
            s.blit(self.fadesurf, (0, 0))

    def run(self):
        while self.running:
            dt = min(0.05, self.clock.tick(60) / 1000.0)
            for e in pygame.event.get():
                self.handle(e)
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()

# --------------------------------------------------------------------------
#  TITLE / DIFFICULTY / BRIEFING
# --------------------------------------------------------------------------
class TitleScene(Scene):
    name = 'title'
    def __init__(self, app):
        super().__init__(app)
        self.phase = [random.random() * 10 for _ in WINDOWS]
        self.off = set(i for i in range(len(WINDOWS)) if random.random() < 0.38)
        self.btns = [Button((490, 436, 300, 54), 'BEGIN INVESTIGATION', lambda: app.go('difficulty'), 'gold', 22),
                     Button((490, 502, 300, 46), 'HOW TO PLAY', lambda: app.modals.append(TextModal(app, 'HOW TO PLAY', HOWTO.split('\n', 2)[2], w=860, size=17)), 'ghost', 19),
                     Button((490, 558, 300, 46), 'QUIT', app.quit, 'ghost', 19)]
        self.t = 0.0
    def update(self, dt):
        self.t += dt
    def draw(self, s):
        app = self.app
        s.blit(app.backdrop, (0, 0))
        for i, (x, y) in enumerate(WINDOWS):
            if i in self.off:
                continue
            fl = 0.7 + 0.3 * math.sin(app.t * (1.1 + i * 0.05) + self.phase[i])
            pygame.draw.rect(s, (int(250 * fl), int(180 * fl), int(80 * fl)), (x, y, 14, 24))
            add_glow(s, (x + 7, y + 12), 34, (255, 170, 70), 2.0, 0.35 * fl)
        add_glow(s, (640, 640), 520, (14, 20, 34), 1.4, 0.7)
        app.rain.draw(s)
        app.light.draw(s)
        vignette(s, 200)
        a = int(255 * clamp(self.t / 1.4, 0, 1))
        k = 0.8 + 0.2 * math.sin(app.t * 2.3)
        add_glow(s, (640, 150), 300, (140, 20, 30), 2.0, 0.35 * k)
        draw_spaced(s, 'THE LAST', F(44, bold=True), GOLD, (640, 78), 22, (20, 8, 8), a)
        draw_spaced(s, 'ALIBI', F(104, bold=True), (236, 224, 196), (640, 170), 18, (90, 10, 18), a)
        pygame.draw.line(s, CRIM, (430, 250), (850, 250), 2)
        draw_text(s, 'A  MURDER  MYSTERY   -   BLACKWOOD  MANOR', F(17, kind='sans'), GREY, (640, 276), 'center', alpha=a)
        draw_text(s, 'Five suspects. One truth. Every alibi has a crack.', F(20, italic=True), (190, 180, 160), (640, 340), 'center', alpha=a)
        for b in self.btns:
            b.draw(s, app.mouse, app.t)
        draw_text(s, 'S: sound   F11: fullscreen', F(13, kind='sans'), GREY_D, (640, 700), 'center')

class DifficultyScene(Scene):
    name = 'difficulty'
    def __init__(self, app):
        super().__init__(app)
        self.cards = []
        info = {'rookie': ['A gentle introduction.', 'Hint cost: 25 (unlimited hints)', 'Score multiplier x0.75', 'Unsolved leads sparkle in rooms', 'Locked objects tell you what they need'],
                'detective': ['The intended experience.', 'Hint cost: 50 (6 hints)', 'Score multiplier x1.0', 'New leads are announced', 'Locked objects stay silent'],
                'chief': ['For the brave and the quick.', 'Hint cost: 100 (3 hints)', 'Score multiplier x1.5', 'Wrong comparisons cost 10 points', 'New leads are only hinted at']}
        for i, d in enumerate(['rookie', 'detective', 'chief']):
            r = pygame.Rect(95 + i * 370, 150, 340, 440)
            self.cards.append((d, r, info[d]))
        self.btns = [Button((40, 650, 160, 42), 'BACK', lambda: app.go('title'), 'ghost', 18)]
        self.t = 0
    def update(self, dt):
        self.t += dt
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for d, r, _ in self.cards:
                if r.collidepoint(e.pos):
                    sfx('click'); self.app.start_case(d); return True
        return super().event(e)
    def draw(self, s):
        app = self.app
        s.blit(app.backdrop, (0, 0)); dim(s, 170)
        app.rain.draw(s); vignette(s, 180)
        draw_text(s, 'CHOOSE YOUR DIFFICULTY', F(44, bold=True), GOLD, (640, 80), 'center', shadow=(20, 8, 8))
        draw_text(s, 'The mystery is identical on every level. Only the pressure changes.', F(18, italic=True), GREY, (640, 122), 'center')
        for d, r, info in self.cards:
            cfg = DIFFS[d]
            hov = r.collidepoint(app.mouse)
            col = {'rookie': GREEN, 'detective': GOLD, 'chief': CRIM}[d]
            rr = r.move(0, -8 if hov else 0)
            if hov:
                add_glow(s, rr.center, 280, col, 2.0, 0.28)
            panel(s, rr, (16, 15, 20, 240), col if hov else tuple(int(c * .6) for c in col), 12, 3 if hov else 2)
            draw_text(s, cfg['name'], F(30, bold=True), col, (rr.centerx, rr.y + 50), 'center')
            draw_text(s, fmt_time(cfg['time']), F(64, bold=True, kind='mono'), WHITE, (rr.centerx, rr.y + 128), 'center')
            draw_text(s, 'ON THE CLOCK', F(13, bold=True, kind='sans'), GREY, (rr.centerx, rr.y + 172), 'center')
            pygame.draw.line(s, col, (rr.x + 40, rr.y + 196), (rr.right - 40, rr.y + 196), 1)
            draw_text(s, info[0], F(18, italic=True), (210, 200, 180), (rr.centerx, rr.y + 224), 'center')
            for i, ln in enumerate(info[1:]):
                draw_text(s, ln, F(15, kind='sans'), WHITE, (rr.x + 30, rr.y + 258 + i * 27))
            draw_text(s, 'CLICK TO BEGIN', F(14, bold=True, kind='sans'), col, (rr.centerx, rr.bottom - 28), 'center', alpha=255 if hov else 120)
        self.draw_btns(s)

BRIEFING = ("BLACKWOOD MANOR, SURREY\nFriday 19 December, 9:58 PM\n\n"
            "Sir Edmund Blackwood, 67, chairman of Blackwood Holdings, was found dead in his study at 9:40 tonight by his "
            "butler. One blow to the back of the head with a heavy object. His pocket watch has stopped.\n\n"
            "A winter storm has closed every road. Nobody can leave and nobody can arrive. The house alarm shows no "
            "break-in. Five people were under this roof when he died, and one of them is the killer.\n\n"
            "Search the house. Question the suspects. Set their stories against the evidence and see which ones "
            "break. You will have one accusation. Make it count.\n\nThe clock is already running.")

class BriefingScene(Scene):
    name = 'briefing'
    def __init__(self, app):
        super().__init__(app)
        self.typer = Typer(BRIEFING, 62)
        self.lines = wrap(BRIEFING, F(19), 500)
        self.btn = Button((900, 640, 320, 52), 'BEGIN INVESTIGATION', app.begin_investigation, 'gold', 20)
        self.btn.enabled = False
        self.btns = [self.btn]
    def update(self, dt):
        self.typer.update(dt)
        self.btn.enabled = self.typer.done; self.btn.pulse = self.typer.done
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.btn.enabled and self.btn.click(e.pos):
                return True
            if not self.typer.done:
                self.typer.skip(); return True
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN):
            if not self.typer.done:
                self.typer.skip()
            else:
                self.btn.click(self.btn.rect.center)
        return False
    def draw(self, s):
        app = self.app
        s.blit(app.backdrop, (0, 0)); dim(s, 190)
        app.rain.draw(s); app.light.draw(s, 0.25)
        # case file paper
        r = pygame.Rect(50, 44, 590, 640)
        pygame.draw.rect(s, (18, 12, 10), r.inflate(12, 12), border_radius=6)
        pygame.draw.rect(s, PAPER, r, border_radius=4)
        pygame.draw.rect(s, (176, 154, 116), (r.x, r.y, r.w, 54), border_top_left_radius=4, border_top_right_radius=4)
        draw_text(s, 'CASE FILE  -  CONFIDENTIAL', F(22, bold=True, kind='mono'), INK, (r.x + 28, r.y + 14))
        st = F(40, bold=True, kind='sans').render('OPEN', True, (160, 30, 40)); st = pygame.transform.rotate(st, 14); st.set_alpha(200)
        s.blit(st, (r.right - 150, r.y + 62))
        draw_lines(s, self.lines, F(19), INK, (r.x + 40, r.y + 84), 26, self.typer.n)
        # suspects
        draw_text(s, 'THE SUSPECTS', F(24, bold=True), GOLD, (700, 52))
        for i, sid in enumerate(SUSPECT_ORDER):
            S = SUSPECTS[sid]
            rr = pygame.Rect(700, 92 + i * 104, 530, 94)
            panel(s, rr, (16, 15, 20, 235), GOLD_D, 8, 2)
            pr = pygame.Rect(rr.x + 8, rr.y + 6, 74, 82)
            pygame.draw.rect(s, (30, 28, 34), pr, border_radius=4)
            old = s.get_clip(); s.set_clip(pr)
            draw_portrait(s, sid, pr.inflate(0, 20).move(0, 10))
            s.set_clip(old)
            draw_text(s, S['name'], F(22, bold=True), WHITE, (rr.x + 96, rr.y + 8))
            draw_text(s, '%s, %d' % (S['role'], S['age']), F(14, bold=True, kind='sans'), GOLD, (rr.x + 96, rr.y + 36))
            for j, ln in enumerate(wrap(S['bio'], F(14, kind='sans'), 420)[:2]):
                draw_text(s, ln, F(14, kind='sans'), (190, 184, 170), (rr.x + 96, rr.y + 55 + j * 17))
        self.draw_btns(s)
        if not self.typer.done:
            draw_text(s, 'click to skip', F(13, kind='sans'), GREY_D, (900 + 160, 700), 'center')
        vignette(s, 140)

# ==========================================================================
#  MAP / ROOM / INTERVIEW
# ==========================================================================
def _mapbg():
    s = v_gradient(W, H, (8, 12, 20), (12, 18, 28))
    for x in range(0, W, 40):
        pygame.draw.line(s, (16, 24, 38), (x, 0), (x, H))
    for y in range(0, H, 40):
        pygame.draw.line(s, (16, 24, 38), (0, y), (W, y))
    return s

STATUS_TXT = {'cleared': ('ALIBI CLEARED', GREEN), 'broken': ('ALIBI BROKEN', CRIM), 'open': ('UNVERIFIED', GREY_D)}

def status_chip(s, sid, g, pos, size=13):
    txt, col = STATUS_TXT[g.suspect_status(sid)]
    f = F(size, bold=True, kind='sans')
    img = f.render(txt, True, col)
    r = img.get_rect(topleft=pos).inflate(14, 6)
    pygame.draw.rect(s, (12, 12, 14), r, border_radius=4)
    pygame.draw.rect(s, col, r, 1, border_radius=4)
    s.blit(img, (r.x + 7, r.y + 3))

class MapScene(Scene):
    name = 'map'; hud = True
    def __init__(self, app):
        super().__init__(app)
        self.bg = _mapbg()
        self.moving = None
        self.rects = {rid: pygame.Rect(ROOMS[rid]['map']) for rid in ROOMS}
        if not hasattr(app, 'token'):
            app.token = list(self.rects['foyer'].center)
        self.sus = [pygame.Rect(30 + i * 243, 596, 232, 104) for i in range(5)]
        self.t = 0.0
    def room_at(self, pos):
        for rid, r in self.rects.items():
            if r.collidepoint(pos):
                return rid
        return None
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.moving:
            rid = self.room_at(e.pos)
            if rid:
                sfx('click'); self.moving = rid; return True
            for i, r in enumerate(self.sus):
                if r.collidepoint(e.pos):
                    sfx('click'); self.app.go('interview', sid=SUSPECT_ORDER[i]); return True
        return super().event(e)
    def update(self, dt):
        self.t += dt
        if self.moving:
            tx, ty = self.rects[self.moving].center
            tok = self.app.token
            dx, dy = tx - tok[0], ty - tok[1]
            d = math.hypot(dx, dy)
            step = 1100 * dt
            if d <= step:
                tok[0], tok[1] = tx, ty
                rid = self.moving; self.moving = None
                self.app.go('room', rid=rid)
            else:
                tok[0] += dx / d * step; tok[1] += dy / d * step
    def draw(self, s):
        app = self.app; g = self.g
        s.blit(self.bg, (0, 0))
        draw_text(s, 'BLACKWOOD MANOR  -  FLOOR PLAN', F(22, bold=True), GOLD, (640, 70), 'center')
        draw_text(s, 'GROUND FLOOR', F(13, bold=True, kind='sans'), (110, 140, 180), (30, 86))
        draw_text(s, 'UPPER FLOOR', F(13, bold=True, kind='sans'), (110, 140, 180), (840, 86))
        # decor
        for rect, label in ((pygame.Rect(30, 315, 760, 50), 'GRAND HALL'), (pygame.Rect(450, 100, 70, 215), 'BACK STAIR'),
                            (pygame.Rect(840, 365, 380, 215), 'GUEST SUITES  -  LOCKED')):
            pygame.draw.rect(s, (12, 18, 28), rect)
            pygame.draw.rect(s, (40, 56, 80), rect, 1)
            if label == 'BACK STAIR':
                for i in range(1, 16):
                    pygame.draw.line(s, (36, 50, 72), (rect.x + 4, rect.y + i * 13), (rect.right - 4, rect.y + i * 13))
                tx = F(14, bold=True, kind='sans').render(label, True, (80, 110, 150))
                tx = pygame.transform.rotate(tx, 90); s.blit(tx, tx.get_rect(center=rect.center))
            else:
                draw_text(s, label, F(14, bold=True, kind='sans'), (60, 84, 118), rect.center, 'center')
        # main stair link
        pygame.draw.line(s, (60, 84, 118), (390, 470), (840, 470), 1)
        for x in range(400, 840, 16):
            pygame.draw.line(s, (80, 110, 150), (x, 470), (x + 8, 470), 2)
        draw_text(s, 'MAIN STAIR', F(12, bold=True, kind='sans'), (80, 110, 150), (615, 454), 'center')
        pygame.draw.line(s, (80, 110, 150), (840, 470), (840, 315), 1)
        hov = None if self.moving else self.room_at(app.mouse)
        for rid in ROOM_ORDER:
            R = ROOMS[rid]; r = self.rects[rid]
            base = tuple(int(c * 0.55) + 8 for c in R['floorcol'])
            if rid == hov:
                base = tuple(min(255, int(c * 1.55)) for c in base)
                add_glow(s, r.center, max(r.w, r.h) // 2 + 60, (214, 178, 98), 2.0, 0.22)
            pygame.draw.rect(s, base, r)
            pygame.draw.rect(s, (22, 30, 44), r.inflate(-10, -10), 1)
            pygame.draw.rect(s, GOLD if rid == hov else (90, 124, 170), r, 3 if rid == hov else 2)
            draw_text(s, R['name'].replace('The ', '').upper(), F(18, bold=True), WHITE if rid == hov else (206, 214, 226), (r.centerx, r.y + 34), 'center')
            tot = [c for c in CLUES.values() if c['room'] == rid]
            fnd = sum(1 for c in tot if c['id'] in g.found)
            n = len(tot)
            x0 = r.centerx - (n - 1) * 8
            for i in range(n):
                col = GOLD if i < fnd else (50, 60, 76)
                pygame.draw.circle(s, col, (x0 + i * 16, r.centery + 6), 5)
                if i >= fnd:
                    pygame.draw.circle(s, (90, 104, 126), (x0 + i * 16, r.centery + 6), 5, 1)
            if rid not in g.visited:
                draw_text(s, 'unexplored', F(13, italic=True), (150, 164, 190), (r.centerx, r.centery + 34), 'center')
            else:
                draw_text(s, '%d / %d found' % (fnd, n), F(13, kind='sans'), GOLD if fnd == n else (150, 164, 190), (r.centerx, r.centery + 34), 'center')
        # killer route
        if 'L1' in g.found or 'f7' in g.findings:
            pts = [(400, 215), (485, 215), (485, 140), (580, 140)]
            col = CRIM if 'f7' in g.findings else (90, 100, 120)
            for a, b in zip(pts, pts[1:]):
                d = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(d / 14)
                for i in range(0, n, 2):
                    p1 = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                    p2 = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
                    pygame.draw.line(s, col, p1, p2, 3)
            pygame.draw.polygon(s, col, [(588, 140), (572, 132), (572, 148)])
            draw_text(s, 'HIDDEN ROUTE' if 'f7' not in g.findings else "THE KILLER'S ROUTE", F(11, bold=True, kind='sans'), col, (470, 330 - 100), 'center')
        # token
        tok = self.app.token
        pr = 14 + 3 * math.sin(self.t * 4)
        pygame.draw.circle(s, (214, 178, 98), (int(tok[0]), int(tok[1] - 40)), int(pr + 6), 2)
        pygame.draw.circle(s, (20, 16, 10), (int(tok[0]), int(tok[1] - 40)), 14)
        pygame.draw.circle(s, GOLD, (int(tok[0]), int(tok[1] - 40)), 11)
        pygame.draw.rect(s, (30, 24, 14), (tok[0] - 10, tok[1] - 52, 20, 5), border_radius=2)       # hat brim
        pygame.draw.rect(s, (30, 24, 14), (tok[0] - 6, tok[1] - 58, 12, 8), border_radius=2)
        pygame.draw.line(s, GOLD, (tok[0], tok[1] - 28), (tok[0], tok[1] - 6), 2)
        pygame.draw.circle(s, GOLD, (int(tok[0]), int(tok[1] - 4)), 3)
        # suspects row
        draw_text(s, 'THE GUESTS ARE HELD IN THE DRAWING ROOM  -  CLICK TO INTERVIEW', F(12, bold=True, kind='sans'), (120, 140, 170), (640, 584), 'center')
        for i, r in enumerate(self.sus):
            sid = SUSPECT_ORDER[i]; S = SUSPECTS[sid]
            hv = r.collidepoint(app.mouse) and not self.moving
            panel(s, r, (20, 22, 30, 240) if hv else (14, 15, 20, 240), GOLD if hv else (70, 80, 100), 8, 2)
            pr = pygame.Rect(r.x + 6, r.y + 6, 70, 92)
            pygame.draw.rect(s, (28, 28, 34), pr, border_radius=4)
            old = s.get_clip(); s.set_clip(pr)
            draw_portrait(s, sid, pr.inflate(0, 20).move(0, 8))
            s.set_clip(old)
            draw_text(s, S['short'], F(19, bold=True), WHITE, (r.x + 86, r.y + 12))
            draw_text(s, S['role'], F(13, kind='sans'), GOLD, (r.x + 86, r.y + 38))
            n_s = sum(1 for st in g.statements if st['suspect'] == sid)
            draw_text(s, '%d statement%s' % (n_s, '' if n_s == 1 else 's'), F(12, kind='sans'), GREY, (r.x + 86, r.y + 56))
            status_chip(s, sid, g, (r.x + 86, r.y + 76), 11)
        vignette(s, 110)

# --------------------------------------------------------------------------
class RoomScene(Scene):
    name = 'room'; hud = True
    def __init__(self, app, rid):
        super().__init__(app)
        self.rid = rid; self.R = ROOMS[rid]
        self.g.visited.add(rid)
        self.objs = self.R['objects']
        self.hover = None; self.examining = None
        self.note = self.R['desc']
        self.dark = pygame.Surface((RW, RH), pygame.SRCALPHA)
        self.floor = self._floor()
        self.t = 0.0
        self.btns = [Button((898, 654, 358, 46), 'BACK TO MAP', lambda: app.go('map'), 'gold', 20)]
        sfx('paper', 0.6)
    def _floor(self):
        f = pygame.Surface((RW, RH))
        base = self.R['floorcol']
        f.fill(base)
        rng = random.Random(self.rid)
        for y in range(0, RH, 30):
            k = rng.randint(-8, 8)
            pygame.draw.rect(f, tuple(clamp(c + k, 0, 255) for c in base), (0, y, RW, 29))
            pygame.draw.line(f, tuple(int(c * .6) for c in base), (0, y), (RW, y))
            for x in range(rng.randint(0, 200), RW, rng.randint(160, 280)):
                pygame.draw.line(f, tuple(int(c * .6) for c in base), (x, y), (x, y + 30))
        pygame.draw.rect(f, (14, 10, 8), f.get_rect(), 14)
        pygame.draw.rect(f, (36, 26, 20), f.get_rect().inflate(-14, -14), 3)
        return f
    def orect(self, o):
        return pygame.Rect(RX + o['x'], RY + o['y'], o['w'], o['h'])
    def pick(self, pos):
        for o in reversed(self.objs):
            if o['kind'] == 'rug':
                continue
            if self.orect(o).inflate(8, 8).collidepoint(pos):
                return o
        for o in self.objs:
            if o['kind'] == 'rug' and self.orect(o).collidepoint(pos):
                return o
        return None
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.btns:
                if b.click(e.pos):
                    return True
            if self.examining is None and pygame.Rect(RX, RY, RW, RH).collidepoint(e.pos):
                o = self.pick(e.pos)
                if o:
                    sfx('paper', 0.7)
                    self.examining = [o, 0.0]
                    return True
        return False
    def update(self, dt):
        self.t += dt
        self.hover = self.pick(self.app.mouse)
        if self.hover and self.hover['kind'] == 'rug':
            self.hover = None
        if self.examining:
            self.examining[1] += dt
            if self.examining[1] >= 0.55:
                o = self.examining[0]; self.examining = None
                self.resolve(o)
    def resolve(self, o):
        g = self.g; app = self.app
        g.examined.add((self.rid, o['id']))
        cid = o.get('clue')
        if cid:
            if cid in g.found:
                app.modals.append(ClueModal(app, cid, False)); self.note = 'You study the %s again.' % o['label'].lower()
            elif g.clue_open(cid):
                before = g.snapshot()
                g.find_clue(cid)
                sfx('chime')
                app.modals.append(ClueModal(app, cid, True))
                self.note = 'Evidence logged: %s' % CLUES[cid]['title']
                app.leads_toast(before)
            else:
                msg = 'You examine the %s closely, but nothing new stands out. Perhaps you are missing some context.' % o['label'].lower()
                if g.cfg['locked_hint']:
                    need = [req_text(r) for r in CLUES[cid]['req'] if not g.has(r)]
                    msg += '\n\nTo reveal more, first ' + '; '.join(need) + '.'
                self.note = msg
                sfx('bad', 0.4)
        else:
            self.note = o.get('flavor') or 'Nothing of interest.'
    def draw(self, s):
        app = self.app; g = self.g; t = app.t
        s.blit(self.floor, (RX, RY))
        for o in self.objs:
            paint_obj(s, o, self.orect(o), t)
        # lamps (warm light)
        for lx, ly, col in self.R['lamps']:
            k = 0.85 + 0.15 * math.sin(t * 7 + lx)
            add_glow(s, (RX + lx, RY + ly), int(190 * k), col, 2.0, 0.34)
        # darkness + flashlight
        self.dark.fill((0, 0, 0, 205))
        mx, my = app.mouse
        inroom = pygame.Rect(RX, RY, RW, RH).collidepoint(mx, my)
        for lx, ly, col in self.R['lamps']:
            self.dark.blit(radial(150, (255, 255, 255), 130, 1.0), (lx - 150, ly - 150), special_flags=pygame.BLEND_RGBA_SUB)
        if inroom:
            fl = 1.0 + 0.03 * math.sin(t * 13)
            rad = int(240 * fl)
            self.dark.blit(radial(rad, (255, 255, 255), 215, 0.75), (mx - RX - rad, my - RY - rad), special_flags=pygame.BLEND_RGBA_SUB)
        s.blit(self.dark, (RX, RY))
        if inroom:
            add_glow(s, (mx, my), 120, (90, 76, 40), 2.0, 0.55)
        # hover / ticks
        for o in self.objs:
            if o['kind'] == 'rug':
                continue
            r = self.orect(o)
            cid = o.get('clue')
            if cid and cid in g.found:
                cx, cy = r.right - 6, r.y + 6
                pygame.draw.circle(s, (20, 60, 34), (cx, cy), 11); pygame.draw.circle(s, GREEN, (cx, cy), 11, 2)
                pygame.draw.lines(s, GREEN, False, [(cx - 5, cy), (cx - 1, cy + 4), (cx + 5, cy - 4)], 2)
            elif cid and g.cfg['locked_hint'] is True and g.clue_open(cid):
                k = 0.5 + 0.5 * math.sin(t * 4 + r.x)
                pygame.draw.circle(s, (255, int(200 + 40 * k), 120), (r.right - 6, r.y + 6), int(5 + 3 * k))
                pygame.draw.circle(s, GOLD, (r.right - 6, r.y + 6), int(9 + 3 * k), 1)
        if self.hover and self.examining is None:
            r = self.orect(self.hover)
            k = 0.5 + 0.5 * math.sin(t * 6)
            pygame.draw.rect(s, tuple(int(c * (0.7 + 0.3 * k)) for c in GOLD), r.inflate(12, 12), 2, border_radius=8)
            lab = self.hover['label']
            img = F(17, bold=True, kind='sans').render(lab, True, WHITE)
            tr = img.get_rect(midbottom=(clamp(r.centerx, RX + 80, RX + RW - 80), r.y - 10)).inflate(16, 8)
            if tr.y < RY + 4:
                tr.y = r.bottom + 10
            pygame.draw.rect(s, (10, 10, 14), tr, border_radius=5); pygame.draw.rect(s, GOLD_D, tr, 1, border_radius=5)
            s.blit(img, img.get_rect(center=tr.center))
        if self.examining:
            o, et = self.examining; r = self.orect(o)
            prog = et / 0.55
            rr = r.inflate(26, 26)
            pygame.draw.arc(s, GOLD, rr, math.pi / 2, math.pi / 2 + 2 * math.pi * prog, 4)
            draw_text(s, 'Examining...', F(15, italic=True), GOLD, (r.centerx, r.bottom + 28), 'center')
        # frame
        pygame.draw.rect(s, (60, 46, 30), (RX - 4, RY - 4, RW + 8, RH + 8), 4)
        # right panel
        pr = pygame.Rect(898, 84, 358, 556)
        panel(s, pr, (14, 13, 18, 240), GOLD_D, 10, 2)
        draw_text(s, self.R['name'].upper(), F(26, bold=True), GOLD, (pr.x + 20, pr.y + 16))
        pygame.draw.line(s, GOLD_D, (pr.x + 20, pr.y + 56), (pr.right - 20, pr.y + 56))
        y = draw_lines(s, wrap(self.R['desc'], F(16, italic=True), 318), F(16, italic=True), (190, 182, 164), (pr.x + 20, pr.y + 66), 22)
        cl = [c for c in CLUES.values() if c['room'] == self.rid]
        fnd = sum(1 for c in cl if c['id'] in g.found)
        draw_text(s, 'EVIDENCE FOUND  %d / %d' % (fnd, len(cl)), F(14, bold=True, kind='sans'), GREEN if fnd == len(cl) else GOLD, (pr.x + 20, y + 8))
        y += 34
        for o in self.objs:
            if o['kind'] == 'rug':
                continue
            cid = o.get('clue')
            done = cid in g.found if cid else (self.rid, o['id']) in g.examined
            col = WHITE if done else GREY
            if cid and cid in g.found:
                pygame.draw.lines(s, GREEN, False, [(pr.x + 22, y + 9), (pr.x + 26, y + 13), (pr.x + 33, y + 5)], 2)
            elif done:
                pygame.draw.line(s, GREY_D, (pr.x + 22, y + 9), (pr.x + 32, y + 9), 2)
            else:
                draw_text(s, '?', F(14, bold=True, kind='sans'), GOLD_D, (pr.x + 24, y))
            draw_text(s, o['label'], F(15, kind='sans'), col, (pr.x + 44, y))
            y += 20
        nb = pygame.Rect(pr.x + 14, pr.bottom - 150, pr.w - 28, 136)
        panel(s, nb, (24, 22, 28, 240), GREY_D, 6, 1)
        draw_text(s, 'OBSERVATION', F(11, bold=True, kind='sans'), GOLD_D, (nb.x + 12, nb.y + 8))
        draw_lines(s, wrap(self.note, F(15, italic=True), nb.w - 24)[:6], F(15, italic=True), (216, 208, 188), (nb.x + 12, nb.y + 26), 18)
        draw_text(s, 'Move the lamp. Click anything that looks out of place.', F(13, italic=True), GREY, (RX + RW // 2, RY + RH + 18), 'center')
        self.draw_btns(s)
        vignette(s, 120)

# --------------------------------------------------------------------------
GREETINGS = {
    'victoria': "Inspector. I trust this will be brief. My husband is dead and I would like to sit down.",
    'julian': "Look, I didn't... Can we get this over with? I need a drink.",
    'hale': "Inspector. Terrible business. Edmund was a dear friend. Ask what you must.",
    'eleanor': "Inspector. I'll help in any way I can. I want whoever did this found.",
    'thomas': "Inspector. May I say how sorry I am. Sir Edmund was... Please, ask.",
}

class InterviewScene(Scene):
    name = 'interview'; hud = True
    def __init__(self, app, sid):
        super().__init__(app)
        self.sid = sid; self.S = SUSPECTS[sid]
        self.typer = Typer(GREETINGS[sid], 68); self.qtext = ''
        self.mood = None; self.mood_t = 0.0; self.tag = ''
        self.rebuild()
    def rebuild(self):
        g = self.g; app = self.app
        self.btns = []
        qs = g.questions(self.sid)
        for i, q in enumerate(qs):
            col, row = i % 2, i // 2
            rect = (430 + col * 412, 370 + row * 54, 398, 46)
            if q['open']:
                b = Button(rect, q['label'] + ('  (asked)' if q['done'] else ''), (lambda t=q['topic']: self.ask(t)), 'ghost' if q['done'] else 'gold', 15)
            else:
                b = Button(rect, '? ? ?   (find more evidence)', None, 'ghost', 15, enabled=False)
            self.btns.append(b)
        rows = (len(qs) + 1) // 2
        y = 370 + rows * 54 + 8
        pb = Button((430, y, 398, 50), 'PRESENT EVIDENCE', self.pick_evidence, 'green', 18, enabled=bool(g.found))
        self.btns.append(pb)
        self.btns.append(Button((842, y, 398, 50), 'BACK TO MAP', lambda: app.go('map'), 'ghost', 18))
    def ask(self, topic):
        g = self.g; app = self.app
        before = g.snapshot()
        label = [q[1] for q in QUESTIONS[self.sid] if q[0] == topic][0]
        ans, new = g.ask(self.sid, topic)
        self.qtext = label; self.typer = Typer(ans, 85)
        self.tag = 'Statement recorded in your notebook  (+10)' if new else 'Already in your notebook.'
        if new:
            sfx('paper')
        self.mood = None
        app.leads_toast(before)
        self.rebuild()
    def pick_evidence(self):
        self.app.modals.append(EvidencePicker(self.app, self.present))
    def present(self, cid):
        g = self.g
        ans, new = g.present(self.sid, cid)
        self.qtext = 'You show them:  %s' % CLUES[cid]['title']
        self.typer = Typer(ans, 85)
        self.tag = ''
        tense = (self.sid, cid) in {('eleanor', 'S5'), ('eleanor', 'L3'), ('eleanor', 'C2'), ('eleanor', 'F1'), ('victoria', 'F1'),
                                    ('julian', 'F2'), ('hale', 'S8'), ('eleanor', 'L2')}
        if tense:
            self.mood = 'tense'; self.mood_t = 5.0; sfx('sting', 0.6)
    def update(self, dt):
        self.typer.update(dt)
        if self.mood_t > 0:
            self.mood_t -= dt
            if self.mood_t <= 0:
                self.mood = None
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.typer.done:
            for b in self.btns:
                if b.rect.collidepoint(e.pos):
                    return super().event(e)
            self.typer.skip(); return True
        return super().event(e)
    def draw(self, s):
        app = self.app; g = self.g; t = app.t
        s.fill((10, 9, 12))
        # left: portrait stage
        st = pygame.Rect(40, 70, 360, 600)
        panel(s, st, (12, 11, 14, 255), GOLD_D, 10, 2)
        old = s.get_clip(); s.set_clip(st.inflate(-4, -4))
        pygame.draw.rect(s, (20, 18, 22), st)
        add_glow(s, (st.centerx - 40, st.y + 220), 300, (150, 110, 56), 1.6, 0.8)
        # light cone
        cone = pygame.Surface((360, 600), pygame.SRCALPHA)
        pygame.draw.polygon(cone, (255, 220, 150, 22), [(120, 0), (240, 0), (360, 560), (0, 560)])
        s.blit(cone, st.topleft)
        pr = pygame.Rect(st.x + 12, st.y + 40, 336, 430)
        draw_portrait(s, self.sid, pr, self.mood, bob=math.sin(t * 1.6) * 3)
        s.set_clip(old)
        vg = pygame.Surface((st.w, 130), pygame.SRCALPHA)
        for yy in range(130):
            pygame.draw.line(vg, (12, 11, 14, int(255 * (yy / 130) ** 1.5)), (0, yy), (st.w, yy))
        s.blit(vg, (st.x, st.y + 360))
        draw_text(s, self.S['name'], F(26, bold=True), WHITE, (st.centerx, st.y + 498), 'center', shadow=(0, 0, 0))
        draw_text(s, '%s, age %d' % (self.S['role'], self.S['age']), F(15, kind='sans'), GOLD, (st.centerx, st.y + 528), 'center')
        status_chip(s, self.sid, g, (st.centerx - 52, st.y + 552), 13)
        mk = MOTIVE_CLUE[self.sid]
        draw_text(s, 'Motive: ' + ('known' if mk in g.found else 'unknown'), F(13, kind='sans'), GREEN if mk in g.found else GREY, (st.centerx, st.y + 584), 'center')
        # dialogue
        dr = pygame.Rect(430, 70, 810, 276)
        panel(s, dr, (16, 15, 20, 245), GOLD_D, 10, 2)
        draw_text(s, self.S['short'].upper(), F(16, bold=True, kind='sans'), GOLD, (dr.x + 24, dr.y + 16))
        y = dr.y + 44
        if self.qtext:
            ql = wrap('INSPECTOR:  ' + self.qtext, F(16, italic=True), dr.w - 60)
            y = draw_lines(s, ql, F(16, italic=True), GREY, (dr.x + 24, y), 21) + 6
            pygame.draw.line(s, (50, 46, 40), (dr.x + 24, y), (dr.right - 24, y)); y += 12
        lines = wrap(self.typer.text, F(21), dr.w - 60)
        draw_lines(s, lines, F(21), (236, 228, 208), (dr.x + 24, y), 29, self.typer.n)
        if self.tag and self.typer.done:
            draw_text(s, self.tag, F(13, kind='sans'), GREEN, (dr.x + 24, dr.bottom - 28))
        if not self.typer.done:
            draw_text(s, 'click to skip', F(12, kind='sans'), GREY_D, (dr.right - 20, dr.bottom - 24), 'topright')
        draw_text(s, 'ASK A QUESTION', F(12, bold=True, kind='sans'), GOLD_D, (432, 357))
        self.draw_btns(s)
        vignette(s, 100)

# ==========================================================================
#  NOTEBOOK / BOARD / ACCUSE / REVEAL / ENDING
# ==========================================================================
def item_label(i):
    if ':' in i:
        sid, topic = i.split(':')
        lab = [q[1] for q in QUESTIONS[sid] if q[0] == topic][0]
        return SUSPECTS[sid]['short'].upper(), lab, True
    return CLUES[i]['title'], ROOMS[CLUES[i]['room']]['name'], False

FINDING_TL = {'f10': (_m(21, 5), 'Julian is at the east gate with Crane\'s man until 9:35.'),
              'f12': (_m(21, 2), 'Victoria phones her solicitors from the bedroom, until 9:41.'),
              'f13': (_m(21, 5), 'Dr. Hale begins dressing the cook\'s hand; he stays until 9:32.'),
              'f16': (_m(21, 15), 'Thomas arrives in the kitchen and stays until 9:30.')}
MOTIVE_TXT = {'M1': 'Divorce and disinheritance', 'B1': 'A 480,000 pound gambling debt', 'S8': 'Medical Council hearing, licence at risk',
              'S9': 'Dismissal and a reduced pension', 'L2': 'Embezzled 2.3 million through EV Holdings'}

class NotebookScene(Scene):
    name = 'notebook'; hud = True
    TABS = ['EVIDENCE', 'STATEMENTS', 'COMPARE', 'TIMELINE', 'SUSPECTS']
    def __init__(self, app, tab=0):
        super().__init__(app)
        self.tab = tab; self.sel = None; self.a = None; self.b = None; self.result = None
        self.page = pygame.Rect(40, 60, 1200, 650)
        self.sc = [Scroller((76, 160, 520, 520)), Scroller((76, 160, 1070, 520)), Scroller((76, 160, 520, 520)), Scroller((76, 160, 1070, 520)), Scroller((0, 0, 1, 1))]
        self.tbtns = []
        for i, n in enumerate(self.TABS):
            self.tbtns.append(Button((76 + i * 150, 108, 142, 36), n, (lambda i=i: self.set_tab(i)), 'tab', 15))
        self.cmp_btn = Button((676, 318, 240, 46), 'COMPARE', self.do_compare, 'gold', 20)
        self.sbtns = [Button((1030, 160 + i * 104 + 30, 150, 40), 'INTERVIEW', (lambda sid=sid: app.go('interview', sid=sid)), 'gold', 16) for i, sid in enumerate(SUSPECT_ORDER)]
        self.set_tab(tab)
    def set_tab(self, i):
        self.tab = i
        for j, b in enumerate(self.tbtns):
            b.active = (j == i)
    # ---- compare
    def do_compare(self):
        g = self.g
        before = {s: g.suspect_status(s) for s in SUSPECT_ORDER}
        st, f = g.compare(self.a, self.b)
        self.result = (st, f)
        if st == 'new':
            sfx('good'); self.app.toasts.add('Connection made: %s  (+%d)' % (f['title'], f['pts']), KIND_COL[f['kind']], 5)
            for sid in SUSPECT_ORDER:
                now = g.suspect_status(sid)
                if now != before[sid]:
                    if now == 'cleared':
                        self.app.toasts.add('%s is cleared of the murder.' % SUSPECTS[sid]['name'], GREEN, 5)
                    elif now == 'broken':
                        self.app.toasts.add("%s's alibi has collapsed." % SUSPECTS[sid]['name'], CRIM, 6)
        elif st == 'none':
            sfx('bad')
    def pick_item(self, it):
        sfx('click')
        if self.a == it:
            self.a = None
        elif self.b == it:
            self.b = None
        elif self.a is None:
            self.a = it
        elif self.b is None:
            self.b = it
        else:
            self.b = it
        self.result = None
    # ---- lists
    def ev_rows(self):
        rows = []
        for rid in ROOM_ORDER:
            ids = [c for c in self.g.found if CLUES[c]['room'] == rid]
            if ids:
                rows.append(('h', ROOMS[rid]['name'].upper(), None))
                rows += [('c', CLUES[c]['title'], c) for c in ids]
        return rows
    def cmp_rows(self):
        g = self.g; rows = []
        if g.found:
            rows.append(('h', 'EVIDENCE', None)); rows += [('c', *item_label(c)[:2], c) for c in g.found]
        if g.statements:
            rows.append(('h', 'STATEMENTS', None)); rows += [('s', *item_label(s['id'])[:2], s['id']) for s in g.statements]
        return rows
    def event(self, e):
        g = self.g
        if e.type == pygame.MOUSEWHEEL:
            self.sc[self.tab].wheel(e.y); return True
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.tbtns:
                if b.click(e.pos):
                    return True
            if self.tab == 0 and self.sc[0].rect.collidepoint(e.pos):
                y = self.sc[0].rect.y - self.sc[0].off
                for kind, text, cid in self.ev_rows():
                    h = 30 if kind == 'h' else 32
                    if kind == 'c' and y <= e.pos[1] < y + h:
                        self.sel = cid; sfx('click'); return True
                    y += h
            if self.tab == 2:
                if self.cmp_btn.enabled and self.cmp_btn.click(e.pos):
                    return True
                if self.sc[2].rect.collidepoint(e.pos):
                    y = self.sc[2].rect.y - self.sc[2].off
                    for row in self.cmp_rows():
                        h = 30 if row[0] == 'h' else 44
                        if row[0] != 'h' and y <= e.pos[1] < y + h:
                            self.pick_item(row[3]); return True
                        y += h
            if self.tab == 4:
                for b in self.sbtns:
                    if b.click(e.pos):
                        return True
        return False
    def draw_tabs(self, s):
        for b in self.tbtns:
            b.draw(s, self.app.mouse, self.app.t)
    def draw(self, s):
        app = self.app; g = self.g; t = app.t
        s.fill((20, 14, 10))
        pr = self.page
        pygame.draw.rect(s, (52, 30, 20), pr, border_radius=14)
        pygame.draw.rect(s, (28, 16, 10), pr, 4, border_radius=14)
        paper = pr.inflate(-26, -26)
        pygame.draw.rect(s, PAPER, paper, border_radius=6)
        for y in range(paper.y + 120, paper.bottom - 10, 30):       # ruled lines
            pygame.draw.line(s, (206, 192, 160), (paper.x + 10, y), (paper.right - 10, y))
        pygame.draw.line(s, (210, 150, 140), (paper.x + 30, paper.y), (paper.x + 30, paper.bottom), 1)
        draw_text(s, "DETECTIVE'S NOTEBOOK", F(26, bold=True, italic=True), INK, (76, 76))
        draw_text(s, '%d evidence   %d statements   %d connections' % (len(g.found), len(g.statements), len(g.findings)), F(14, kind='sans'), (110, 90, 70), (paper.right - 20, 84), 'topright')
        self.draw_tabs(s)
        tab = self.tab
        sc = self.sc[tab]
        clip = pygame.Rect(sc.rect.x - 4, sc.rect.y - 2, sc.rect.w + 20, sc.rect.h + 4)
        if tab == 0:
            rows = self.ev_rows()
            sc.content = sum(30 if r[0] == 'h' else 32 for r in rows); sc.clampit()
            if not rows:
                draw_text(s, 'No evidence yet. Search the rooms.', F(20, italic=True), (120, 100, 80), (90, 180))
            old = s.get_clip(); s.set_clip(clip)
            y = sc.rect.y - sc.off
            for kind, text, cid in rows:
                if kind == 'h':
                    draw_text(s, text, F(13, bold=True, kind='sans'), (150, 100, 70), (sc.rect.x, y + 8))
                    pygame.draw.line(s, (170, 140, 100), (sc.rect.x, y + 26), (sc.rect.right, y + 26))
                    y += 30
                else:
                    rr = pygame.Rect(sc.rect.x, y, sc.rect.w, 30)
                    if cid == self.sel:
                        pygame.draw.rect(s, (230, 200, 130), rr, border_radius=4)
                    elif rr.collidepoint(app.mouse) and sc.rect.collidepoint(app.mouse):
                        pygame.draw.rect(s, (218, 200, 160), rr, border_radius=4)
                    hid = CLUES[cid]['hidden']
                    pygame.draw.circle(s, CRIM if hid else GOLD_D, (rr.x + 14, rr.centery), 5)
                    draw_text(s, text, F(18), INK, (rr.x + 30, rr.y + 3))
                    y += 32
            s.set_clip(old); sc.draw_bar(s)
            # detail page
            if self.sel is None and g.found:
                self.sel = g.found[-1]
            if self.sel:
                c = CLUES[self.sel]
                x = 690
                draw_text(s, c['title'], F(28, bold=True), INK, (x, 170))
                draw_text(s, '%s   |   %s' % (ROOMS[c['room']]['name'], 'hidden detail' if c['hidden'] else 'found in plain sight'), F(14, kind='sans'), (120, 90, 60), (x, 210))
                pygame.draw.line(s, (150, 120, 80), (x, 236), (1190, 236), 2)
                draw_lines(s, wrap(c['text'], F(19), 490), F(19), INK, (x, 252), 26)
        elif tab == 1:
            lines = []
            for sid in SUSPECT_ORDER:
                sts = [st for st in g.statements if st['suspect'] == sid]
                if not sts:
                    continue
                lines.append(('h', SUSPECTS[sid]['name'].upper() + '   (' + SUSPECTS[sid]['role'] + ')'))
                for st in sts:
                    lines.append(('q', wrap('Q:  ' + st['q'], F(16, italic=True), 1040)))
                    lines.append(('a', wrap(st['a'], F(18), 1040)))
                    lines.append(('gap', None))
            tot = 0
            for k, v in lines:
                tot += 34 if k == 'h' else (len(v) * 21 + 2 if k == 'q' else len(v) * 25 + 2 if k == 'a' else 14)
            sc.content = tot; sc.clampit()
            if not lines:
                draw_text(s, 'No statements yet. Interview the suspects from the map.', F(20, italic=True), (120, 100, 80), (90, 180))
            old = s.get_clip(); s.set_clip(clip)
            y = sc.rect.y - sc.off
            for k, v in lines:
                if k == 'h':
                    draw_text(s, v, F(16, bold=True, kind='sans'), (140, 40, 40), (sc.rect.x, y + 6)); pygame.draw.line(s, (170, 140, 100), (sc.rect.x, y + 28), (sc.rect.right, y + 28)); y += 34
                elif k == 'q':
                    y = draw_lines(s, v, F(16, italic=True), (110, 90, 70), (sc.rect.x, y), 21) + 2
                elif k == 'a':
                    y = draw_lines(s, v, F(18), INK, (sc.rect.x + 14, y), 25) + 2
                else:
                    y += 14
            s.set_clip(old); sc.draw_bar(s)
        elif tab == 2:
            rows = self.cmp_rows()
            sc.content = sum(30 if r[0] == 'h' else 44 for r in rows); sc.clampit()
            draw_text(s, 'Pick two items. A contradiction, a link or a confirmed alibi will be logged.', F(15, italic=True), (110, 90, 70), (80, 146))
            old = s.get_clip(); s.set_clip(clip)
            y = sc.rect.y - sc.off
            for row in rows:
                if row[0] == 'h':
                    draw_text(s, row[1], F(13, bold=True, kind='sans'), (150, 100, 70), (sc.rect.x, y + 8)); pygame.draw.line(s, (170, 140, 100), (sc.rect.x, y + 26), (sc.rect.right, y + 26)); y += 30
                else:
                    kind, main, sub, iid = row
                    rr = pygame.Rect(sc.rect.x, y, sc.rect.w, 42)
                    selA, selB = iid == self.a, iid == self.b
                    if selA or selB:
                        pygame.draw.rect(s, (236, 206, 140), rr, border_radius=5)
                        pygame.draw.rect(s, CRIM_D, rr, 2, border_radius=5)
                    elif rr.collidepoint(app.mouse) and sc.rect.collidepoint(app.mouse):
                        pygame.draw.rect(s, (220, 202, 162), rr, border_radius=5)
                    pygame.draw.rect(s, (80, 110, 150) if kind == 's' else CRIM if CLUES.get(iid, {}).get('hidden') else GOLD_D, (rr.x + 4, rr.y + 6, 4, 30))
                    draw_text(s, main if kind == 'c' else main + ':  ' + sub[:44] + ('...' if len(sub) > 44 else ''), F(17), INK, (rr.x + 16, rr.y + 4), )
                    draw_text(s, sub if kind == 'c' else 'statement', F(12, kind='sans'), (120, 100, 80), (rr.x + 16, rr.y + 24))
                    if selA or selB:
                        draw_text(s, 'A' if selA else 'B', F(20, bold=True), CRIM_D, (rr.right - 22, rr.y + 8), 'topright')
                    y += 44
            s.set_clip(old); sc.draw_bar(s)
            # slots
            for i, (sl, lab) in enumerate(((self.a, 'ITEM A'), (self.b, 'ITEM B'))):
                r = pygame.Rect(676, 160 + i * 74, 520, 64)
                pygame.draw.rect(s, (236, 224, 196), r, border_radius=6)
                pygame.draw.rect(s, (150, 120, 80), r, 2, border_radius=6)
                draw_text(s, lab, F(12, bold=True, kind='sans'), (150, 100, 70), (r.x + 12, r.y + 6))
                if sl:
                    m, sub, isst = item_label(sl)
                    draw_text(s, (m + ':  ' + sub) if isst else m, F(18, bold=True), INK, (r.x + 12, r.y + 26))
                else:
                    draw_text(s, 'select from the list', F(16, italic=True), (150, 130, 100), (r.x + 12, r.y + 28))
            self.cmp_btn.enabled = bool(self.a and self.b)
            self.cmp_btn.draw(s, app.mouse, t)
            rr = pygame.Rect(676, 380, 520, 170)
            if self.result:
                st, f = self.result
                if st == 'none':
                    pygame.draw.rect(s, (226, 212, 184), rr, border_radius=6); pygame.draw.rect(s, GREY, rr, 2, border_radius=6)
                    draw_text(s, 'NO CONNECTION', F(20, bold=True), (110, 100, 90), (rr.x + 14, rr.y + 12))
                    draw_lines(s, wrap('As far as you can tell, these two do not contradict or support each other.' + (' (-%d points)' % g.cfg['wrong_cmp'] if g.cfg['wrong_cmp'] else ''), F(17), 490), F(17), INK, (rr.x + 14, rr.y + 46), 23)
                else:
                    col = KIND_COL[f['kind']]
                    pygame.draw.rect(s, (238, 226, 196), rr, border_radius=6); pygame.draw.rect(s, col, rr, 3, border_radius=6)
                    tag = {'contradiction': 'CONTRADICTION', 'link': 'LINK', 'alibi': 'ALIBI CONFIRMED'}[f['kind']]
                    draw_text(s, tag + ('  (already logged)' if st == 'dup' else '  +%d' % f['pts']), F(13, bold=True, kind='sans'), col, (rr.x + 14, rr.y + 10))
                    draw_text(s, f['title'], F(24, bold=True), INK, (rr.x + 14, rr.y + 30))
                    draw_lines(s, wrap(f['text'], F(16), 492), F(16), INK, (rr.x + 14, rr.y + 64), 21)
            draw_text(s, 'CONNECTIONS  %d / %d' % (len(g.findings), len(FINDINGS)), F(13, bold=True, kind='sans'), (150, 100, 70), (676, 562))
            y = 584
            for fid in g.findings[-5:][::-1]:
                f = FINDINGS[fid]
                pygame.draw.circle(s, KIND_COL[f['kind']], (684, y + 9), 5)
                draw_text(s, f['title'], F(16), INK, (698, y))
                y += 22
        elif tab == 3:
            ev = [(CLUES[c]['tl'][0], CLUES[c]['tl'][1]) for c in g.found if 'tl' in CLUES[c]]
            ev += [FINDING_TL[f] for f in g.findings if f in FINDING_TL]
            ev.sort()
            sc.content = len(ev) * 62 + 20; sc.clampit()
            if not ev:
                draw_text(s, 'Nothing to place on the timeline yet.', F(20, italic=True), (120, 100, 80), (90, 180))
            x = sc.rect.x + 170
            pygame.draw.line(s, (150, 100, 70), (x, sc.rect.y), (x, sc.rect.bottom), 3)
            old = s.get_clip(); s.set_clip(clip)
            y = sc.rect.y + 10 - sc.off
            for m, text in ev:
                pygame.draw.circle(s, CRIM, (x, y + 14), 8); pygame.draw.circle(s, PAPER, (x, y + 14), 3)
                draw_text(s, clock_str(m), F(22, bold=True, kind='mono'), INK, (x - 24, y + 3), 'topright')
                draw_lines(s, wrap(text, F(19), 800), F(19), INK, (x + 28, y + 2), 25)
                y += 62
            s.set_clip(old); sc.draw_bar(s)
        else:
            for i, sid in enumerate(SUSPECT_ORDER):
                S = SUSPECTS[sid]; r = pygame.Rect(76, 160 + i * 104, 1100, 96)
                pygame.draw.rect(s, (236, 224, 196), r, border_radius=6); pygame.draw.rect(s, (150, 120, 80), r, 2, border_radius=6)
                pr = pygame.Rect(r.x + 8, r.y + 6, 70, 84); pygame.draw.rect(s, (36, 32, 38), pr, border_radius=4)
                old = s.get_clip(); s.set_clip(pr); draw_portrait(s, sid, pr.inflate(0, 20).move(0, 8)); s.set_clip(old)
                draw_text(s, S['name'], F(24, bold=True), INK, (r.x + 94, r.y + 8))
                draw_text(s, S['role'], F(14, bold=True, kind='sans'), (140, 40, 40), (r.x + 94, r.y + 40))
                mk = MOTIVE_CLUE[sid]
                draw_text(s, 'MOTIVE:  ' + (MOTIVE_TXT[mk] if mk in g.found else 'not yet established'), F(15, kind='sans'), INK if mk in g.found else (130, 110, 90), (r.x + 94, r.y + 62))
                txt, col = STATUS_TXT[g.suspect_status(sid)]
                col = {'ALIBI CLEARED': (40, 120, 70), 'ALIBI BROKEN': CRIM, 'UNVERIFIED': (120, 110, 100)}[txt]
                draw_text(s, txt, F(16, bold=True, kind='sans'), col, (620, r.y + 14))
                n_s = sum(1 for st in g.statements if st['suspect'] == sid)
                draw_text(s, '%d statement%s on record' % (n_s, '' if n_s == 1 else 's'), F(14, kind='sans'), (110, 90, 70), (620, r.y + 44))
                self.sbtns[i].draw(s, app.mouse, t)
        vignette(s, 90)

# --------------------------------------------------------------------------
_CORK = None
def cork_bg():
    global _CORK
    if _CORK is None:
        c = pygame.Surface((W, H))
        c.fill((70, 48, 34))
        rng = random.Random(5)
        for _ in range(5200):
            x, y = rng.randint(0, W), rng.randint(0, H)
            k = rng.randint(-26, 26)
            pygame.draw.circle(c, (70 + k, 48 + k, 34 + k // 2), (x, y), rng.randint(1, 3))
        pygame.draw.rect(c, (40, 26, 18), (0, 52, W, H - 52), 14)
        pygame.draw.rect(c, (22, 14, 10), (0, 52, W, H - 52), 3)
        add_glow(c, (640, 300), 640, (50, 40, 20), 1.6, 0.8)
        _CORK = c
    return _CORK

class BoardScene(Scene):
    name = 'board'; hud = True
    PW, PH = 150, 190
    CW, CH = 134, 68
    def __init__(self, app):
        super().__init__(app)
        g = self.g
        self.pos = g.board_pos
        if 'victim' not in self.pos:
            self.pos['victim'] = [640, 160]
            for i, sid in enumerate(SUSPECT_ORDER):
                self.pos['s:' + sid] = [190 + i * 225, 346]
        self.order = ['victim'] + ['s:' + s for s in SUSPECT_ORDER]
        self.cache = {}
        self.drag = None; self.moved = 0
        self.sync()
    def sync(self):
        g = self.g
        for cid in g.found:
            k = 'c:' + cid
            if k not in self.order:
                idx = g.found.index(cid)
                if k not in self.pos:
                    if idx < 24:
                        self.pos[k] = [100 + (idx % 8) * 158, 484 + (idx // 8) * 66]
                    else:
                        j = idx - 24
                        self.pos[k] = [100 + (j % 8) * 158, 150 + (j // 8) * 70]
                self.order.append(k)
    def size(self, k):
        if k == 'victim':
            return (130, 168)
        return (self.PW, self.PH) if k.startswith('s:') else (self.CW, self.CH)
    def rect(self, k):
        x, y = self.pos[k]; w, h = self.size(k)
        return pygame.Rect(int(x - w / 2), int(y - h / 2), w, h)
    def surf(self, k):
        if k in self.cache:
            return self.cache[k]
        w, h = self.size(k)
        base = pygame.Surface((w + 12, h + 12), pygame.SRCALPHA)
        sh = pygame.Surface((w, h), pygame.SRCALPHA); sh.fill((0, 0, 0, 110))
        base.blit(sh, (8, 9))
        card = pygame.Rect(2, 2, w, h)
        if k == 'victim':
            pygame.draw.rect(base, (226, 220, 206), card)
            pygame.draw.rect(base, (28, 26, 30), (12, 12, w - 20, h - 62))
            pygame.draw.circle(base, (60, 58, 66), (w // 2 + 2, 66), 26); pygame.draw.polygon(base, (50, 50, 58), [(10, h - 50), (30, 98), (w - 22, 98), (w - 8, h - 50)])
            pygame.draw.line(base, CRIM, (24, 24), (w - 18, h - 56), 4); pygame.draw.line(base, CRIM, (w - 18, 24), (24, h - 56), 4)
            f = F(14, bold=True, italic=True)
            for i, ln in enumerate(('SIR EDMUND', 'BLACKWOOD', 'd. 9:17 PM')):
                base.blit(f.render(ln, True, (30, 26, 24)), (card.centerx - f.size(ln)[0] // 2, h - 46 + i * 15))
        elif k.startswith('s:'):
            sid = k[2:]
            pygame.draw.rect(base, (232, 228, 216), card)
            ph = pygame.Rect(12, 12, w - 20, w - 20)
            pygame.draw.rect(base, (28, 26, 32), ph)
            pt = pygame.Surface((ph.w, ph.h), pygame.SRCALPHA)
            draw_portrait(pt, sid, pygame.Rect(0, 8, ph.w, int(ph.h * 1.25)))
            base.blit(pt, ph.topleft)
            f = F(18, bold=True, italic=True)
            nm = SUSPECTS[sid]['short']
            base.blit(f.render(nm, True, (30, 26, 24)), (card.centerx - f.size(nm)[0] // 2, h - 40))
            f2 = F(11, bold=True, kind='sans'); rl = SUSPECTS[sid]['role'].upper()
            base.blit(f2.render(rl, True, (110, 100, 90)), (card.centerx - f2.size(rl)[0] // 2, h - 18))
        else:
            cid = k[2:]
            c = CLUES[cid]
            pygame.draw.rect(base, (238, 226, 190), card)
            pygame.draw.rect(base, CRIM if c['hidden'] else (120, 130, 150), (card.x, card.y, w, 8))
            f = F(14, bold=True, kind='sans')
            for i, ln in enumerate(wrap(c['title'], f, w - 14)[:3]):
                base.blit(f.render(ln, True, (36, 28, 22)), (card.x + 8, card.y + 14 + i * 17))
        ang = random.Random(k).uniform(-3.2, 3.2) if k != 'victim' else -2
        img = pygame.transform.rotate(base, ang)
        self.cache[k] = img
        return img
    def top_at(self, pos):
        for k in reversed(self.order):
            if self.rect(k).collidepoint(pos):
                return k
        return None
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            k = self.top_at(e.pos)
            if k:
                self.drag = k; self.moved = 0
                self.off = (self.pos[k][0] - e.pos[0], self.pos[k][1] - e.pos[1])
                self.order.remove(k); self.order.append(k)
                sfx('tick'); return True
        elif e.type == pygame.MOUSEMOTION and self.drag:
            self.moved += abs(e.rel[0]) + abs(e.rel[1])
            k = self.drag
            self.pos[k] = [clamp(e.pos[0] + self.off[0], 70, W - 70), clamp(e.pos[1] + self.off[1], 130, H - 40)]
            return True
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1 and self.drag:
            k = self.drag; self.drag = None
            if self.moved < 6:
                if k.startswith('c:'):
                    self.app.modals.append(ClueModal(self.app, k[2:], False))
                elif k.startswith('s:'):
                    self.app.go('interview', sid=k[2:])
                else:
                    self.app.modals.append(TextModal(self.app, 'SIR EDMUND BLACKWOOD', "Chairman of Blackwood Holdings, aged 67. Struck once from behind at 9:17 PM in his study. "
                                                     "He turned his back on his killer, so it was someone he did not fear. The weapon was a bronze falcon taken from "
                                                     "his own mantelpiece.", w=640, size=18, kind='serif'))
            return True
        return False
    def anchor(self, item):
        if ':' in item:
            k = 's:' + item.split(':')[0]
            x, y = self.pos[k]; return (x, y - self.PH / 2 + 4)
        x, y = self.pos['c:' + item]; return (x, y - self.CH / 2 + 4)
    def update(self, dt):
        self.sync()
    def draw(self, s):
        app = self.app; g = self.g; t = app.t
        s.blit(cork_bg(), (0, 0))
        # legend
        for i, (k, lab) in enumerate((('contradiction', 'Contradiction'), ('link', 'Link'), ('alibi', 'Alibi confirmed'))):
            pygame.draw.line(s, KIND_COL[k], (24, 76 + i * 20), (56, 76 + i * 20), 4)
            draw_text(s, lab, F(13, bold=True, kind='sans'), (230, 214, 190), (64, 68 + i * 20), shadow=(0, 0, 0))
        draw_text(s, 'Drag the cards. Click to inspect.', F(14, italic=True), (230, 214, 190), (W - 24, 66), 'topright', shadow=(0, 0, 0))
        # strings
        hover_lab = None
        for fid in g.findings:
            f = FINDINGS[fid]
            try:
                a = self.anchor(f['a']); b = self.anchor(f['b'])
            except KeyError:
                continue
            col = KIND_COL[f['kind']]
            sag = 22 + abs(a[0] - b[0]) * 0.05
            pts = []
            for i in range(21):
                u = i / 20
                pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + math.sin(u * math.pi) * sag))
            pygame.draw.lines(s, (20, 12, 8), False, [(x + 3, y + 5) for x, y in pts], 3)
            pygame.draw.lines(s, col, False, pts, 3)
            mid = pts[10]
            pygame.draw.circle(s, col, (int(mid[0]), int(mid[1])), 6); pygame.draw.circle(s, (20, 12, 8), (int(mid[0]), int(mid[1])), 6, 1)
            if math.hypot(app.mouse[0] - mid[0], app.mouse[1] - mid[1]) < 18:
                hover_lab = (f, mid)
        # items
        for k in self.order:
            img = self.surf(k)
            r = self.rect(k)
            s.blit(img, img.get_rect(center=r.center))
            pin = (r.centerx, r.y + 2)
            pygame.draw.circle(s, (20, 8, 8), (pin[0] + 2, pin[1] + 3), 7)
            pygame.draw.circle(s, (190, 36, 40), pin, 7); pygame.draw.circle(s, (240, 130, 130), (pin[0] - 2, pin[1] - 2), 2)
            if k.startswith('s:'):
                sid = k[2:]
                st = g.suspect_status(sid)
                if st != 'open':
                    txt, col = STATUS_TXT[st]
                    img = F(17, bold=True, kind='sans').render(txt, True, col)
                    stamp = pygame.Surface((img.get_width() + 16, img.get_height() + 8), pygame.SRCALPHA)
                    pygame.draw.rect(stamp, col, stamp.get_rect(), 3, border_radius=4)
                    stamp.blit(img, (8, 4))
                    stamp = pygame.transform.rotate(stamp, 14 if st == 'broken' else -12)
                    s.blit(stamp, stamp.get_rect(center=(r.centerx, r.centery + 20)))
            if self.drag is None and r.collidepoint(app.mouse) and k == self.top_at(app.mouse):
                pygame.draw.rect(s, GOLD, r.inflate(6, 6), 2, border_radius=3)
        if hover_lab:
            f, mid = hover_lab
            img = F(15, bold=True, kind='sans').render(f['title'], True, WHITE)
            tr = img.get_rect(midbottom=(mid[0], mid[1] - 14)).inflate(16, 10)
            pygame.draw.rect(s, (10, 10, 14), tr, border_radius=5); pygame.draw.rect(s, KIND_COL[f['kind']], tr, 2, border_radius=5)
            s.blit(img, img.get_rect(center=tr.center))
        if not g.findings:
            draw_text(s, 'Connect evidence in the notebook (COMPARE) and red, gold and green string will appear here.', F(15, italic=True), (230, 214, 190), (W // 2, H - 18), 'center', shadow=(0, 0, 0))
        vignette(s, 130)

class AccuseScene(Scene):
    name = 'accuse'; hud = True
    def __init__(self, app):
        super().__init__(app)
        self.sel = None
        self.cards = [pygame.Rect(50 + i * 236, 160, 220, 400) for i in range(5)]
        self.go_btn = Button((470, 612, 340, 56), 'MAKE THE ACCUSATION', self.confirm, 'red', 22, enabled=False)
        self.btns = [self.go_btn, Button((50, 624, 200, 44), 'KEEP LOOKING', lambda: app.go('map'), 'ghost', 18)]
    def confirm(self):
        sid = self.sel
        g = self.g
        cnt = '%d connections and %d pieces of evidence' % (len(g.findings), len(g.found))
        self.app.modals.append(TextModal(self.app, 'ARE YOU CERTAIN?',
                                         'You are about to accuse %s of murder.\n\nThis is final. You have %s on file, and you will not get a second chance.' % (SUSPECTS[sid]['name'], cnt),
                                         [('NOT YET', None, 'ghost'), ('I ACCUSE', self.do, 'red')], w=620, size=19, col=CRIM, kind='serif'))
    def do(self):
        g = self.g
        g.accused = self.sel; g.active = False
        sfx('sting')
        self.app.go('reveal', accused=self.sel)
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.cards):
                if r.collidepoint(e.pos):
                    self.sel = SUSPECT_ORDER[i]; self.go_btn.enabled = True; sfx('click'); return True
        return super().event(e)
    def draw(self, s):
        app = self.app; g = self.g
        s.fill((10, 8, 10))
        add_glow(s, (640, 380), 700, (60, 12, 16), 1.5, 0.8)
        draw_text(s, 'WHO KILLED SIR EDMUND BLACKWOOD?', F(36, bold=True), CRIM, (640, 90), 'center', shadow=(0, 0, 0))
        draw_text(s, 'Choose carefully. An innocent person is not an acceptable mistake.', F(18, italic=True), GREY, (640, 128), 'center')
        for i, r in enumerate(self.cards):
            sid = SUSPECT_ORDER[i]; S = SUSPECTS[sid]
            hov = r.collidepoint(app.mouse); sel = sid == self.sel
            rr = r.move(0, -10 if (hov or sel) else 0)
            if sel:
                add_glow(s, rr.center, 260, CRIM, 2.0, 0.5)
            panel(s, rr, (18, 16, 20, 245), CRIM if sel else (GOLD if hov else GOLD_D), 10, 4 if sel else 2)
            pr = pygame.Rect(rr.x + 10, rr.y + 10, rr.w - 20, 250)
            pygame.draw.rect(s, (28, 26, 32), pr, border_radius=6)
            old = s.get_clip(); s.set_clip(pr); draw_portrait(s, sid, pr.inflate(0, 40).move(0, 20)); s.set_clip(old)
            draw_text(s, S['short'], F(26, bold=True), WHITE, (rr.centerx, rr.y + 282), 'center')
            draw_text(s, S['role'], F(14, kind='sans'), GOLD, (rr.centerx, rr.y + 312), 'center')
            status_chip(s, sid, g, (rr.centerx - 52, rr.y + 338), 12)
            mk = MOTIVE_CLUE[sid]
            draw_text(s, 'motive known' if mk in g.found else 'motive unknown', F(12, kind='sans'), GREEN if mk in g.found else GREY, (rr.centerx, rr.y + 372), 'center')
        self.draw_btns(s)
        vignette(s, 150)

# --------------------------------------------------------------------------
class RevealScene(Scene):
    name = 'reveal'
    def __init__(self, app, accused):
        super().__init__(app)
        self.accused = accused
        g = self.g
        self.slides = []
        if accused:
            self.slides.append(('accuse', None))
        self.slides.append(('verdict', None))
        for i in range(len(TRUTH_STEPS)):
            self.slides.append(('step', i))
        self.i = -1; self.t = 0.0
        self.next_btn = Button((930, 640, 300, 52), 'CONTINUE', self.advance, 'gold', 20)
        self.skip_btn = Button((700, 646, 200, 40), 'SKIP TO END', lambda: self.finish(), 'ghost', 15)
        self.btns = [self.next_btn, self.skip_btn]
        self.advance()
    def finish(self):
        self.app.go('ending')
    def advance(self):
        self.i += 1
        if self.i >= len(self.slides):
            self.finish(); self.i = len(self.slides) - 1; return
        kind, n = self.slides[self.i]
        self.t = 0.0
        g = self.g
        if kind == 'accuse':
            S = SUSPECTS[self.accused]
            self.head = 'THE ACCUSATION'
            self.typer = Typer('You turn to face %s.\n\n"You killed Sir Edmund Blackwood," you say.\n\nNobody in the room breathes.' % S['name'], 40)
            self.who = self.accused; self.mood = 'tense'; self.col = GOLD
        elif kind == 'verdict':
            g = self.g
            sfx('good' if self.accused == KILLER else 'bad')
            if self.accused == KILLER:
                self.head = 'YOU WERE RIGHT.'; self.col = GREEN
                self.typer = Typer('The murderer of Sir Edmund Blackwood was ELEANOR VOSS.\n\nHere is how it happened, and how your evidence holds up.', 45)
            elif self.accused is None:
                self.head = "TIME'S UP."; self.col = CRIM
                self.typer = Typer('The storm has passed. The roads are open. The murderer of Sir Edmund Blackwood was ELEANOR VOSS.\n\nHere is how it happened.', 45)
            else:
                self.head = 'YOU WERE WRONG.'; self.col = CRIM
                self.typer = Typer('%s did not kill Sir Edmund Blackwood. The murderer was ELEANOR VOSS.\n\nHere is what you missed.' % SUSPECTS[self.accused]['name'], 45)
            self.who = KILLER; self.mood = 'tense'
        else:
            title, text, ev = TRUTH_STEPS[n]
            self.head = 'THE TRUTH  %d/%d  -  %s' % (n + 1, len(TRUTH_STEPS), title); self.col = GOLD
            self.typer = Typer(text, 120)
            self.who = KILLER; self.mood = 'tense' if n in (3, 4) else None
        last = self.i == len(self.slides) - 1
        self.next_btn.label = 'SEE YOUR RESULT' if last else 'CONTINUE'
        self.skip_btn.enabled = not last
        sfx('sting', 0.5)
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.btns:
                if b.click(e.pos):
                    return True
            if not self.typer.done:
                self.typer.skip(); return True
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN):
            if not self.typer.done:
                self.typer.skip()
            else:
                self.advance()
        return False
    def update(self, dt):
        self.t += dt; self.typer.update(dt)
    def draw(self, s):
        app = self.app; g = self.g
        s.fill((6, 5, 8))
        kind, n = self.slides[self.i]
        # spotlight
        cone = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(cone, (255, 226, 160, 26), [(310, 0), (350, 0), (560, 640), (100, 640)])
        s.blit(cone, (0, 0))
        add_glow(s, (330, 380), 340, (160, 120, 60), 1.8, 0.7)
        a = clamp(self.t / 0.6, 0, 1)
        pr = pygame.Rect(90, 100, 480, 560)
        old = s.get_clip(); s.set_clip(pygame.Rect(0, 60, 660, 660))
        p = portrait(self.who, self.mood)
        sc = 540 / 380.0
        img = pygame.transform.smoothscale(p, (int(300 * sc), 540))
        img.set_alpha(int(255 * a))
        s.blit(img, (330 - img.get_width() // 2, 150 + math.sin(app.t * 1.4) * 3))
        s.set_clip(old)
        draw_text(s, SUSPECTS[self.who]['name'].upper(), F(22, bold=True), WHITE if kind != 'verdict' else self.col, (330, 690), 'center', shadow=(0, 0, 0))
        # text panel
        r = pygame.Rect(660, 70, 580, 560)
        panel(s, r, (14, 13, 18, 240), self.col, 10, 2)
        draw_text(s, self.head, F(24, bold=True), self.col, (r.x + 24, r.y + 20))
        pygame.draw.line(s, GOLD_D, (r.x + 24, r.y + 58), (r.right - 24, r.y + 58))
        lines = wrap(self.typer.text, F(20), r.w - 50)
        y = draw_lines(s, lines, F(20), (232, 224, 204), (r.x + 24, r.y + 74), 28, self.typer.n)
        if kind == 'step':
            ev = TRUTH_STEPS[n][2]
            y = max(y + 14, r.y + 250)
            draw_text(s, 'THE EVIDENCE', F(13, bold=True, kind='sans'), GOLD_D, (r.x + 24, y))
            y += 24
            for cid in ev:
                c = CLUES[cid]; got = cid in g.found
                col = GREEN if got else CRIM
                if got:
                    pygame.draw.lines(s, col, False, [(r.x + 28, y + 9), (r.x + 33, y + 14), (r.x + 42, y + 3)], 3)
                else:
                    pygame.draw.line(s, col, (r.x + 28, y + 3), (r.x + 40, y + 15), 3); pygame.draw.line(s, col, (r.x + 40, y + 3), (r.x + 28, y + 15), 3)
                txt = c['title'] if got else '%s  (missed - %s)' % (c['title'], ROOMS[c['room']]['name'])
                draw_text(s, txt, F(16, kind='sans'), WHITE if got else (200, 140, 140), (r.x + 56, y))
                y += 25
        if self.i == len(self.slides) - 1:
            kk = g.key_count()
            draw_text(s, 'You made %d of %d key connections.' % (kk, len(KEY_FINDINGS)), F(16, italic=True), GOLD, (r.x + 24, r.bottom - 36))
        self.draw_btns(s)
        vignette(s, 170)

class EndingScene(Scene):
    name = 'ending'
    def __init__(self, app):
        super().__init__(app)
        g = self.g
        g.active = False
        self.res = g.final()
        self.t = 0.0
        e = self.res['ending']
        self.title, self.sub, self.col, self.text = ENDINGS[e]
        if e == 'wrong':
            self.text = WRONG_ACCUSED[g.accused] + '\n\n' + self.text
        self.lines = wrap(self.text, F(19), 560)
        self.btns = [Button((60, 640, 250, 50), 'PLAY AGAIN', lambda: app.start_case(g.diff), 'gold', 19),
                     Button((324, 640, 250, 50), 'CHANGE DIFFICULTY', lambda: app.go('difficulty'), 'ghost', 17),
                     Button((588, 640, 150, 50), 'TITLE', lambda: app.go('title'), 'ghost', 17),
                     Button((752, 640, 130, 50), 'QUIT', app.quit, 'ghost', 17)]
        sfx('good' if e in ('perfect', 'solid') else 'bad')
    def update(self, dt):
        self.t += dt
    def draw(self, s):
        app = self.app; g = self.g; res = self.res
        s.blit(app.backdrop, (0, 0)); dim(s, 205)
        app.rain.draw(s, 0.6); vignette(s, 170)
        draw_text(s, self.sub, F(16, bold=True, kind='sans'), GREY, (60, 52))
        draw_text(s, self.title, F(56, bold=True), self.col, (60, 74), shadow=(0, 0, 0))
        pygame.draw.line(s, self.col, (60, 150), (620, 150), 2)
        k = int(clamp(self.t * 90, 0, 9999))
        draw_lines(s, self.lines, F(19), (226, 218, 198), (60, 168), 27, k)
        # facts
        fy = 440
        facts = [('Evidence found', '%d / %d' % (len(g.found), len(CLUES))), ('Connections made', '%d / %d' % (len(g.findings), len(FINDINGS))),
                 ('Suspects cleared', '%d / 4' % g.cleared_count()), ('Time left', fmt_time(g.time_left)), ('Hints used', str(g.hints_used))]
        for i, (a, b) in enumerate(facts):
            draw_text(s, a, F(16, kind='sans'), GREY, (60, fy + i * 26))
            draw_text(s, b, F(16, bold=True, kind='sans'), WHITE, (260, fy + i * 26))
        # score table
        r = pygame.Rect(690, 52, 540, 560)
        panel(s, r, (14, 13, 18, 240), GOLD_D, 10, 2)
        draw_text(s, 'CASE REPORT', F(26, bold=True), GOLD, (r.x + 28, r.y + 18))
        p = g.parts
        rows = [('Evidence discovered', '+%d' % p['clues']), ('Statements taken', '+%d' % p['statements']), ('Connections made', '+%d' % p['findings']),
                ('Hints used', ('-%d' % p['hints']) if p['hints'] else '0'), ('Wrong comparisons', ('-%d' % p['penalties']) if p['penalties'] else '0'), ('Investigation score', '{:,}'.format(res['base'])),
                ('Verdict bonus', '%+d' % res['bonus']), ('Time bonus', '+%d' % res['time_bonus']), ('Difficulty (%s)' % g.cfg['name'], 'x%.2f' % res['mult'])]
        y = r.y + 70
        for i, (a, b) in enumerate(rows):
            if self.t < 0.5 + i * 0.28:
                break
            tot = a == 'Investigation score'
            draw_text(s, a, F(18, bold=tot, kind='sans'), WHITE if tot else (200, 194, 180), (r.x + 28, y))
            draw_text(s, b, F(18, bold=True, kind='mono'), GREEN if b.startswith('+') else CRIM if b.startswith('-') else GREY if b == '0' else GOLD, (r.right - 28, y), 'topright')
            if tot:
                pygame.draw.line(s, GOLD_D, (r.x + 28, y - 4), (r.right - 28, y - 4))
            y += 34
        t0 = 0.5 + 9 * 0.28
        if self.t > t0:
            pygame.draw.line(s, GOLD, (r.x + 28, y + 6), (r.right - 28, y + 6), 2)
            draw_text(s, 'FINAL SCORE', F(16, bold=True, kind='sans'), GREY, (r.x + 28, y + 22))
            val = int(res['total'] * clamp((self.t - t0) / 1.4, 0, 1))
            draw_text(s, '{:,}'.format(val), F(54, bold=True), GOLD, (r.x + 28, y + 42))
            if self.t > t0 + 1.4:
                a = clamp((self.t - t0 - 1.4) / 0.35, 0, 1)
                sc = 1 + (1 - a) * 1.5
                img = F(120, bold=True).render(res['rank'], True, self.col)
                ring = pygame.Surface((190, 190), pygame.SRCALPHA)
                pygame.draw.circle(ring, self.col + (255,), (95, 95), 88, 6)
                ring.blit(img, img.get_rect(center=(95, 98)))
                ring = pygame.transform.rotate(ring, -10)
                ring = pygame.transform.smoothscale(ring, (int(ring.get_width() * sc), int(ring.get_height() * sc)))
                ring.set_alpha(int(240 * a))
                s.blit(ring, ring.get_rect(center=(r.right - 130, y + 90)))
        self.draw_btns(s)

SCENES = dict(title=TitleScene, difficulty=DifficultyScene, briefing=BriefingScene, map=MapScene, room=RoomScene,
              interview=InterviewScene, notebook=NotebookScene, board=BoardScene, accuse=AccuseScene,
              reveal=RevealScene, ending=EndingScene)

def _make_icon():
    ic = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.circle(ic, (14, 12, 16), (32, 32), 31)
    pygame.draw.circle(ic, GOLD, (28, 28), 17, 5)
    pygame.draw.line(ic, GOLD, (40, 40), (55, 55), 7)
    pygame.draw.circle(ic, CRIM, (28, 28), 6)
    return ic

def main():
    if sys.platform.startswith('win'):
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()      # crisp window on high-DPI displays
        except Exception:
            pass
    pygame.init()
    try:
        pygame.display.set_icon(_make_icon())
    except Exception:
        pass
    app = App()
    app.run()

if __name__ == '__main__':
    main()
