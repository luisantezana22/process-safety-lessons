# Tagging rules: How chemical plants fail

These are the exact rules the AI followed when it read each European (eMARS) report. The US (CSB) investigations were tagged with the same cause, phase, equipment, event and hazard lists in an earlier round; their scenario and recommendation types follow sections 13 and 14. Each CSB recommendation was classified by the strongest measure it asks for, in this order: Inherent safety > Engineered safeguard > Inspection / maintenance programme > Management system > Procedure / training > Emergency preparedness > Regulation / standards / guidance.

Author: Luis Antezana Tomasi. Data: eMARS (© European Union) and the U.S. Chemical Safety Board.

Each European report was tagged so it can be compared with 122 US Chemical Safety Board (CSB)
investigations that were already tagged with the vocabulary below. Consistency matters more than anything:
use ONLY the exact strings listed here (copy them character for character), and apply the definitions literally.

Read every record in full (description, causes_text, consequences, lessons_text, coded_fields). Tag from what the
report says. Do not guess beyond the text. `coded_fields` are the authority's own codes: use them as hints, but the
free text decides.

## Output format

Write one JSON object per input record, one per line (JSON Lines), in the same order as the input file.
Every key below must be present.

```json
{"id": "E001001",
 "what_happened": "One plain sentence, max 30 words, what happened and the result.",
 "phase": "Startup",
 "events": ["Toxic release"],
 "hazards": ["Flammable gas / vapour", "Toxic or corrosive chemicals"],
 "equipment": ["Furnace / heater", "Valve"],
 "causes": ["Missing or failed safeguards", "Design deficiency"],
 "root_cause_depth": "system",
 "cause_determined": true,
 "operator_error_blamed": false,
 "external_trigger": false,
 "prior_warnings": false,
 "prior_warnings_evidence": "",
 "offsite_impact": true,
 "deaths_text": 0,
 "scenario": "S07",
 "fixes": ["Engineered safeguard", "Procedure / training"],
 "lesson": "One plain sentence, max 30 words, the practical lesson another plant should take.",
 "confidence": "high"}
```

## 1. phase (exactly one)
What the plant or workers were doing when the accident started.
- `Normal operation` - running as intended, steady production.
- `Startup` - starting a unit/equipment, including restart after maintenance or a trip.
- `Shutdown` - planned or emergency shutdown in progress.
- `Maintenance / repair` - maintenance, repair, inspection or modification work (not hot work).
- `Hot work` - welding, cutting, grinding or other spark/flame work was the ignition source or the activity.
- `Cleaning / decontamination` - cleaning, decoking, flushing, purging, decontaminating equipment.
- `Commissioning / first run` - new or modified equipment/process run for the first time, trials.
- `Upset / troubleshooting` - responding to an abnormal condition, blockage, alarm or deviation already under way.
- `Loading / unloading / transfer` - filling/emptying tankers, railcars, ships, drums; pumping between tanks.
- `Storage / idle` - material in storage, unit idle or out of service, warehouse.
- `Unknown` - the report does not say.
Precedence when two apply: Hot work > Commissioning / first run > Startup > Shutdown > Cleaning / decontamination >
Maintenance / repair > Upset / troubleshooting > Loading / unloading / transfer > Storage / idle > Normal operation.

## 2. events (one or more)
`Explosion`, `Fire`, `Toxic release`, `Equipment rupture`, `Runaway / decomposition reaction`, `Flash fire`,
`Dust explosion`, `Spill`, `Asphyxiation`
- `Toxic release`: toxic or corrosive gas, vapour, mist or smoke that exposed or threatened people (including toxic fire smoke that led to sheltering/evacuation).
- `Spill`: liquid or solid released to ground, drains, water or containment, without being mainly a fire/explosion.
- `Equipment rupture`: a vessel, pipe or container burst or split (mechanical or overpressure).
- `Dust explosion`: explosion of combustible dust (use instead of, or with, `Explosion` only when dust).
- If nothing fits (for example a pure gas leak without fire or toxic exposure), use `Spill` for liquids/solids or `Toxic release` for gases that are toxic; for a non-toxic flammable gas leak with no ignition, use `Equipment rupture` only if something burst, else leave events with the closest single tag and set confidence medium.

