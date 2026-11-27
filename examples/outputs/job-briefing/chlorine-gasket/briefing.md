# Pre-job briefing: Gasket replacement downstream of XV-210, 3" liquid chlorine line

**Job:** Replace leaking gasket on the flange downstream of XV-210 on the 3-inch liquid chlorine line from storage tank to reactor. Contractor crew, night shift. Ops close XV-210 and issue the permit.  
**Classified as:** Opening equipment not isolated · Maintenance / repair · Piping, Valve · Toxic or corrosive chemicals

> Someone died in 21 of 44 European major accidents and 9 of 12 US CSB investigations where equipment was opened without full isolation.

## What the data says
- Someone died in 21 of 44 European and 9 of 12 US accidents where equipment was opened without full isolation (37 and 24 deaths in total). *(source: psl.py profile --scenario 'Opening equipment not isolated' (EU eMARS comparison set + US CSB))*
- The most common isolation gap in European line-opening accidents was a single valve that leaked or was opened (15 of 44), then a line not drained, depressurised or purged (10 of 44) and the wrong equipment opened (7 of 44). *(source: psl.py profile --scenario 'Opening equipment not isolated', detail line_opening_isolation_gap (EU only, about two thirds low confidence))*
- Contractor management was a root cause in 8 of 40 line-opening accidents during maintenance. *(source: psl.py profile --scenario 'Opening equipment not isolated' --phase 'Maintenance / repair' (EU + US))*

