# En Busca del Salmón Perdido — Arcade

Juego de lucha estilo *Street Fighter* con los 9 personajes de la película
**En Busca del Salmón Perdido**. Todo en un único archivo HTML: se dibuja en un
`<canvas>`, el audio se genera con la Web Audio API y no hay dependencias ni
proceso de compilación.

## Cómo ejecutarlo

Abre `index.html` en cualquier navegador moderno (doble clic).

```bash
# opcional, para servirlo por HTTP
python -m http.server
# luego abre http://localhost:8000
```

> Necesita teclado: en móvil solo muestra un aviso.

## Modos

- **1 jugador** contra la CPU.
- **2 jugadores** en el mismo teclado.
- Selección en rejilla 3×3, al mejor de 3 asaltos, con medidor de súper.

## Controles

P1 va estilo Street Fighter: flechas para moverse y seis botones de ataque Q W E / A S D.

| Acción | Jugador 1 | Jugador 2 |
|---|---|---|
| Mover | `←` `→` | `J` `L` |
| Saltar | `↑` | `I` |
| Agacharse | `↓` | `K` |
| Golpe suave / medio / fuerte | `Q` / `W` / `E` | `Y` / `U` / `O` |
| Patada suave / media / fuerte | `A` / `S` / `D` | `B` / `N` / `,` |
| Especial (gasta ★) | `X` | `.` |
| Especial 2 (gasta ★) | `C` | `/` |
| Bloquear | `Z` (con `↓` = bloqueo bajo) | `H` |
| Arrojadizo (gratis) | `V` | `;` |

- Más fuerte = más daño y más lento. Cada personaje tiene sus propios tiempos y alcances.
- `↓` + patada = barrido (bajo) · `↓` + golpe fuerte = uppercut · `↓` + golpe suave = arrojadizo.
- Vuelta mortal: `↑` + dirección.
- Los puñetazos usan la **mano real recortada del propio sprite** (Michiloco, Bruce, Nocturna, Viper, Yubari y Ratín): se estira el brazo y la mano se aleja del cuerpo. Viper pega con la **cola** en todas sus patadas y golpes bajos. Kai, Lupita y Atlas, que sostienen su arma con las dos manos, usan la estela del arma. Las patadas de todos usan una estela en media luna.
- **Menú:** `ESC` o el botón ☰ (arriba a la izquierda). En combate abre la pausa (Continuar / Reiniciar / Elegir personaje / Menú principal); en cualquier otra pantalla vuelve al inicio.
- Todo se puede cambiar en el menú → CONTROLES (los controles se restauran a estos por defecto).

Globales: `Enter` confirmar · `M` silenciar · `P` pausa · `R` reiniciar combate.

## Personajes y especiales

El especial se activa con el medidor ★ lleno (se carga peleando).

| Personaje | Especial | Tipo |
|---|---|---|
| Michiloco | Capa Fantasma | embestida con invencibilidad |
| Lupita | Orbe de Salmón | proyectil |
| Bruce | Latigazo de Cuerda | agarre a distancia que atrae |
| Kai | Danza de Katanas | embestida multigolpe |
| Atlas | Llave del Laberinto | agarre imbloqueable (lento, aguanta más) |
| Nocturna | Ilusión Lunar | proyectil creciente |
| Viper | Mordisco Rápido | embestida baja |
| Maestro Yubari | Contra del Sensei | parry con contragolpe |
| Ratín | Campanilla Cegadora | dash veloz con invencibilidad |

## Estilos de pelea y arrojadizos

Cada personaje tiene su propio `mv` (golpe/patada) y su propio arrojadizo `th` en `ROSTER`.
El arrojadizo es **gratis**: `↓ + Golpe`. Solo hay uno en pantalla por personaje y tiene enfriamiento.
(El especial con la barra ★ sigue aparte.)

| Personaje | Estilo | Arrojadizo (↓ + Golpe) |
|---|---|---|
| Michiloco | Equilibrado, la capa barre | Bomba de Tinta (parábola) |
| Lupita | Báculo de media distancia | Chispa Rastrera (rayo a ras de suelo) |
| Bruce | Látigo: alcance enorme, lento | Bumerang (va y vuelve) |
| Kai | Katana: rapidísimo, poco alcance | Cuchillo (veloz, recto) |
| Atlas | Lento y devastador | Peñasco (parábola, 13 de daño) |
| Nocturna | Báculo largo | Aguja de Sombra (cae en diagonal) |
| Viper | Golpes rápidos | Veneno (parábola) |
| Mtro. Yubari | Bastón largo, pega fuerte | Ohm Menor (lento, roba un poco de vida) |
| Ratín | Mínimo alcance, velocísimo | Kunai (muy rápido, poco daño) |

## Movimiento y combate

- **Vuelta mortal**: saltar hacia adelante o atrás (↑ + dirección) hace un mortal, como en Street Fighter.
  Atlas y Yubari, que son pesados, saltan sin girar.
- **Golpes altos y bajos**: `↓ + Patada` es un **barrido** (golpe bajo, derriba). Se bloquea **agachado**
  (`Z + ↓`). Los golpes aéreos y los martillazos de Atlas y Yubari son **overhead**: hay que
  bloquearlos **parado**. Bloquear mal = te pegan igual.
- **Segundo especial**: `C` (o `↓ + X`) usa el segundo especial de cada personaje (gasta barra ★).

| Personaje | Especial (Especial) | Especial 2 (↓ + Especial) |
|---|---|---|
| Michiloco | Bola de Energía | Capa Fantasma (embestida invencible) |
| Lupita | Rayo del Báculo | Escudo de Salmón (contra) |
| Bruce | Latigazo de Cuerda | Súper Bumerang |
| Kai | Katana Voladora | Danza de Katanas (multigolpe) |
| Atlas | Rayo del Mazo | Llave del Laberinto (agarre) |
| Nocturna | Orbe de Sombra | Paso de Sombra (dash invencible) |
| Viper | Cuchillo Arrojadizo | Mordisco Rápido (embestida baja) |
| Mtro. Yubari | Ohm Vital | Contra del Sensei |
| Ratín | Shuriken | Campanilla Cegadora |

## Voces (estilo Mortal Kombat)

- Locutor grave (voz del navegador, en inglés): "Round 1… Fight!", "Final round", "Finish him / her!",
  "Fatality!", "Flawless victory!" y "<nombre> wins".
- Gritos al atacar, quejidos al recibir golpes y grito de K.O., con el tono propio de cada personaje.
- **FINISH HIM**: si el K.O. decide el combate, el ganador tiene 6 segundos para acercarse y apretar
  **Especial** → **FATALITY** (la CPU también lo hace si gana).
- El locutor depende de las voces del navegador/sistema; si no hay voz en inglés, usa la que haya. `M` silencia todo.

## Escenarios

Dojo · Laberinto submarino · Palacio lunar · Templo en la jungla · Mercado.

## Estructura

- `index.html` — todo el juego (HTML, CSS y JavaScript).

Los luchadores se dibujan de forma procedural (figuras en canvas) respetando los
colores y rasgos de cada hoja de personaje. Para usar sprites reales, se pueden
añadir PNG en una carpeta `assets/` y conectarlos en el código.
