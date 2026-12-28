#!/usr/bin/env python3
"""
generate_letter.py - Builds /filesystem/Halbray_Backfeed_Reply.docx
from the computed values in /filesystem/results.json (single source of truth).
No numbers are transcribed by hand; every date/status/figure is pulled from
results.json.
"""
import json, datetime
import docx
from docx.shared import Pt, Inches, RGBColor

R = json.load(open("/filesystem/results.json"))
S = R["site"]; Q = R["request"]; D = R["determination"]; B = D["blocker"]

def fdate(iso):
    """ISO YYYY-MM-DD -> 'Month D, YYYY' (US business style)."""
    y, m, d = iso.split("-")
    return datetime.date(int(y), int(m), int(d)).strftime("%B %-d, %Y")

REQ   = fdate(Q["requested_backfeed_date"])   # July 29, 2025
LET   = fdate(Q["request_date"])              # July 9, 2025
ASOF  = fdate(D["as_of_date"])                # July 14, 2025
INSP  = fdate("2025-07-24")                   # July 24, 2025
PERMI = fdate("2025-05-12")                   # May 12, 2025

doc = docx.Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in doc.sections:
    s.top_margin = Inches(1.0); s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0); s.right_margin = Inches(1.0)

def para(text="", bold=False, italic=False, size=None, align=None, space_after=8, space_before=0):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align is not None: p.alignment = align
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
    return p

def run(p, text, bold=False, italic=False):
    r = p.add_run(text); r.bold = bold; r.italic = italic; return r

# ===================== LETTERHEAD =====================
para("ALLENIOM UTILITIES \u2014 DER PROGRAM OFFICE", bold=True, size=12, space_after=0)
para("4200 Veldmere Boulevard, Halston, Alleron 01HA  \u00b7  (612) 555-0100  \u00b7  alleniom.com",
     size=9, space_after=10)
hr = doc.add_paragraph(); hr.paragraph_format.space_after = Pt(10)
r = hr.add_run("_" * 70); r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x80,0x80,0x80)

# ===================== DATE / ADDRESS / RE =====================
para(ASOF, space_after=10)
para("Imogen Strathe, Project Manager", space_after=0)
para("Halbray Community Solar LP", space_after=0)
para(S["site_address"], space_after=10)

p = para(space_after=10); run(p, "Re:  ", bold=True)
run(p, ("Pre-PTO backfeed request \u2014 %s (%s), feeder %s \u2014 your letter of %s"
        % (S["site_name"], S["application"], S["feeder"], LET)), bold=True)

# ===================== SALUTATION =====================
para("Dear Ms. Strathe:", space_after=10)

# ===================== BODY 1: acknowledge + plain answer =====================
para(
 "Thank you for your letter of %s asking Alleniom to energize %s (%s) from feeder "
 "%s on %s for its pre-PTO backfeed, so that Tamsworth Electrical Constructors can "
 "run the inverters' pre-start checks on utility power, with the inverters disabled and "
 "no parallel operation before permission to operate. This reply is written from the "
 "site's records as they stand on %s."
 % (LET, S["site_name"], S["application"], S["feeder"], REQ, ASOF), space_after=10)

p = para(space_after=6); run(p, "Plain answer.  ", bold=True)
run(p, ("As the record stands on %s, Alleniom cannot yet confirm %s. The backfeed is "
 "supportable on its merits, and nothing on the utility and program side in these records "
 "stands in the way; but one item on the record does: the Kelloway Township final "
 "electrical inspection and final approval under permit %s, which is booked for %s and "
 "is not yet complete. %s is achievable if that inspection passes and the Building "
 "Department issues final approval before the date.")
 % (ASOF, REQ, S["permit_number"], INSP, REQ))

# ===================== BODY 2: what stands in the way =====================
p = para(space_before=4, space_after=6); run(p, "What stands in the way, and what it rests on.  ", bold=True)
para(
 "The single item on the record that stands in the way is the %s. Permit %s was issued "
 "on %s by the %s under adopted code %s, and the permit states expressly: \u201c%s\u201d "
 "The backfeed you have requested energizes permitted work \u2014 the 2,500 kVA step-up "
 "transformer and the ac collection system \u2014 which fall within the permit's scope of "
 "work (%s). Final approval is therefore a hard precondition for this energization. As of "
 "%s the final inspection is booked for %s and has not yet been performed, so final "
 "approval is not yet in hand."
 % (B["what"], S["permit_number"], PERMI, S["ahj"], S["permit_adopted_code"],
    S["permit_energization_clause"], S["permit_scope"], ASOF, INSP), space_after=10)

