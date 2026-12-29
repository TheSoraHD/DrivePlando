# Jefe Desconocido de KH1 FM

Trabajo en curso. El jefe es un objeto nuevo de KH2 (id 2562, `B_EX3010`), así que no sustituye a ninguno.

- `files/obj/B_EX3010.*`: modelo, animaciones, IA (dentro del `.mdlx`) y efectos. Ya están en `mod.yml`, pero todavía no hay ningún combate del mod que lo use.
- `prueba-luxord/`: la sala de KH1 (Capilla del castillo) y los cambios para probar el combate en la sala de Luxord. No está en el `mod.yml` principal: la sala definitiva irá aparte, con la entrada desde hb12.
- `prueba-luxord/` lleva también la escena de entrada (eventos `609` y `119` de eh14, animaciones `anm/.../b_ex3010/` y textos 20001-20010) y la música del combate (`bgm/music698`).
- `fuentes/`: IA (`ai/moves.py`), simulador, conversores de modelo, efectos y sala, y herramientas de análisis. Las rutas de los scripts son las del equipo donde se hicieron.

## Estado

- Funciona en el juego: modelo, animaciones, IA y sala.
- Pendiente de probar: los efectos corregidos de la prueba 11, y la escena y la música de la prueba 12.
- Falta: escena tras la derrota, efectos y voces de la escena, sonidos, estela de las espadas y la Esencia Tangible de hb12.