## 3. hazards (one or more)
`Flammable gas / vapour`, `Flammable liquid`, `Reactive chemicals`, `Toxic or corrosive chemicals`, `Stored pressure`,
`Combustible dust`, `Inert gas (asphyxiant)`, `Molten / hot material`, `Explosives`, `Hazardous to the environment`
- `Reactive chemicals`: substances that react dangerously (runaway, decomposition, incompatible mixing, water-reactive, self-heating, oxidisers reacting).
- `Hazardous to the environment`: substances whose release harmed or threatened water, soil or wildlife (use when environmental harm is a main consequence).
- `Explosives`: explosives, fireworks, ammunition, ammonium nitrate detonations.

## 4. equipment (1-3 items, the equipment where the loss of control started or that failed)
`Piping`, `Storage tank`, `Pressure vessel / drum`, `Reactor`, `Valve`, `Heat exchanger`, `Column / tower`,
`Pump / compressor`, `Hose`, `Relief / vent system`, `Furnace / heater`, `Dust handling equipment`,
`Drum / tote / cylinder`, `Railcar / truck`, `Building / enclosed space`, `Well`, `Other equipment`
- `Piping`: pipes, flanges, fittings, gaskets, small-bore lines, pipelines on site.
- `Storage tank`: atmospheric or low-pressure tanks for liquids.
- `Pressure vessel / drum`: pressurised vessels, separators, knock-out drums, spheres, bullets, accumulators.
- `Heat exchanger`: exchangers, condensers, coolers, reboilers, heating/cooling coils.
- `Furnace / heater`: fired equipment: furnaces, fired heaters, boilers, ovens, kilns, incinerators, flares as burners.
- `Relief / vent system`: relief valves, bursting discs, vent headers, scrubbers, flare headers.
- `Dust handling equipment`: dust collectors, filters for dust, mills, dryers for powders, silos/hoppers for powders, conveyors.
- `Drum / tote / cylinder`: drums, IBCs, gas cylinders, bags, small packages.
- `Railcar / truck`: road tankers, rail tank cars, ships/barges on site.
- `Building / enclosed space`: warehouses, rooms, enclosed areas, confined spaces where the accident developed.
- `Other equipment`: mixers, filters, centrifuges, sewers, pits, electrical equipment, anything else.

## 5. causes (all that the report supports; most reports have 1-5)
- `Missing or failed safeguards`: an engineered protection (interlock, trip, alarm, detector, relief, check valve, containment, bund, fire protection, shutdown system) was missing, bypassed, inadequate or failed when needed.
- `Procedures / training`: procedures missing, unclear, wrong or not followed; people not trained or instructed; operator error with no deeper cause stated also goes here.
- `Hazard not identified`: the hazard or scenario was not identified or underestimated in risk assessment/HAZOP/safety report, or nobody recognised it.
- `Design deficiency`: unsuitable design of plant, equipment, layout, materials, sizing or control logic.
- `Earlier warnings not acted on`: see prior_warnings (tag this cause if and only if prior_warnings is true).
- `Gap in regulation or standards`: the report says rules, codes or standards did not cover the hazard or were inadequate.
- `Equipment integrity / inspection`: inadequate inspection, testing, maintenance or integrity management; mechanical failure of equipment that a maintenance/inspection programme should have prevented.
- `Safety management / culture`: weak safety management, supervision, staffing, oversight, audits, leadership or culture.
- `Emergency planning / response`: emergency plan, alarm, evacuation, firefighting or public warning was inadequate and made consequences worse.
- `Reactive chemistry not understood`: reaction, decomposition or incompatibility hazards not known or not tested.
- `Isolation / line opening / lockout`: equipment not properly isolated, drained, depressurised, purged or locked out before work or opening.
- `Change not managed`: a change in equipment, process, chemicals, staff or procedure without adequate review of its hazards.
- `Contractor management`: contractor selection, briefing, supervision or coordination failure.
- `Siting of people / occupied buildings`: people were located where the hazard could reach them (control rooms, offices, trailers, neighbours too close).
- `Corrosion`: corrosion, erosion, fatigue, cracking or material degradation caused the failure.
- `Hot work control`: hot work near flammables without adequate permit, gas testing, isolation or fire watch.
- `Dust housekeeping`: combustible dust accumulated.
- `Human factors / alarms / HMI`: confusing displays, labels or controls, alarm overload, fatigue, ergonomic traps that made an error likely.
Do not add a cause just because a fix addresses it; tag causes the report states or clearly describes.

