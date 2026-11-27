# Charla previa al trabajo: Apertura y limpieza del filtro F-3, línea de amoníaco líquido

**Trabajo:** Mañana, turno de día: un contratista abre el filtro F-3 de la línea de amoníaco líquido para limpiarlo.  
**Planta / fecha / autor:** Mañana, turno de día  
**Clasificado como:** Opening equipment not isolated · Cleaning / decontamination · Other equipment, Piping, Valve · Toxic or corrosive chemicals, Stored pressure

> Abrir un equipo que no está totalmente aislado es uno de los trabajos más mortales de los datos: hubo al menos un muerto en 21 de 44 accidentes europeos de este tipo y en 9 de 12 de los investigados en EE. UU.

## Lo que dicen los datos
- Hubo al menos un muerto en 21 de 44 accidentes europeos y en 9 de 12 estadounidenses en los que se abrió un equipo sin aislarlo del todo. *(fuente: psl.py profile --scenario 'Opening equipment not isolated' (conjunto de comparación EU eMARS + US CSB))*
- Fallo de aislamiento más frecuente en los accidentes europeos de apertura: una sola válvula que dejó pasar o se abrió (15 de 44); equipo no drenado, despresurizado o purgado (10 de 44); se abrió el equipo equivocado (7 de 44). *(fuente: psl.py profile --scenario 'Opening equipment not isolated', detalle line_opening_isolation_gap (solo UE, en su mayoría confianza baja))*
- En los informes europeos que lo indican, el trabajo lo hacía un contratista en 19 de 29. *(fuente: psl.py profile --scenario 'Opening equipment not isolated', contractor_doing_work (solo UE))*

