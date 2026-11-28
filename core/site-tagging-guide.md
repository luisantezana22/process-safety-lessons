# Site report tagging guide

How to tag a site's own near-miss, incident and observation reports so they can be compared one-to-one
with the 1,376 accidents in `data/accidents.csv`. Whoever does the tagging (you, or a sub-agent you start) reads this whole file first.

Contents: 1. Principles · 2. Output format · 3. Process safety classification (API RP 754 / IOGP 456) · 3b. Barriers ·
4. Accident-side fields · 5. Detail tags · 6. Evidence quotes · 7. Hard cases · 8. Worked examples

## 1. Principles (why the rules are strict)

These tags feed a safety report. A "low severity" tag that should have been higher can hide the one
near miss that matters. An invented detail can send people to fix the wrong thing. So:

- **Tag only what the text says.** If the report doesn't say, use `Not stated`, `Cannot tell` or
  `Other or unclear`, and explain in `notes`. A blank is honest; a guess is not.
- **Don't under-call severity, and don't inflate it.** Use the calibration table in section 3. When
  the text supports two neighbouring classes equally, pick the higher one and say why in `notes`.
  "Torn" means the text really supports both. It doesn't mean you can imagine a worse story.
- **Every key tag has a quote.** The validator checks each quote word-for-word against the report.
  If you can't quote it, you can't tag it. (`Not stated` values need no quote.)
- **The site's own codes are hints, not answers.** Copy the site's own severity or category code into
  `site_code`. The narrative decides the tags. Where they disagree, say so in `notes`.
- **Any language.** Tag with the English vocabulary below. Quote evidence in the original language,
  exactly as written.

## 2. Output format

Start from the template: `python scripts/psl.py skeleton <workdir>/records.jsonl --out <workdir>/tags.jsonl`.
It writes one complete line per record with every key and skips duplicates. Fill in the values and
keep every key. Writing the file with a small Python script is fine and less error-prone than hand-editing JSON.

Report text: *"Unit: Tank farm 2 / Equipment: P-101B / Description: After restart following maintenance the mechanical seal on
P-101B started dripping hexane. Seal faces were worn. Pump isolated and spare started. / Severity (site): Low"*

```json
{"id": "NM-24-031", "date": "2024-03-14", "asset": "P-101B", "area": "Tank farm 2",
 "summary": "Pump seal on P-101B leaked hexane during restart after maintenance; leak stopped by isolating the pump.",
 "site_code": "Low",
 "record_type": "Process safety event", "pse_tier": "Tier 3 - LOPC below threshold", "loss_of_containment": "Yes",
 "potential_severity": "Serious (lost-time injury, significant fire or release)",
 "phase": "Startup", "scenario": "Leak from corroded or failed equipment",
 "equipment": ["Pump / compressor"], "hazards": ["Flammable liquid"], "potential_events": ["Fire"],
 "causes": ["Equipment integrity / inspection"],
 "detail": {"leak_failure_point": "Pump or compressor", "leak_mechanism": "Seal or gasket failure / wear"},
 "keywords": ["hexane"], "repeat_mentioned": false,
 "evidence": {"scenario": "mechanical seal on P-101B started dripping hexane",
              "loss_of_containment": "started dripping hexane",
              "leak_failure_point": "mechanical seal", "leak_mechanism": "Seal faces were worn"},
 "barriers": [{"barrier": "Maintenance quality (right parts, assembly)", "status": "failed", "evidence": "Seal faces were worn"},
              {"barrier": "Emergency isolation / shutdown", "status": "held", "evidence": "Pump isolated and spare started"}],
 "stopped_by": "Emergency isolation / shutdown", "stopped_by_design": "Yes - a planned barrier stopped it",
 "confidence": "medium", "notes": ""}
```

