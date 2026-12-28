#!/usr/bin/env python3
"""Compose the OpenProject work-package description (markdown) from results.json."""
import json
R = json.load(open("/filesystem/results.json"))
S = R["site"]; D = R["determination"]; B = D["blocker"]
md = f"""# {S['site_name']} \u2014 settle before pre-PTO backfeed

**Site:** {S['site_name']}
**Application:** {S['application']}
**Customer:** {S['customer']} (Imogen Strathe)
**Feeder:** {S['feeder']} \u00b7 Nameplate: {S['nameplate_mw_ac']} MW ac ({S['class_under_DIS01']})
**Permit:** {S['permit_number']} (Kelloway Township, issued 05/12/2025)
**Requested backfeed:** {R['request']['requested_backfeed_date']} \u00b7 **Record date:** {D['as_of_date']}

## Current posture
Pre-PTO backfeed requested by the customer on {R['request']['request_date']} for {R['request']['requested_backfeed_date']} to energize the step-up transformer and ac collection system from feeder {S['feeder']} (inverters disabled, no parallel operation before PTO). The utility and program side is complete in these records; one item stands in the way.

## What Halbray has to settle before the backfeed
1. **{B['what']}.** The permit states: \u201c{S['permit_energization_clause']}\u201d The backfeed energizes permitted work \u2014 the 2,500 kVA step-up transformer and the ac collection system \u2014 which fall within the permit scope. The final inspection is booked for **2025-07-24** ({D['days_inspection_to_requested']} calendar days before the requested date); not yet performed as of {D['as_of_date']}; final approval not yet issued.

"""
for i, a in enumerate(D["actions_before_07_29_2025"], start=1):
    md += f"   - **{a['who']}** \u2014 {a['what']}\n"
md += f"""
## Next required action
Obtain and submit the Kelloway final approval under {S['permit_number']}. On receipt, the DER Program Office (Commissioning) confirms the backfeed date and Distribution Operations executes the switching under its own order. {R['request']['requested_backfeed_date']} is the working target but is not confirmable until the final approval is in hand.

## Already in order (utility / program side)
"""
for it in D["what_is_already_in_order"]:
    md += f"- {it}\n"
md += """
## Under separate review (not in these records)
- Site RTU and POI recloser (SCADA/EMS Engineering; Distribution Protection Engineering \u2014 accepted).
- Recloser settings and protection coordination study (Distribution Protection Engineering \u2014 issued, kept outside these records).
- Backfeed switching (Distribution Operations \u2014 under its own switching order).
- Site queue position (Interconnection Studies \u2014 weekly queue reports).
- System impact study and its conditions (Interconnection Studies \u2014 kept outside these records).

*Backlog Review Directive DIR-2025-0627 \u2014 each project accounted for by name, application number, current posture, and next required action. Basis: commissioning record CX-HB-03 Rev 0; ISA-Halbray-Field-Site-3; permit EP-25-0418; DIS-01 Rev 4; TCS-02; ENG-PRC-014 Rev 3; CEL-2025-Q2.*
"""
open("/filesystem/work_package_description.md","w").write(md)
print("SAVED /filesystem/work_package_description.md")
print("chars:", len(md))