## Antes de empezar: comprobaciones
1. [ ] **¿Quién ha comprobado que F-3 está aislado, drenado y despresurizado, y cómo (manómetro a cero, purga abierta y sin salida de líquido ni gas)?**  
   Por qué: En los precedentes se trabajó en equipos de amoníaco que se creían vacíos (E000232) o con las válvulas manuales sin cerrar (E000190). *[[E000232](https://emars.jrc.ec.europa.eu/en/emars/accident/view/72559835-34e1-1ab5-15c0-f90b09104b5a), [E000190](https://emars.jrc.ec.europa.eu/en/emars/accident/view/21bb2929-0628-cdc5-52e8-1d8840256db4); 10 de 44 accidentes europeos de apertura: no drenado, despresurizado o purgado]*
2. [ ] **¿El aislamiento de F-3 depende de una sola válvula a cada lado? Si es así, ¿se puede hacer doble bloqueo y purga o poner una brida ciega?**  
   Por qué: Limpiando un filtro de bomba, una válvula que no cerraba por la suciedad dejó salir producto que se incendió (E000005). *[[E000005](https://emars.jrc.ec.europa.eu/en/emars/accident/view/1d8e3bc2-600a-d9f2-5243-1bac498b3482); 15 de 44 accidentes europeos de apertura: una sola válvula dejó pasar o se abrió]*
3. [ ] **¿Se ha comprobado en campo, contra el permiso, que lo que se abre es F-3 y (si es un filtro doble) el lado fuera de servicio?**  
   Por qué: Dos veces se abrió el lado presurizado de un filtro en vez del aislado (E000906, E001264). *[[E000906](https://emars.jrc.ec.europa.eu/en/emars/accident/view/fe8e1197-5a07-8ce8-15d1-4795f0e9eae7), [E001264](https://emars.jrc.ec.europa.eu/en/emars/accident/view/8af3b0d4-536f-11ec-9874-0050563f0167); 7 de 44 accidentes europeos de apertura: se abrió el equipo equivocado]*
4. [ ] **¿Están las válvulas de aislamiento bloqueadas con candado y etiquetadas, y protegidas para que nadie las golpee o abra al aflojar pernos en un espacio estrecho?**  
   Por qué: Un trabajador que aflojaba pernos abrió sin querer una válvula de cuarto de vuelta: se escaparon 3,8 t de amoníaco (E000758). Otro, quitando una brida ciega, abrió en parte una válvula de fosgeno y murió (E001330). *[[E000758](https://emars.jrc.ec.europa.eu/en/emars/accident/view/6923d7d1-c794-9738-05f2-05e41223dd72), [E001330](https://emars.jrc.ec.europa.eu/en/emars/accident/view/04f20585-9717-11ed-9887-0050563f0167)]*
5. [ ] **¿Está acordado que nadie maniobre válvulas ni pruebe controles en la línea de amoníaco o en equipos conectados mientras F-3 esté abierto?**  
   Por qué: Un operador probó válvulas en una línea de amoníaco líquido presurizada y el escape mató a un contratista que trabajaba cerca (E000190); una válvula automática se abrió durante la preparación de un tanque de amoníaco (E001168). *[[E000190](https://emars.jrc.ec.europa.eu/en/emars/accident/view/21bb2929-0628-cdc5-52e8-1d8840256db4), [E001168](https://emars.jrc.ec.europa.eu/en/emars/accident/view/891f340a-ac6d-11e9-bd0d-005056ad0167)]*
6. [ ] **¿Se ha explicado al contratista el peligro del amoníaco líquido de esta línea, y no solo la tarea? ¿Quién de la planta verifica su aislamiento antes de que abra?**  
   Por qué: Dos trabajadores de un contratista murieron al reparar una válvula en una esfera de amoníaco presurizada (E000671). *[[E000671](https://emars.jrc.ec.europa.eu/en/emars/accident/view/85e87760-43ef-1b3f-548b-b03846b25a21); Contratista en 19 de 29 accidentes europeos de apertura en que se indica]*
7. [ ] **¿Lleva el contratista protección respiratoria adecuada para el amoníaco durante toda la apertura, hay ruta de escape a favor del viento acordada y alguien sabe a quién llamar para primeros auxilios?**  
   Por qué: La mascarilla de filtro de un trabajador falló durante una apertura, no se llamó a primeros auxilios y murió (E001330); en E000758 también se intoxicaron bomberos. *[[E001330](https://emars.jrc.ec.europa.eu/en/emars/accident/view/04f20585-9717-11ed-9887-0050563f0167), [E000758](https://emars.jrc.ec.europa.eu/en/emars/accident/view/6923d7d1-c794-9738-05f2-05e41223dd72)]*

## Otras buenas prácticas habituales (no proceden de los datos de accidentes)
- [ ] Ducha de emergencia y lavaojos cerca de F-3, comprobados antes de empezar
- [ ] Primer aflojamiento lento, por el lado opuesto al cuerpo, sin quitar todos los pernos hasta confirmar que no sale nada
- [ ] Detector portátil de amoníaco en la zona de trabajo
- [ ] Los residuos del filtro se tratan como contaminados con amoníaco

## Parar el trabajo si
- El manómetro no marca cero o la purga no confirma que F-3 está vacío.
- Sale líquido, gas, escarcha u olor a amoníaco al aflojar el primer perno: volver a apretar y retirarse a favor del viento.
- La etiqueta del equipo en campo no coincide con el permiso.
- Salta el detector de amoníaco, cambia el viento o empieza otro trabajo en la línea o cerca.

## Ya pasó antes
- **[E000190](https://emars.jrc.ec.europa.eu/en/emars/accident/view/21bb2929-0628-cdc5-52e8-1d8840256db4) One fatality due to ammonia intoxication.** (eMARS, Europe, 2014, 1 muertos)  
  An operator tested valve controls on a pressurised liquid ammonia line without closing manual valves; ammonia escaped from a tower and fatally injured a contractor working nearby.  
  *Relevancia:* Misma sustancia y mismo tipo de línea: amoníaco líquido presurizado; murió un contratista que trabajaba cerca.
- **[E000671](https://emars.jrc.ec.europa.eu/en/emars/accident/view/85e87760-43ef-1b3f-548b-b03846b25a21) Release of ammonia during a repair of an engine throttle valve for the level control of a spherical tank** (eMARS, Europe, 1996, 2 muertos, registro eMARS antiguo/otro)  
  Two contractor workers repairing a level control valve on a pressurised ammonia sphere pushed the spindle out, releasing liquid ammonia at 14 bar; both died.  
  *Relevancia:* Contratistas trabajando en equipo de amoníaco líquido a presión; los dos murieron.
- **[E000005](https://emars.jrc.ec.europa.eu/en/emars/accident/view/1d8e3bc2-600a-d9f2-5243-1bac498b3482) Release of sour water and naphtha and subsequent fire at a mineral oil refinery** (eMARS, Europe, 2015, sin muertos registrados)  
  While a refinery pump strainer was cleaned, a valve held open by dirt let sour water and cracked petrol spray out; the petrol ignited, causing over EUR 5 million damage.  
  *Relevancia:* Mismo trabajo: limpieza de un filtro; la válvula de aislamiento no cerraba por la suciedad, algo esperable en un filtro.
- **[E000906](https://emars.jrc.ec.europa.eu/en/emars/accident/view/fe8e1197-5a07-8ce8-15d1-4795f0e9eae7) Fire in engine house of heating plant** (eMARS, Europe, 2010, 1 muertos)  
  Changing a filter cartridge, an operator opened the pressurised side of a turbine oil filter; oil hit a 400 C steam pipe and fire spread through the engine house.  
  *Relevancia:* Al cambiar un filtro se abrió el lado presurizado: comprobar qué lado se abre.
- **[E000758](https://emars.jrc.ec.europa.eu/en/emars/accident/view/6923d7d1-c794-9738-05f2-05e41223dd72) Release of ammonia from an erroneous ly opened valve** (eMARS, Europe, 1996, sin muertos registrados, registro eMARS antiguo/otro)  
  While loosening flange bolts in a cramped space, a worker probably knocked open a quarter-turn valve, releasing 3.8 tonnes of ammonia and poisoning eleven people including firefighters.  
  *Relevancia:* Amoníaco: una válvula golpeada al aflojar pernos liberó 3,8 t e intoxicó a once personas.

## Límites de esta charla
Supuestos que hay que confirmar (no se pudo preguntar): F-3 se aísla con válvulas a ambos lados y se puede drenar y despresurizar antes de abrir; no se sabe si es un filtro simple o doble, quién hace el aislamiento ni si habrá brida ciega. No hay precedentes de EE. UU. de apertura de líneas de amoníaco en los datos; todos los precedentes son europeos, y E000671 y E000758 son registros eMARS antiguos fuera del conjunto estadístico. Las cifras de detalle (15, 10 y 7 de 44; 19 de 29) son solo de la UE y en su mayoría de confianza baja. Los títulos y resúmenes de los casos aparecen en inglés porque se copian del fichero de datos, y los encabezados del documento los genera el programa en inglés. Las buenas prácticas no proceden de los datos. Esta charla apoya, y no sustituye, el permiso de trabajo, el análisis de riesgos (JSA) y los procedimientos de la planta. Los títulos y resúmenes de los casos se citan en inglés, tal como están en los datos.

*Generated with process-safety-lessons. Precedent facts are copied from the data set (AI-written summaries of the original reports, checked as described in the data notes), not written for this briefing; every 'k of n' figure was recomputed from the data by script. Source: EU eMARS + US CSB accident data (statistics from 645 EU major accidents 1998-2025 and 122 CSB investigations). Older eMARS records outside the statistics set are marked. This briefing supports, and does not replace, the permit-to-work, JSA/JHA and the site's own procedures. Data: eMARS (© European Union) and U.S. CSB.*