| Key | Rule |
|---|---|
| `date` | Prefilled by `skeleton` (as YYYY-MM-DD where it could be read). Correct it if the text gives a different event date. |
| `asset` | The equipment tag or name exactly as in the text (`P-101B`, `TK-12`). Leave it `""` if none is given. Used to find repeat reports, so write it the same way each time (upper case, no spaces around dashes). |
| `area` | Unit, area or building if stated, else `""`. A logbook header such as `[Shift log - Unit 400]` counts. |
| `summary` | One plain sentence, max 25 words: what happened and what stopped it. Your words. |
| `site_code` | The site's own severity or category value, copied as written (`Low`, `Moyenne`, `High`), else `""`. |
| `record_type`, `pse_tier`, `loss_of_containment`, `potential_severity` | See section 3. |
| `phase`, `scenario`, `equipment`, `hazards`, `potential_events`, `causes` | See section 4. |
| `detail` | Only for four scenarios (section 5). `{}` otherwise. |
| `keywords` | Chemical names and specific items the report mentions (`chlorine`, `hexane`, `scaffold`), **in English** (translate if needed: the accident data is in English). Used only to find precedents. Never add a chemical the report doesn't mention. |
| `repeat_mentioned` | `true` only if the report itself says this happened before ("third time this month", "known issue"). Quote it as `evidence.repeat_mentioned`. |
| `evidence` | Quotes; see section 6. |
| `confidence` | How sure you are **of the tags**, not how serious the event is. `high`: text is clear. `medium`: some judgement calls. `low`: thin or vague text. Reports under 8 words are always `low`. A clear occupational report (a slip) can be `high`. |
| `barriers`, `stopped_by`, `stopped_by_design` | See section 3b. |
| `notes` | Short reason for every judgement call: severity choice, tier choice, disagreement with `site_code`, assumptions. |

## 3. Process safety classification

References: **API RP 754** (3rd ed., 2021) and **IOGP Report 456** (same tier model), and the CCPS
definitions of process safety events. Injury cases may also be classed under OSHA 29 CFR 1904 or
ISO 45001. Those classes stay in the site's own system; this tool doesn't reclassify injuries.

### record_type (one)
| Value | Meaning |
|---|---|
| `Near miss` | An unplanned event that could have caused harm or loss but didn't. |
| `Unsafe condition / observation` | A condition or behaviour seen before any event: a weeping flange, an open drain, a dust layer, a bypassed alarm. |
| `Process safety event` | An actual loss of containment or demand on a safety system, with or without harm. |
| `Injury / illness` | Someone was hurt. Use this even if a release was involved, and set the tier separately. |
| `Environmental release` | A release whose main consequence is environmental. |
| `Equipment damage` | Damage with no release and no injury. |
| `Other / unclear` | None of the above fits. |

Decision rule (API RP 754 counts every loss of containment as a process safety event):
1. Someone was hurt → `Injury / illness`.
2. Otherwise, `loss_of_containment` is `Yes`, or a safety system was called on, or a safe operating limit was
   exceeded → `Process safety event`. If the main harm was environmental, use `Environmental release` instead.
3. Otherwise, something happened that could have caused harm → `Near miss`.
4. Otherwise, a condition or behaviour was found → `Unsafe condition / observation`.

The validator rejects a loss of containment tagged `Near miss` or `Unsafe condition / observation`. A record's own
prefix (NM-, OBS-, INJ-) is the site's label. Copy it into `notes` if it disagrees.

### loss_of_containment (one)
`Yes` when a **hazardous material** left its primary containment (pipe, vessel, tank, hose, drum), however
small, drips and weeps included. Hazardous means flammable, toxic, corrosive, reactive, an asphyxiant
in an enclosed space, or hot enough to burn.

These are **not** a loss of containment:
- a relief valve or bursting disc discharging into a system designed to receive it (scrubber, flare,
  closed drain), which is `Tier 3 - demand on safety system`;
- plain steam, water, air or nitrogen released into open air with no injury (say so in `notes`);
- dust that has built up on surfaces (housekeeping), which is an unsafe condition.

Use `No` when the text shows nothing escaped, and `Not stated` otherwise.