## Before you start: checks
1. [ ] **XV-210 is an actuated valve: is its actuator air/power isolated, locked and tagged so it cannot open from the control room, a trip reset or a logic sequence, and does only the permit holder hold the key?**  
   Why: An automatic valve opened during maintenance and released liquid ammonia that killed a worker; in another case a valve knocked open during flange work released 3.8 t of ammonia. *[[E001168](https://emars.jrc.ec.europa.eu/en/emars/accident/view/891f340a-ac6d-11e9-bd0d-005056ad0167), [E000758](https://emars.jrc.ec.europa.eu/en/emars/accident/view/6923d7d1-c794-9738-05f2-05e41223dd72)]*
2. [ ] **Is XV-210 the only barrier between the chlorine storage tank and the open flange? If so, can a second valve upstream be closed and the section between them bled, or a blind fitted, before the flange is broken?**  
   Why: A single valve that leaked or was opened was the most common isolation gap (15 of 44 EU line-opening accidents); contractors were gassed fitting a blank against a gas main whose valve was leaking. *[[E000628](https://emars.jrc.ec.europa.eu/en/emars/accident/view/98382ac1-d1b1-aa8f-2ed2-24535a1c3bd0)]*
3. [ ] **Is the reactor side of the flange isolated too, by a named valve that is closed, locked and tagged (chlorine or reactor contents can flow back)?**  
   Why: A worker died from HF when a line next to his job was still connected to running plant. *[[E000576](https://emars.jrc.ec.europa.eu/en/emars/accident/view/c576d39b-63e9-cdef-2929-9b39476323fc)]*
4. [ ] **Who has proven the section between XV-210 and the reactor-side valve holds no liquid chlorine and is at zero pressure, and how (gauge read, vented to the scrubber, purged with the specified dry gas)? Is plant air kept off the line?**  
   Why: Line not drained, depressurised or purged was the second most common isolation gap (10 of 44 EU line-opening accidents). Compressed air used to clear liquid chlorine pushed chlorine into the plant air network, releasing it at about 12 points. *[[E000254](https://emars.jrc.ec.europa.eu/en/emars/accident/view/81a36652-ed5a-98ab-6593-a72bddcb625c)]*
5. [ ] **Has the permit holder walked the contractor crew to the flange and tagged it on site, so the flange opened is the one on the permit (and not the one upstream of XV-210)?**  
   Why: Wrong equipment opened: 7 of 44 EU line-opening accidents. Contract workers opened the wrong flange and released hydrogen sulphide; two died. *[[C3632](https://www.csb.gov/pemex-deer-park-chemical-release-/)]*
6. [ ] **Does every contractor on the crew know the chlorine hazard, wear the respiratory protection the permit specifies for the whole break, and know the escape route and who does rescue (no one enters the cloud without breathing apparatus)?**  
   Why: A contractor foreman who kept removing his mask died; at another flange job a reported gas smell was dismissed and the foreman died trying to rescue his crew. *[[E000628](https://emars.jrc.ec.europa.eu/en/emars/accident/view/98382ac1-d1b1-aa8f-2ed2-24535a1c3bd0), [E001201](https://emars.jrc.ec.europa.eu/en/emars/accident/view/2fca36c1-684c-11ea-985d-005056ad0167)]*
7. [ ] **Will any heat be used on or near the chlorine line (torch or heater to free bolts, drying, grinding)? If yes, stop and re-plan.**  
   Why: During maintenance an infrared heater overheated a chlorine-filled pipe and started a chlorine-iron fire that released 1,500 litres of chlorine. *[[E000284](https://emars.jrc.ec.europa.eu/en/emars/accident/view/ed6e6278-8319-eec8-e812-b3b1ddfadfb3)]*
8. [ ] **Is the new gasket the type and material the line specification requires for liquid chlorine, checked against the spec at the job site?**  
   Why: A gasket upgrade identified years earlier was still not done when a corroded gasket released HF in chlorine/HF service; one person died. *[[C3626](https://www.csb.gov/honeywell-geismar-chlorine-and-hydrogen-fluoride-releases/)]*

## Stop the job if
- The pressure gauge on the isolated section does not read zero after venting, or it rises again (XV-210 or the reactor-side valve may be passing).
- Anyone smells chlorine or a detector alarms: stop, close up if safe, move upwind. Never dismiss a reported smell.
- The flange tag on site does not match the permit, or the actuator of XV-210 is not locked out.
- Liquid or gas comes out when the first bolt is loosened.

## It happened before
- **[E001168](https://emars.jrc.ec.europa.eu/en/emars/accident/view/891f340a-ac6d-11e9-bd0d-005056ad0167) Ammonia release** (eMARS, Europe, 2019, 1 killed)  
  While preparing an ammonia tank for inspection, operators mishandled valves during transfer to a second tank and an automatic valve opened, releasing liquid ammonia that killed one worker.  
  *Relevance:* Automatic valve opened during maintenance on a liquefied toxic gas; XV-210 is also an actuated valve.
- **[C3632](https://www.csb.gov/pemex-deer-park-chemical-release-/) PEMEX Deer Park Chemical Release** (CSB, USA, 2024, 2 killed)  
  Lesson from the investigation: Contract workers opened the wrong flange and released hydrogen sulfide. Mark and verify the exact equipment before any line opening.  
  *Relevance:* CSB investigation: contractors opened the wrong flange on a toxic line during maintenance; two killed.
- **[E000628](https://emars.jrc.ec.europa.eu/en/emars/accident/view/98382ac1-d1b1-aa8f-2ed2-24535a1c3bd0) Accident occurred during the installation of a shut-off plate in a 3200mm pipeline containing blast furnace gas** (eMARS, Europe, 2006, 1 killed)  
  While contractors fitted a blanking plate on a blast furnace gas main with a leaking valve, carbon monoxide poisoned four workers; the foreman, who kept removing his mask, died.  
  *Relevance:* Contractors working against a single passing valve on a toxic gas line; the foreman who removed his mask died.
- **[E000758](https://emars.jrc.ec.europa.eu/en/emars/accident/view/6923d7d1-c794-9738-05f2-05e41223dd72) Release of ammonia from an erroneous ly opened valve** (eMARS, Europe, 1996, no deaths reported, older/other eMARS record)  
  While loosening flange bolts in a cramped space, a worker probably knocked open a quarter-turn valve, releasing 3.8 tonnes of ammonia and poisoning eleven people including firefighters.  
  *Relevance:* Flange bolts loosened next to a quarter-turn valve that got knocked open: 3.8 t of liquefied toxic gas, 11 poisoned.
- **[E000254](https://emars.jrc.ec.europa.eu/en/emars/accident/view/81a36652-ed5a-98ab-6593-a72bddcb625c) Accident occurred during maintenance in the chlorine transfer circuit of an electrolytic industry for the production of organo-halogens and salts** (eMARS, Europe, 1989, no deaths reported, older/other eMARS record)  
  During shutdown, compressed air used to clear residual liquid chlorine from a heater pushed chlorine into the plant air system, which released it at about 12 points; no injuries.  
  *Relevance:* Liquid chlorine trapped in a circuit during maintenance; clearing it with plant air spread chlorine through the plant.

## Limits of this briefing
Assumptions (the requester could not be asked): XV-210 is an automated on/off valve and the only planned isolation on the tank side; isolation on the reactor side was not stated; who drains, vents and purges the section, and where it vents to (scrubber), was not stated; the line will hold liquid chlorine under pressure up to XV-210; the reactor may be running. Confirm all of these before the permit is signed. Precedent fit: no case in the data is an exact gasket change on a chlorine line; the closest line-opening precedents involve ammonia, HF, H2S, carbon monoxide, and the chlorine-specific cases (E000254, E000284) come from other scenarios. E000254 and E000758 are older reports outside the comparison set. Detail tags (isolation gap) are EU only and about two thirds low confidence. Not citable from the data and therefore only general good practice: night-shift staffing and fatigue, scrubber/water-curtain readiness, chlorine-specific PPE grade, emergency plan for a larger release. This briefing supports, and does not replace, the permit-to-work and the site's chlorine procedures; it does not say the job is safe.

*Generated with process-safety-lessons. Precedent facts are copied from the data set (AI-written summaries of the original reports, checked as described in the data notes), not written for this briefing; every 'k of n' figure was recomputed from the data by script. Source: EU eMARS + US CSB accident data (statistics from 645 EU major accidents 1998-2025 and 122 CSB investigations). Older eMARS records outside the statistics set are marked. This briefing supports, and does not replace, the permit-to-work, JSA/JHA and the site's own procedures. Data: eMARS (© European Union) and U.S. CSB.*