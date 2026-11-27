# Checks library

Starting points for the "Before you start" checks in a job briefing, grouped by accident scenario and
by job phase. Each one comes from a recurring failure in the EU/US accident data. Pick the ones
that fit the job, reword them for the actual equipment and chemical, and **cite the data for each one**:
either case IDs from `psl.py match` that show the failure, or a number from `psl.py profile` (with its
count). A check you cannot cite does not go in the briefing. Put it under "Limits" as general good
practice instead.

Phrase each check as a question someone can answer yes or no at the job site. "Who has proven X?"
works better than "Ensure X". The point is to find a gap before the work starts.

## Opening equipment not isolated (line breaks, filter changes, pump/valve removal)
Profile fields to cite: `line_opening_isolation_gap`, `Europe.with_deaths`, `USA.with_deaths`.
- Who has proven the line is isolated, drained and depressurised, and how (pressure gauge at zero, drain opened and checked, gas test)? Isolation that someone else assumed is the most common gap.
- Does isolation rely on a single valve? If so, can it be a double block and bleed, or a blind/spade? (In the EU detail data, "single valve leaked or was opened" is the most common isolation gap.)
- Is the right item being opened? Has the line/equipment tag been checked against the permit at the job site? (Wrong equipment opened shows up repeatedly.)
- Are the isolations locked and tagged, and can only the permit holder remove them? (Isolation removed early or by someone else.)
- Could trapped pressure or liquid remain (low points, check valves, dead legs, blocked drains)? Is the first break made slowly, away from the body, with the right PPE?

## Hot work ignites flammables (welding, cutting, grinding)
Profile fields to cite: `hot_work_target`, `hot_work_fuel`. (`hot_work_gas_test` is "Not stated" in most reports. Don't cite it as evidence that gas tests were or weren't done.)
- Has the gas test been done **inside** the equipment being worked on, as well as around it? (In the EU detail data, the vapour was most often inside the equipment worked on.)
- Have tank vents, nearby drains, sewers and connected lines been tested and covered? Is there continuous gas monitoring during the work?
- If the work is on or next to a storage tank: is the tank emptied, cleaned, isolated and gas-free, not just "empty"? (Cite the `hot_work_target` count, e.g. "11 of 20".)
- If the tank is **in service**: has a cold method or deferring the work until the tank is gas-free been considered and ruled out in writing? Are receipts and dispatches on it and on nearby tanks stopped, and are connected vent lines isolated?
- Is the plate at the work point checked for thickness and holes, so heat cannot reach the vapour space?
- Is there a fire watch for the job and after it, and a check that nothing nearby can release during the work?
- Can the job be done cold (bolting, cold cutting) instead?

## Leak from corroded or failed equipment (inspection, plant walks, running equipment)
Profile fields to cite: `leak_failure_point`, `leak_mechanism`.
- Are flanges, valve packings, pump seals and small-bore connections (drains, vents, instrument lines) included in inspections, not only wall thickness? (Cite the `leak_failure_point` counts from the profile: these points together are a large share of EU leaks.)
- Which old or insulated lines has nobody inspected in five years (corrosion under insulation)?
- Are small leaks and weeps recorded and followed up, or just retightened?
- Is there gas/leak detection where a release would reach people or ignition sources?

## Overfill or overpressure (transfers, filling, batch charging)
Profile fields to cite: `overfill_barriers_failed`.
- Has the receiving tank's free space been checked against the transfer volume before starting?
- Is the level reading proven to work (recent check against a dip or second gauge)? Is the high alarm independent of that same gauge?
- Is there an independent automatic shutdown (high-high trip), or does it all rest on someone watching?
- Is the route checked: right tank, right valves, nothing else lined up? Is someone monitoring the whole transfer?
- Where does an overflow or relief discharge go, and is that place safe?

## Release during loading or transfer (tankers, railcars, ships, hoses)
- Has the delivered product been checked against the paperwork and the receiving tank **before** connecting (sample, label, tank ID)? Wrong-tank unloading causes incompatible mixing.
- Are hoses and couplings inspected, rated for the product and in date? Is the vehicle secured against drive-away?
- Is there an emergency shutoff the driver and operator can reach, and do both know who presses it?

## Incompatible chemicals mixed
- Has the compatibility of everything that will be in the vessel, line or drain been checked (including residues, cleaning agents and water)?
- Are connection points labelled or keyed so the wrong product cannot be connected?

## Runaway or decomposition reaction
- Are the charge order, dosing rate and temperature limits written down for this batch, and is cooling proven to be working before charging?
- Has anything changed (raw material supplier, concentration, batch size, equipment) since the last safe batch? Was the change reviewed?
- What happens if agitation or cooling fails mid-batch, and does the relief system cover that case?

## Loss of control at startup, shutdown or upset
- Has a pre-startup check confirmed the line-up, closed drains/vents, removed blinds and restored all trips and alarms that were bypassed?
- Is the startup procedure current for this unit as it is now (after changes)?
- Is there enough experienced staff for the transient, and does everyone know their stop criteria?

## Toxic or oxygen-poor confined space (tank entry, pits, sewers, inerted equipment)
Profile fields to cite: `Europe.with_deaths`, `USA.with_deaths`, `top_root_causes`. There are only a few cases and no
detail tags, so lean on precedents. Leave out `--phase` and `--equipment`, which shrink n below 5.
- Is the atmosphere tested before entry and monitored continuously (O2, flammables, toxics)?
- Are all lines into the space isolated, including nitrogen and steam?
- Is there a standby person and a rescue plan that does not involve someone entering without breathing apparatus?

## Combustible dust
- Has dust been cleaned from ledges, beams and equipment surfaces before the work? Is there an ignition source in the job?
- Are dust collectors and ducts isolated or protected from the job?

## Fired equipment (furnaces, heaters, boilers)
- Has the firebox been purged and gas-tested before relighting? Are burner and fuel-gas valves proven tight?
- Are flame-failure and fuel shutoff trips working and not bypassed?

## By material (add when the chemical is known; find a precedent with a chemical-only `match`)
- **Chlorine and other oxidising toxic gases**: no heat on or near the line (chlorine reacts with hot steel); never clear lines with plant air; gasket and bolting to the line specification for that service.
- **Ammonia, H2S, HF and other toxic gases**: respiratory protection for the whole break, escape route upwind, nobody enters a cloud for a rescue without breathing apparatus.
- **Flammable liquids and gases**: ignition sources within reach of a release, and where a release would drain or drift.

## By job phase (add to the scenario checks)
- **Cleaning / decontamination**: Is cleaning permitted like maintenance, with isolation and an atmosphere test? (Cleaning jobs are often treated as routine.)
- **Commissioning / first run**: Has the hazard review covered first-run conditions (contaminants, water, air in lines, untested instruments)?
- **Maintenance by contractors**: Has the contractor been briefed on the process hazards, not only on the task? Who from the site checks their isolation?
- **Any job**: Which near misses and small leaks on this equipment are still open? (Earlier warnings not acted on: 41 of 122 CSB investigations, 56 of 645 EU accidents.)
- **Any job with a serious hazard**: Could the hazard be removed (less inventory, a safer chemical, a cold method) instead of adding a procedure?

## Stop conditions (pick those that fit)
- The isolation cannot be proven (gauge not at zero, drain does not flow, gas test positive).
- The gas test inside or around the equipment reads above the permit limit, or the monitor alarms.
- The equipment tag on site does not match the permit.
- Anything unexpected comes out when the first bolt is loosened.
- Conditions change (wind, nearby release, other work starting nearby, a shift change before the job is done).
