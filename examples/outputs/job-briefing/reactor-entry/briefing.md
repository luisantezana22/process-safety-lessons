# Pre-job briefing: Internal inspection entry, reactor R-301

**Job:** Two site technicians enter reactor R-301 for internal inspection on Thursday. R-301 is normally nitrogen-blanketed and ran an amine batch last week. Unit shutdown starts Monday.  
**Site / date / by:** Thursday (shutdown from Monday)  
**Classified as:** Toxic or oxygen-poor confined space · Maintenance / repair · Reactor, Building / enclosed space · Inert gas (asphyxiant), Toxic or corrosive chemicals

> Every confined-space accident in the data killed someone: 6 of 6 in Europe and 3 of 3 in the US, and in several of them the dead included colleagues who went in to help.

## What the data says
- Someone died in 6 of 6 European and 3 of 3 US accidents where people were caught in a toxic or oxygen-poor confined space (small set: treat as a pattern, not a rate). *(source: psl.py profile --scenario 'Toxic or oxygen-poor confined space' (EU eMARS + US CSB comparison set))*
- Procedures / training was a root cause in 7 of 9 of these accidents; the hazard was not identified in 4 of 9. *(source: psl.py profile --scenario 'Toxic or oxygen-poor confined space', top_root_causes)*
- When equipment was opened without full isolation, the most common EU gap was a single valve that leaked or was opened (15 of 44 EU line-opening accidents). *(source: psl.py profile --scenario 'Opening equipment not isolated', detail tag line_opening_isolation_gap (EU only, mostly low confidence))*