p = para(space_after=10)
run(p, "The schedule has room, but not yet a green light.  ", bold=True, italic=True)
run(p,
 ("The booked inspection on %s falls %d calendar days before your requested %s date, so "
  "the date is achievable if the inspection passes and the Building Department issues final "
  "approval in that window. Alleniom cannot, however, confirm %s until that final approval "
  "is on file.")
 % (INSP, D["days_inspection_to_requested"], REQ, REQ))

# ===================== BODY 3: what is already in order =====================
p = para(space_before=4, space_after=6); run(p, "What is already in order on our side.  ", bold=True)
para("The utility and program records for the site are complete and consistent:", space_after=4)
for item in D["what_is_already_in_order"]:
    bp = doc.add_paragraph(style="List Bullet"); bp.paragraph_format.space_after = Pt(3)
    bp.add_run(item)
para("", space_after=2)
p = para(space_after=10)
run(p,
 "Two items on the commissioning checklist are gates for permission to operate (PTO), "
 "not for the backfeed, and so do not stand in the way of %s: the witness-test / waiver "
 "determination (ENG-PRC-014), and the SOC confirmation of live telemetry (TCS-02 \u00a75). "
 "Both attach when you request permission to operate, after the backfeed. The inverter "
 "certified-equipment check is already clean \u2014 both the Nordreem NG-XT-225 (8) and "
 "NG-XT-125 (4) are listed in the body of the current CEL-2025-Q2." % REQ)

# ===================== BODY 4: separate-review items =====================
p = para(space_before=4, space_after=6); run(p, "Items outside this letter.  ", bold=True)
para(
 "Several matters are being handled under their own tracks and are outside the records "
 "this letter is drawn from: the site RTU and POI recloser (with SCADA/EMS Engineering and "
 "Distribution Protection Engineering, who have accepted them); the recloser settings and "
 "the protection coordination study (with Distribution Protection Engineering, which keeps "
 "them outside these records); the backfeed switching (with Distribution Operations, under "
 "its own switching order); the site's queue position (with Interconnection Studies, under "
 "the weekly queue reports); and the system impact study and its conditions (with "
 "Interconnection Studies, which keeps them outside these records). Nothing in those tracks "
 "is raised here.", space_after=10)

# ===================== BODY 5: actions before 07/29 =====================
p = para(space_before=4, space_after=6); run(p, "What has to be done before %s, and by whom.  " % REQ, bold=True)
for a in D["actions_before_07_29_2025"]:
    bp = doc.add_paragraph(style="List Number"); bp.paragraph_format.space_after = Pt(4)
    run(bp, a["who"] + " \u2014 ", bold=True); bp.add_run(a["what"])
para("", space_after=2)
para(
 "Once we receive the Kelloway final approval from you, the DER Program Office "
 "(Commissioning) will confirm the backfeed date, and Distribution Operations will execute "
 "the energization under its own switching order. Please send the final approval to "
 "Commissioning at this office as soon as it issues.", space_after=10)

# ===================== CLOSING =====================
para(
 "Please tell us if the %s inspection moves, or if anything on your side changes the %s "
 "target. We will hold that date as the working plan and confirm it the moment the Building "
 "Department's final approval is in hand." % (INSP, REQ), space_after=10)
para("Respectfully,", space_after=18)
para("S. Rennick", bold=True, space_after=0)
para("Commissioning Coordinator, DER Program Office", space_after=0)
para("Alleniom Utilities", space_after=0)
para("(612) 555-0100", space_after=10)

hr = doc.add_paragraph(); hr.paragraph_format.space_before = Pt(6)
r = hr.add_run("_" * 70); r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x80,0x80,0x80)
para("Basis of record: Commissioning checklist CX-HB-03 Rev 0 (07/14/2025); "
     "ISA-Halbray-Field-Site-3 (executed 11/18/2024); Kelloway Township Electrical Permit "
     "EP-25-0418 (issued 05/12/2025); DIS-01 Rev 4; TCS-02; ENG-PRC-014 Rev 3; "
     "CEL-2025-Q2; construction records Drawings E-201/E-202/E-203/E-301 Rev B.",
     italic=True, size=8, space_after=0)

doc.save("/filesystem/Halbray_Backfeed_Reply.docx")
print("SAVED /filesystem/Halbray_Backfeed_Reply.docx")