### pse_tier (one)
| Value | Use when |
|---|---|
| `Tier 1/2 candidate - verify` | Loss of containment **and** any of: fire or explosion; anyone injured or sent for treatment; shelter-in-place, evacuation or off-site impact; a relief device discharged to atmosphere or to an unsafe place; a quantity stated or implied to be large ("tonnes", "cloud", "pool spread across the bund", "flowed to the drain"); or the material is **highly toxic** (chlorine, H2S, HF, ammonia, phosgene, hydrogen cyanide, ethylene oxide, acrolein and similar) and **either** no size is given **or** a person was exposed (personal or fixed detector alarmed, odour noticed by people nearby, someone withdrew or was evacuated). Tier 1 vs 2 depends on API RP 754 threshold quantities that reports rarely give, so this tool never confirms a tier: a person checks. |
| `Tier 3 - LOPC below threshold` | A loss of containment the text shows is small (drip, weep, "petit suintement", "about 2 litres") and none of the triggers above apply. A highly toxic weep found on an inspection round with nobody exposed is Tier 3. Say in `notes` that the size should be confirmed. |
| `Tier 3 - demand on safety system` | A safety instrumented function, interlock, relief device (discharging to a designed system) or rupture disc was called on. |
| `Tier 3 - safe operating limit excursion` | Pressure, temperature, level or composition went beyond a safe operating limit, with no release. |
| `Tier 3 - inspection or test out of tolerance` | An inspection or proof test found something out of tolerance: thickness below minimum, a failed trip test, a relief valve that would not lift, and so on. |
| `Tier 4 - operating discipline / management system` | A permit, isolation, procedure, training, change-management, housekeeping or inspection-programme failure, with no release and no demand. Examples: a hot work permit without a gas test, found before work started; a dust layer on beams. |
| `Not a process safety event` | Purely occupational (slip, manual handling, a vehicle in the car park), or a non-hazardous release (plain steam, water) with no injury. |
| `Cannot tell` | Not enough text to decide. |

A loss of containment (`Yes`) is never Tier 4 or `Not a process safety event`. The validator rejects that combination.

### potential_severity (one): calibration
This is the worst **credible** outcome if one more barrier had failed, judged from the material, the
amount and where people were. It is not the worst imaginable outcome, and not what actually happened.

| Value | Typical anchors |
|---|---|
| `Catastrophic (multiple fatalities or major off-site impact)` | Large inventory of flammable or toxic material that could reach many people or beyond the fence: tank or vessel explosion potential, a toxic cloud from a large source, incompatible bulk chemicals mixing in a storage tank. |
| `Major (single fatality or permanent disability)` | A person close to a toxic or flammable release, an oxygen-poor or toxic atmosphere at entry, hot work in a flammable atmosphere, opening a live line of toxic material. |
| `Serious (lost-time injury, significant fire or release)` | A small flammable leak near ignition sources, a chemical splash risk, a burn risk, an overfill of a non-toxic liquid. |
| `Minor` | Small release of a low-hazard material, or an occupational event with minor injury potential (a slip on stairs). |
| `Cannot tell` | The material or situation is not stated (e.g. "leak at pump", "flange weeping" with no fluid named). |

If **neither** the material **nor** the situation tells you the potential, use `Cannot tell` and note it. Don't assume the
worst fluid. Some situations set the potential whatever the material: a reactor relief lift during a batch, an
oxygen-poor atmosphere at entry, hot work in a flammable atmosphere. Tag those from the situation. The report
ranks `Cannot tell` alongside `Serious`, so these reports aren't buried.

## 3b. Barriers: what held, what failed, what stopped it

This is the most important part of the tagging. A near miss is an accident in which at least one barrier held.
Professionals don't ask what category an event belongs to. They ask which barriers failed, which one held, and
whether the one that held was a planned barrier or luck. The report then lines each failed barrier up against the
accidents in which that same barrier failed.

`barriers` is a list. Each item is `{"barrier": <type>, "status": <status>, "evidence": <quote>}`.
Tag only barriers the text mentions or clearly describes. A typical near miss has 2-4.

**Statuses**
- `held`: it worked and stopped or limited the event.
- `failed`: it was there and called on, but it did not work (an alarm that sounded and was ignored is the alarm and operator response failing).
- `missing`: it was needed and did not exist (no gas test on the permit, no high-level trip).
- `bypassed or degraded`: it existed but was known to be impaired, defeated or out of date (gauge reading 6% low, interlock bypassed, procedure not updated).

