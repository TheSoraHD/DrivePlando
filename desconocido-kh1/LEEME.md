# Jefe Desconocido de KH1 FM

Trabajo en curso. El jefe es un objeto nuevo de KH2 (id 2562, `B_EX3010`), así que no sustituye a ninguno.

- `files/obj/B_EX3010.*`: modelo, animaciones, IA (dentro del `.mdlx`) y efectos. Ya están en `mod.yml`, pero todavía no hay ningún combate del mod que lo use.
- `files/obj/B_EX3010-atkp.yml`: sus ataques en `00battle.bin` (ids 2100-2106), generados con `fuentes/atkp.py`.
- `prueba-luxord/`: la sala de KH1 (Capilla del castillo) y los cambios para probar el combate en la sala de Luxord. No está en el `mod.yml` principal: la sala definitiva irá aparte, con la entrada desde hb12.
- `prueba-luxord/` lleva también las escenas de entrada y de derrota (eventos `609`, `119` y `610` de eh14, sus efectos `event/effect/`, animaciones `anm/.../b_ex3010/` y `p_ex100/`, y textos 16451-16455) y la música del combate (`bgm/music698`, copia de la `music087` original de KH2).
- `fuentes/`: IA (`ai/moves.py`), simulador, conversores de modelo, efectos y sala, y herramientas de análisis. Las rutas de los scripts son las del equipo donde se hicieron.

## Estado

- Probado en el juego (prueba 18): modelo, animaciones, IA, sala, música, efectos y sonidos, sin cierres. Las dos escenas y el combate se completan.
- Sin probar en el juego (prueba 19): animaciones de Sora en las escenas, subtítulos y letra, rayo que Sora bloquea, fijado más bajo, interrupciones, círculo de láseres vertical, rayos del ataque final y Sora flotando con el sellado hasta "Escape".
- Falta: voces y sonidos de las escenas, estela de las espadas y la Esencia Tangible de hb12.