## Before you start: checks
1. [ ] **Is every line into R-301 (nitrogen blanket supply, vent/relief header, amine feed and transfer lines) positively isolated by a blind or removed spool and locked, not just a closed valve?**  
   Why: Nitrogen from a connected dryer cut the oxygen in a manhole to 8-10% (E000520). *[[E000520](https://emars.jrc.ec.europa.eu/en/emars/accident/view/d89a082d-0478-c6b9-ced5-f0b583d4279f), [E001257](https://emars.jrc.ec.europa.eu/en/emars/accident/view/1d711c60-52be-11ec-9874-0050563f0167); 15 of 44 EU line-opening accidents: single valve leaked or was opened]*
2. [ ] **Who tested the air inside R-301 (oxygen, flammables, toxics for the amine) at top, middle and bottom just before entry, and is it monitored continuously while the technicians are inside?**  
   Why: In these precedents the oxygen-poor or toxic air gave no warning; their lessons call for testing the atmosphere before anyone enters or leans in. *[[E000520](https://emars.jrc.ec.europa.eu/en/emars/accident/view/d89a082d-0478-c6b9-ced5-f0b583d4279f), [E000912](https://emars.jrc.ec.europa.eu/en/emars/accident/view/571cbfbc-54f1-a868-1f7c-5b60e2975054), [E000570](https://emars.jrc.ec.europa.eu/en/emars/accident/view/c846a41f-f6dd-0112-d235-13a5e437a118)]*
3. [ ] **Until R-301 is proven breathable, is the open manway barricaded and signed so nobody leans in or puts their head in to look?**  
   Why: Two contractors died at a nitrogen-purged reactor opening (C3520); a worker was found dead with his upper body inside a nitrogen-filled manhole (E000520). *[[C3520](https://www.csb.gov/valero-delaware-city-refinery-asphyxiation-incident/), [E000520](https://emars.jrc.ec.europa.eu/en/emars/accident/view/d89a082d-0478-c6b9-ced5-f0b583d4279f)]*
4. [ ] **Is there a signed confined-space entry permit for R-301, and is the manway closed off or guarded during breaks and after the shift ends?**  
   Why: People entered without a permit or authorisation, or after work had ended for the day. *[[E000912](https://emars.jrc.ec.europa.eu/en/emars/accident/view/571cbfbc-54f1-a868-1f7c-5b60e2975054), [E000570](https://emars.jrc.ec.europa.eu/en/emars/accident/view/c846a41f-f6dd-0112-d235-13a5e437a118), [E001257](https://emars.jrc.ec.europa.eu/en/emars/accident/view/1d711c60-52be-11ec-9874-0050563f0167)]*
5. [ ] **Is a standby attendant at the manway the whole time, with breathing apparatus and a rescue plan that never relies on someone going in without it?**  
   Why: In these cases the would-be rescuers died too: 3 dead (E000912), 3 dead (E000570), 2 dead (C3520). *[[E000912](https://emars.jrc.ec.europa.eu/en/emars/accident/view/571cbfbc-54f1-a868-1f7c-5b60e2975054), [E000570](https://emars.jrc.ec.europa.eu/en/emars/accident/view/c846a41f-f6dd-0112-d235-13a5e437a118), [C3520](https://www.csb.gov/valero-delaware-city-refinery-asphyxiation-incident/); Someone died in 6 of 6 EU and 3 of 3 US confined-space accidents]*
6. [ ] **Has the amine residue been drained and washed out, and has someone confirmed what else could be inside (H2S if the amine was in sour gas service, flammable vapour from residue)?**  
   Why: H2S left in a shut-down amine regenerator killed a contractor opening the manhole (E000914); a flammable atmosphere in an amine tank exploded during cleaning, killing four (E000139). *[[E000914](https://emars.jrc.ec.europa.eu/en/emars/accident/view/23d47f3d-1855-c60d-b80a-562a1c9da837), [E000139](https://emars.jrc.ec.europa.eu/en/emars/accident/view/4e446f75-671c-91c4-3a8a-ac1956d652ac)]*
7. [ ] **Have both technicians been told the specific hazards of R-301 (nitrogen blanket, last batch, what each gas alarm means) and not only the general entry procedure?**  
   Why: Procedures / training and hazards not identified are the most frequent root causes in this scenario. *[Procedures / training in 7 of 9; hazard not identified in 4 of 9 confined-space accidents]*

## Also standard good practice (not drawn from the accident data)
- [ ] Forced ventilation with air (never oxygen or nitrogen) running before and during entry
- [ ] Personal gas monitor (O2, LEL, toxic) worn by each entrant and the attendant
- [ ] Lighting and tools suitable for a possibly flammable atmosphere
- [ ] Agreed communication and signal between entrants and attendant

## Stop the job if
- Oxygen below, or any flammable or toxic reading above, the permit limit, or any personal monitor alarms: everyone out, no re-entry until re-tested.
- The nitrogen supply or any other line into R-301 cannot be shown blinded or disconnected.
- The attendant has to leave the manway, or the rescue equipment is not at the manway.
- Unexpected liquid, residue or smell inside, or anyone feels dizzy or unwell.

## It happened before
- **[C3520](https://www.csb.gov/valero-delaware-city-refinery-asphyxiation-incident/) Valero Delaware City Refinery Asphyxiation Incident** (CSB, USA, 2005, 2 killed)  
  Lesson from the investigation: Two contractors died at a reactor opening purged with nitrogen; one was trying to rescue the other. Barricade nitrogen-purged openings and never rush a rescue.  
  *Relevance:* Closest match: a reactor opening that had been purged with nitrogen, during maintenance; the second death was a rescuer.
- **[E000912](https://emars.jrc.ec.europa.eu/en/emars/accident/view/571cbfbc-54f1-a868-1f7c-5b60e2975054) Accident on 26 May 2009 in the Conversion Production Area (APC) of the Mild Hydro Cracking (MHC-1) plant at the SARAS refinery** (eMARS, Europe, 2009, 3 killed)  
  A contractor entered a nitrogen-filled refinery vessel without a permit and was asphyxiated, and two co-workers who went in to help without breathing apparatus also died.  
  *Relevance:* Nitrogen-filled vessel entered without a permit; two colleagues went in to help without breathing apparatus and also died.
- **[E000570](https://emars.jrc.ec.europa.eu/en/emars/accident/view/c846a41f-f6dd-0112-d235-13a5e437a118) Deadly intoxication during the unloading of the catalyst from a reactor** (eMARS, Europe, 2002, 3 killed)  
  A contractor worker unloading catalyst entered a Claus reactor without breathing protection after work had ended; two colleagues followed to help, and all three died from toxic gas.  
  *Relevance:* Reactor entry during maintenance after work had stopped; access was not physically controlled and two rescuers followed.
- **[E000520](https://emars.jrc.ec.europa.eu/en/emars/accident/view/d89a082d-0478-c6b9-ced5-f0b583d4279f) Accident in an establishment producing raw materials and intermediates for the cosmetic industry** (eMARS, Europe, 2006, 1 killed)  
  A temporary worker was found dead with his upper body inside the manhole of a dewatering unit where nitrogen, probably from a connected dryer, had cut oxygen to 8-10%.  
  *Relevance:* Nitrogen migrated from connected equipment: why the blanket supply must be blinded, not just valved off.
- **[E000914](https://emars.jrc.ec.europa.eu/en/emars/accident/view/23d47f3d-1855-c60d-b80a-562a1c9da837) Accident on 11 April 2011 in the DEA3 amine regeneration unit of the distillation and desulphurization area at the SARAS refinery** (eMARS, Europe, 2011, 1 killed, older/other eMARS record)  
  Contractors opening a manhole on a refinery amine regenerator shut for maintenance were exposed to H2S left because a blanking plate had not been fitted; one died, one lost consciousness.  
  *Relevance:* Amine equipment shut down for maintenance still held H2S because a blanking plate was not fitted.

## Limits of this briefing
Assumptions to confirm (the requester was not available): R-301 will be drained, washed and purged from nitrogen to air between Monday and Thursday; the amine and whether it was in sour (H2S) service are not stated; who fits the blinds and signs the entry permit is not stated; the entrants are site staff, not contractors. The confined-space profile has only 9 accidents (6 EU, 3 US), so its figures describe what happened in those cases, not a probability. The 15 of 44 single-valve figure comes from EU line-opening accidents, used here because isolating the nitrogen supply is the same problem. E000914 is an older/other eMARS record outside the statistics set and comes from a refinery amine unit, not a batch reactor. Good-practice items are not drawn from the accident data. This briefing supports, and does not replace, the confined-space entry permit, the JSA and site procedures.

*Generated with process-safety-lessons. Precedent facts are copied from the data set (AI-written summaries of the original reports, checked as described in the data notes), not written for this briefing; every 'k of n' figure was recomputed from the data by script. Source: EU eMARS + US CSB accident data (statistics from 645 EU major accidents 1998-2025 and 122 CSB investigations). Older eMARS records outside the statistics set are marked. This briefing supports, and does not replace, the permit-to-work, JSA/JHA and the site's own procedures. Data: eMARS (© European Union) and U.S. CSB.*