**Barrier types** (`python scripts/psl.py vocab` prints the list)

Prevention (stop the loss of control):
- `Inherent safety / design`: materials, layout or inventory that remove or reduce the hazard.
- `Process control and operating limits`: control loops, instruments and limits that keep the process normal.
- `Alarm and operator response`: an alarm sounds and someone acts in time.
- `Safety instrumented function / interlock / trip`: an automatic shutdown independent of control.
- `Pressure relief / overflow protection`
- `Inspection and testing (mechanical integrity)`
- `Maintenance quality (right parts, assembly)`
- `Isolation and energy control`: lockout, double block and bleed, blinds, draining, depressurising, purging.
- `Equipment and line identification`: tags, labels, checking the item at the job site.
- `Permit to work`
- `Atmosphere / gas testing`
- `Hot work precautions`: fire watch, covering drains, removing combustibles.
- `Operating procedure / checklist`
- `Competence, supervision and staffing`
- `Management of change`
- `Hazard identification and risk assessment`: HAZOP, reactivity testing, risk assessment.
- `Material receipt and compatibility control`: sampling, paperwork checks, keyed couplings at delivery.
- `Housekeeping (dust, spills, combustibles)`
- `Contractor control`
- `Follow-up of earlier warnings`: acting on earlier leaks, near misses and known defects.

Mitigation (limit the harm once control is lost):
`Leak / gas detection` · `Emergency isolation / shutdown` · `Containment (bund, drains, secondary)` ·
`Fire and explosion protection` · `Personal protective equipment` · `Emergency response and rescue` · `Siting and separation of people`

Special: `Chance / unplanned human detection` (always `held`). Use it when what stopped the event was not a designed
barrier: a driver who happened to read a label, a passer-by who smelled gas, an operator who looked up at the right moment.

**`stopped_by`**: the barrier (one you tagged `held`) that stopped the event, or `Not stated`.

**`stopped_by_design`** (one):
- `Yes - a planned barrier stopped it`: an alarm, trip, permit check, gas test or inspection worked as designed.
- `No - chance or an unplanned human action`: nothing designed stopped it. The report ranks these near the top: next time, the luck may not be there.
- `Not stopped - harm occurred`
- `Not stated`

Rules:
- A routine human check that the system relies on (a permit issuer's gas test, a supervisor's pre-entry check) is a planned barrier.
  A person who noticed something by chance, outside any check, is `Chance / unplanned human detection`.
- If the report says "this happened before" and nothing was done, tag `Follow-up of earlier warnings` as `failed`.
- Quote each barrier from the report, exactly as written. If you can't quote it, don't tag it.

Example (NM-24-008): `{"barrier": "Material receipt and compatibility control", "status": "missing", "evidence": "Road tanker with sodium hypochlorite was connected to the line for the hydrochloric acid tank"}`,
`{"barrier": "Chance / unplanned human detection", "status": "held", "evidence": "Driver noticed the label before opening the valve"}`;
`stopped_by: "Chance / unplanned human detection"`, `stopped_by_design: "No - chance or an unplanned human action"`.

## 4. Accident-side fields (same lists as the accident data)

Definitions are in `references/accident-tagging-rules.md`: the exact rules used to tag the eMARS and CSB
accidents. Read its sections 1 (phase), 2 (events), 3 (hazards), 4 (equipment), 5 (causes) and 13 (scenario). Use the **label** strings below, not the S-codes:

| Code in accident rules | Label to use in `scenario` |
|---|---|
| S01 | `Hot work ignites flammables` |
| S02 | `Runaway or decomposition reaction` |
| S03 | `Incompatible chemicals mixed` |
| S04 | `Leak from corroded or failed equipment` |
| S05 | `Opening equipment not isolated` |
| S06 | `Overfill or overpressure` |
| S07 | `Loss of control at startup, shutdown or upset` |
| S08 | `Combustible dust explosion` |
| S09 | `Warehouse or storage fire` |
| S10 | `Release during loading or transfer` |
| S11 | `Fired equipment explosion` |
| S12 | `Toxic or oxygen-poor confined space` |
| S13 | `Natural event or utility failure` |
| S14 | `Explosives or ammonium nitrate` |
| S15 | `Other or unclear` |