## 6. root_cause_depth
- `system`: the report identifies at least one organisational, management, design, hazard-analysis or procedural cause.
- `surface`: the stated cause stops at an equipment failure, an individual's error, or "unknown", with no organisational/design cause.

## 7. cause_determined
`false` if the report says the cause is unknown, not determined, or still under investigation; else `true`.

## 8. operator_error_blamed
`true` if the report presents an individual's mistake, negligence or violation as THE main cause (for example "operator error", "the worker did not follow instructions") without explaining why the system allowed it. Otherwise `false`.

## 9. external_trigger
`true` if a natural event (flood, storm, lightning, heat, frost, earthquake), utility failure (power, steam, cooling water, nitrogen) or third-party action (arson, sabotage, theft, outside vehicle) started the accident.

## 10. prior_warnings and prior_warnings_evidence
`true` only if the report describes earlier incidents, near misses, leaks, alarms, complaints or known problems at the same site, company or equipment BEFORE this accident that were not acted on, or not acted on well enough. Similar accidents at other companies do not count. If true, `prior_warnings_evidence` is a short quote (max 25 words) from the text; else "".

## 11. offsite_impact
`true` if consequences reached beyond the site boundary: people off site harmed or told to shelter/evacuate, off-site property damaged, off-site water/soil/air pollution reported as damage, roads/rail/waterways closed, or the public affected. Odour alone, with no measures and no harm, is `false`.

## 12. deaths_text
Total people killed (on and off site) as stated in the text, as an integer. 0 if the text says nobody died or describes only injuries/damage. null only if the text is truly silent about people.

## 13. scenario (exactly one: the accident pattern that best describes how it STARTED)
- `S01` Hot work ignites flammable vapour, liquid or dust.
- `S02` Runaway or decomposition reaction (reactor, dryer, storage of self-reactive or unstable material).
- `S03` Incompatible chemicals mixed (wrong delivery, wrong tank, wrong line, contamination).
- `S04` Leak from corroded, worn, cracked or failed equipment during normal running (integrity failure).
- `S05` Work on equipment that was not isolated, drained, depressurised or purged (line opening, lockout failure).
- `S06` Overfill or overpressure of a tank/vessel (level, pressure or temperature control or relief failed).
- `S07` Loss of control during startup, shutdown or an upset.
- `S08` Combustible dust explosion or fire.
- `S09` Fire in a warehouse or in stored goods, waste or packaged chemicals.
- `S10` Release during loading, unloading or transfer (hose, coupling, tanker, ship, transfer line, wrong valve).
- `S11` Explosion or fire in fired equipment (furnace, boiler, heater, oven, kiln, incinerator).
- `S12` Toxic or oxygen-poor atmosphere in a confined or enclosed space (tank entry, pits, sewers, inert gas).
- `S13` Triggered by a natural event or utility failure (flood, lightning, frost, power or cooling loss).
- `S14` Explosives, fireworks, ammonium nitrate or other energetic material.
- `S15` Other or unclear.
Pick the most specific one. Examples: hot work on a tank = S01 (not S05). A reactor runaway during startup = S02.
A tanker hose failure = S10. A corroded pipe leak that ignites = S04.

## 14. fixes (all measures or lessons stated in lessons_text, also measures mentioned in causes/consequences)
- `Inherent safety` - remove or reduce the hazard itself: eliminate or substitute a substance, reduce inventory, milder conditions, move the hazard away from people.
- `Engineered safeguard` - physical or automatic change: new/changed interlocks, trips, hardware alarms, detectors, relief, containment, bunds, fire protection, redesigned or upgraded equipment or materials.
- `Procedure / training` - new or revised procedures, instructions, permits, checklists, training, briefings, reminders, signs, labels.
- `Inspection / maintenance programme` - new or improved inspection, testing or maintenance schedules and methods.
- `Management system` - hazard analysis/risk assessment review, management of change, audits, supervision, staffing, contractor management, culture, learning from incidents.
- `Emergency preparedness` - emergency plans, response equipment, drills, public warning, firefighting arrangements.
- `Regulation / standards / guidance` - changes to or calls on rules, codes, standards or industry guidance.
- `Repair only` - damaged equipment repaired or replaced like-for-like, with no improvement stated.
- `None stated` - no measure or lesson given (use alone).

