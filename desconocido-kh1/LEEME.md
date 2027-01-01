# Jefe Desconocido de KH1 FM

Trabajo en curso. El jefe es un objeto nuevo de KH2 (id 2562, `B_EX3010`), así que no sustituye a ninguno.

- `files/obj/B_EX3010.*`: modelo, animaciones, IA (dentro del `.mdlx`) y efectos. Ya están en `mod.yml`, pero todavía no hay ningún combate del mod que lo use.
- `files/obj/B_EX3010-atkp.yml`: sus ataques en `00battle.bin` (ids 2100-2106), generados con `fuentes/atkp.py`.
- `prueba-luxord/`: la sala de KH1 (Capilla del castillo) y los cambios para probar el combate en la sala de Luxord. No está en el `mod.yml` principal: la sala definitiva irá aparte, con la entrada desde hb12.
- `prueba-luxord/` lleva también las escenas de entrada y de derrota (eventos `609`, `119` y `610` de eh14, sus efectos `event/effect/`, animaciones `anm/.../b_ex3010/` y `h_ex500/`, y textos 16451-16455) y la música del combate (`bgm/music698`, copia de la `music087` original de KH2).
- `fuentes/`: IA (`ai/moves.py`), simulador, conversores de modelo, efectos y sala, y herramientas de análisis. Las rutas de los scripts son las del equipo donde se hicieron.

## Estado

- Probado en el juego (hasta la prueba 25): modelo, animaciones, IA, sala, música, efectos y sonidos, sin cierres. Las dos escenas y el combate se completan, y Sora ya sale con su modelo detallado y la boca bien. La sala se oscurece en el ataque final. Sus láseres se ven y dañan bien.
- Sin probar en el juego (prueba 28): animaciones de las escenas sin parpadeos (visto en la 27: al repetirse enseñaban un instante su primera postura). De la 27, sin confirmar: primera toma de la escena de entrada, que salía en negro (la primera cámara del archivo se guardaba desplazada 2 bytes), tiempos, cámara lenta y textos ajustados a un vídeo de KH1, y reparto de los láseres como en KH1 (prueba 26). Falta el portal morado de la primera toma. Sin confirmar: voces y efectos de sonido de KH1 en las dos escenas, presentación con las cámaras de Xemnas 1 al saltar la escena y volumen de los ataques (pruebas 22 y 23), y salto hacia atrás con los remates (prueba 20).
- Falta: estela de las espadas y la Esencia Tangible de hb12.