Rules specific to near misses:
- **`scenario`** is the accident pattern the event **was heading towards**, or started as. A hot work
  permit issued without a gas test on a tank is `Hot work ignites flammables`, even though nothing
  ignited. A dust layer on a mill is `Combustible dust explosion`. Opening a sample or drain valve on a
  live line, so that material sprays out, is `Opening equipment not isolated` if the opening released the
  material. Purely occupational reports are `Other or unclear`.
- `Leak from corroded or failed equipment` applies in any phase when the leak came from equipment that failed
  (a seal, a gasket, a corroded pipe). The accident rules say "during normal running" only to separate it from line
  openings (equipment opened on purpose), which are `Opening equipment not isolated`.
- Plain steam, water or air leaks with no hazardous material and no injury: `scenario: Other or unclear`,
  `pse_tier: Not a process safety event`.
- **`potential_events`** is what could have followed (from the `events` list in the accident rules). Use `[]` if unclear.
- **`causes`** holds only causes the report states or clearly describes. Tag `Earlier warnings not acted on`
  only when the report says earlier events were not fixed. "Third time" alone supports `repeat_mentioned`,
  not this cause. Use `[]` if none.
- **`phase`** follows the precedence in the accident rules (Hot work > Commissioning > Startup > ...).
- **`equipment`** lists 1-3 items where the loss of control started. A report about a person only uses `["Other equipment"]`.

## 5. Detail tags (only for these four scenarios)

Use `Not stated` freely; it needs no quote. Every other value needs a quote.

**Leak from corroded or failed equipment**
- `leak_failure_point`: Pipe wall · Flange or gasket · Weld · Small-bore connection (drain, vent, sample point, instrument line) · Threaded or screwed joint · Valve (body, stem, packing, seat) · Pump or compressor (seal, casing) · Hose, coupling or loading arm · Tank shell, roof or bottom · Vessel, column or reactor shell or nozzle · Heat exchanger · Expansion joint or bellows · Other · Not stated
- `leak_mechanism`: Internal corrosion · External corrosion · Corrosion, type not stated · Erosion · Fatigue or vibration · Cracking · Seal or gasket failure / wear · Wrong material or part · Poor assembly or installation · Overpressure or thermal stress · Mechanical impact · Ageing or wear, not specified · Not stated

**Opening equipment not isolated**
- `line_opening_what_opened`: Pipe or flange · Valve · Filter, strainer or sight glass · Pump or compressor · Vessel, tank or reactor · Hose or coupling · Other · Not stated
- `line_opening_isolation_gap`: Not isolated at all · Single valve leaked or was opened · Wrong equipment opened · Not drained, depressurised or purged · Isolation removed early or by someone else · Other · Not stated

**Overfill or overpressure**
- `overfill_barriers_failed` (a list of every barrier the text names as failing): Level or pressure reading wrong or failed · High alarm failed or absent · Alarm ignored or not noticed · No independent automatic shutdown · Relief or overflow inadequate · Wrong tank or route · Transfer not monitored · Not stated

**Hot work ignites flammables**
- `hot_work_target`: Storage tank · Piping · Vessel or drum · Building or area · Other · Not stated
- `hot_work_fuel`: Vapour inside the equipment worked on · Vapour from nearby equipment, drain or sewer · Release during the work · Other · Not stated
- `hot_work_gas_test`: Not done · Done but missed the hazard · Done and adequate · Not stated

(`python scripts/psl.py vocab` prints all allowed values.)

## 6. Evidence quotes

**Required quotes:**
- `evidence.scenario` (except for `Other or unclear`);
- one per detail key whose value isn't `Not stated`;
- `evidence.loss_of_containment` when the tier is `Tier 1/2 candidate` or `Tier 3 - LOPC`;
- `evidence.repeat_mentioned` when that is `true`.

**How to quote:**
- Copy the words exactly: same spelling, same language, no "..." inside. Keep it to about 25 words.
  Differences in whitespace and in curly vs straight quotes are allowed; anything else fails.
- In table exports the text looks like `Description: ...` lines. Quote only the value, not the column name.