## 15. lesson and what_happened
Plain English, no jargon, max 30 words each, written by you (do not copy long passages). `lesson` is the practical
lesson for other plants. `what_happened` is one sentence: what happened and the result (deaths/injuries/damage).

## 16. confidence
`high` if the text is clear; `medium` if some tags are judgement calls; `low` if the text is very thin or unclear.
---

## Detail tags (added 27 November 2026)

For four European scenarios (S04 leaks, S05 line openings, S06 overfills, S01 hot work; 233 reports), a second AI pass recorded where and how it went wrong. One reader per report; each tag is backed by a quote from the report (checked by script). Columns in the dataset: leak_failure_point, leak_mechanism, line_opening_what_opened, line_opening_isolation_gap, overfill_barriers_failed, hot_work_target, hot_work_fuel, hot_work_gas_test, contractor_doing_work, detail_evidence, detail_confidence. Many eMARS reports are short, so about two thirds of these tags are marked low confidence.

## S04 only: `failure_point` (one)
- "Pipe wall" (straight pipe or bend; hole, crack or rupture in the pipe itself)
- "Flange or gasket" (flanged joint, gasket, bolting)
- "Weld" (weld or weld seam on pipe, tank or vessel)
- "Small-bore connection" (drain, vent, sample point, instrument or impulse line, nipple, small branch)
- "Threaded or screwed joint"
- "Valve" (body, stem, packing, seat, bonnet)
- "Pump or compressor" (seal, casing)
- "Hose, coupling or loading arm"
- "Tank shell, roof or bottom"
- "Vessel, column or reactor shell or nozzle"
- "Heat exchanger" (tubes, tube sheet, shell)
- "Expansion joint or bellows"
- "Other"
- "Not stated"

## S04 only: `mechanism` (one, the main one)
- "Internal corrosion"
- "External corrosion" (including corrosion under insulation)
- "Corrosion, type not stated"
- "Erosion"
- "Fatigue or vibration"
- "Cracking" (stress corrosion cracking, brittle fracture, other cracking not called fatigue)
- "Seal or gasket failure / wear"
- "Wrong material or part"
- "Poor assembly or installation" (wrong bolting/torque, misaligned, fitting not tightened, wrong installation)
- "Overpressure or thermal stress"
- "Mechanical impact"
- "Ageing or wear, not specified"
- "Not stated"

## S05 only: `opened` (one: what was opened or worked on when the release came)
- "Pipe or flange" (line break, blind/spade removal, cutting into a line)
- "Valve" (valve removed, dismantled, or opened for work)
- "Filter, strainer or sight glass"
- "Pump or compressor"
- "Vessel, tank or reactor" (manway, hatch, entry, nozzle)
- "Hose or coupling"
- "Other"
- "Not stated"

## S05 only: `isolation_gap` (one, the main one)
- "Not isolated at all"
- "Single valve leaked or was opened" (isolation relied on one valve that passed, was opened, or was not locked)
- "Wrong equipment opened" (wrong line, wrong valve, wrong unit)
- "Not drained, depressurised or purged"
- "Isolation removed early or by someone else"
- "Other"
- "Not stated"

## S06 only: `overfill_barriers` (list, all that the text names as failing or missing; at least one)
- "Level or pressure reading wrong or failed"
- "High alarm failed or absent"
- "Alarm ignored or not noticed"
- "No independent automatic shutdown"
- "Relief or overflow inadequate"
- "Wrong tank or route"
- "Transfer not monitored"
- "Not stated"

## S01 only
- `hotwork_target` (one): "Storage tank" (on, inside or next to a tank), "Piping", "Vessel or drum", "Building or area",
  "Other", "Not stated"
- `hotwork_fuel` (one): "Vapour inside the equipment worked on", "Vapour from nearby equipment, drain or sewer",
  "Release during the work", "Other", "Not stated"
- `gas_test` (one): "Not done", "Done but missed the hazard", "Done and adequate", "Not stated"