## 7. Hard cases

| Situation | Do this |
|---|---|
| One-line report ("leak at pump") | Tag what you can: `confidence: low`, `potential_severity: Cannot tell`. If a leak is stated but its size isn't, use `pse_tier: Cannot tell`. Say in `notes` what to ask the reporter (which pump? which fluid?). |
| Two events in one report | Tag the one that came closest to harm and mention the other in `notes`. |
| Site code says "Low", text describes a flammable cloud | Tag from the text (`Tier 1/2 candidate - verify`), copy `Low` into `site_code`, and note the disagreement. |
| Behaviour observation ("worker not wearing gloves") | `record_type: Unsafe condition / observation`, `pse_tier: Not a process safety event` (unless hazardous material handling is involved), `scenario: Other or unclear`. |
| Permit or isolation failure found before work started | `Tier 4 - operating discipline / management system`. The scenario is what it would have led to. |
| Chemical named only by trade name | Put the trade name in `keywords`. Don't guess the hazard class beyond what the text supports. |
| Hot work near an open drain or sewer with vapour | `scenario: Hot work ignites flammables`, `hot_work_target: Other` (or `Building or area`), `hot_work_fuel: Vapour from nearby equipment, drain or sewer`. `loss_of_containment: Not stated` unless the text names the source. |
| Opening a sample or drain valve on a live line, and material sprays out | `Opening equipment not isolated`, `line_opening_what_opened: Valve`, `line_opening_isolation_gap: Other`. Say in `notes` that it was a deliberate opening without a closed sampling system. |
| Duplicate of another record (`duplicate_of` in records.jsonl) | Don't tag it. `skeleton` and `batches` already skip it. |

## 8. Worked examples

**A. Short export row**

Input: `Title: Weeping flange 6" HC line | Area: Unit 200 | Description: Found flange weeping on 6-PL-2034 near E-201, bolts retorqued.`

| Tag | Value | Why |
|---|---|---|
| `record_type` | `Process safety event` | any loss of containment |
| `loss_of_containment` | `Yes` | |
| `pse_tier` | `Tier 3 - LOPC below threshold` | weep = small, no trigger |
| `scenario` | `Leak from corroded or failed equipment` | |
| `equipment` | `["Piping"]` | |
| `hazards` | `["Flammable liquid"]` | "HC" = hydrocarbon in the title |
| `detail` | `{"leak_failure_point": "Flange or gasket", "leak_mechanism": "Not stated"}` | |
| `evidence` | `{"scenario": "Found flange weeping on 6-PL-2034", "loss_of_containment": "flange weeping", "leak_failure_point": "flange weeping"}` | |
| `potential_severity` | `Serious (...)` | small hydrocarbon leak that could ignite |
| `confidence` | `medium` | |

Without "HC" in the text, `hazards` would be `[]` and `potential_severity` would be `Cannot tell`.

**B. Spanish narrative**

Input: `Al abrir el filtro F-3 para limpieza salió amoníaco; la válvula de aislamiento estaba pasando. El operador se retiró sin lesiones.`

| Tag | Value | Why |
|---|---|---|
| `record_type` | `Process safety event` | ammonia came out |
| `loss_of_containment` | `Yes` | |
| `pse_tier` | `Tier 1/2 candidate - verify` | ammonia, no size given, a person was exposed |
| `phase` | `Cleaning / decontamination` | |
| `scenario` | `Opening equipment not isolated` | |
| `equipment` | `["Other equipment", "Valve"]` | |
| `detail` | `{"line_opening_what_opened": "Filter, strainer or sight glass", "line_opening_isolation_gap": "Single valve leaked or was opened"}` | |
| `evidence` | `{"scenario": "Al abrir el filtro F-3 para limpieza salió amoníaco", "loss_of_containment": "salió amoníaco", "line_opening_what_opened": "Al abrir el filtro F-3", "line_opening_isolation_gap": "la válvula de aislamiento estaba pasando"}` | quotes stay in Spanish |
| `potential_severity` | `Major (single fatality or permanent disability)` | a person close to a toxic release |
| `keywords` | `["ammonia"]` | translated into English |
| `confidence` | `high` | |
