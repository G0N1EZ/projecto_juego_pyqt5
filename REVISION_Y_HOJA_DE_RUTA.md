# Revisión del proyecto y hoja de ruta

> **Última actualización:** 2026-12-08, Fase 0 terminada (falta solo el commit).
> **Objetivo del proyecto:** un mundo procedural casi infinito, en vista isométrica, programado entero en Python con PyQt5, con un jugador, objetos, colisiones, enemigos y combate.
>
> **Cómo usar este documento:** cuando retomes el proyecto, busca la primera casilla `[ ]` sin marcar y sigue desde ahí. Cada fase indica el objetivo, los archivos que toca, los pasos en orden, un esbozo del código y cómo saber que quedó lista. Marca `[x]` lo que termines y anota el cambio en el **Registro de cambios** del final.

---

## 1. Estado actual del proyecto

### Estructura de carpetas (hoy)

```
projecto_juego_pyqt5/
├── main.py                       # punto de entrada
├── requirements.txt              # PyQt5, Pillow
├── .gitignore                    # __pycache__/, *.pyc, .DS_Store, .vscode/
├── assets/                       # solo imágenes
│   ├── terreno/sprites_basicos.png
│   ├── personajes/Pawn_Run.png
│   └── TinySwords/...
├── herramientas/
│   └── cortador_imagenes.py      # herramienta aparte, no es parte del juego
└── juego/
    ├── config.py                 # todos los parámetros (antes había dos parametros.py)
    ├── nucleo/                   # lógica pura: NUNCA importa PyQt5
    │   ├── coordenadas.py        # única fórmula isométrica y conversiones
    │   ├── mundo.py              # MapaProcedimental
    │   └── entidades/
    │       └── jugador.py        # vacío por ahora
    └── graficos/                 # todo lo que usa PyQt5
        ├── ventana.py            # VentanaJuego
        ├── escena.py             # MapaVisual
        ├── camara.py             # VistaJugador
        ├── recursos.py           # GestorActivos
        └── sprite_jugador.py     # Jugador
```

Todos los paquetes tienen `__init__.py`. Los imports son absolutos desde la raíz (`from juego.config import ...`), así que el juego se ejecuta con `python main.py` **desde la raíz del proyecto**.

### Qué hace cada archivo

| Archivo | Clase | Rol |
|---|---|---|
| `main.py` | — | Instala el hook de errores (`sys.excepthook`), crea `QApplication` y `VentanaJuego`. |
| `juego/config.py` | — | Ventana (800×600), tile (105×71), `GROSOR_TILE = 9`, `ALTO_SUPERFICIE = 62`, `TAMANO_CHUNK = 8`, zoom, rutas absolutas (desde `RAIZ_PROYECTO`) y recortes de los sprites, `VELOCIDAD_JUGADOR = 0.05` por frame. |
| `juego/nucleo/coordenadas.py` | — | `mundo_a_iso`, `iso_a_mundo`, `mundo_a_tile`, `tile_a_chunk`, `tile_a_local`, `mundo_a_chunk`. Único lugar con la fórmula isométrica. |
| `juego/nucleo/mundo.py` | `MapaProcedimental` | Genera chunks de 8×8 con `random.choices` (80 % pasto = `1`, 20 % agua = `0`), los guarda en `chunk_generados` y `obtener_entorno()` devuelve los 9 chunks alrededor del centro. |
| `juego/nucleo/entidades/jugador.py` | — | Vacío. Aquí irá la lógica del jugador (Fase 1). |
| `juego/graficos/ventana.py` | `VentanaJuego` | **Orquestador y bucle del juego.** Crea mundo, escena y cámara. Un `QTimer` de 16 ms lee WASD, mueve al jugador, centra la cámara y, si el jugador cambió de chunk, pide el nuevo entorno al mundo. |
| `juego/graficos/escena.py` | `MapaVisual` | `QGraphicsScene`: un `QGraphicsPixmapItem` por tile, en posición isométrica. Guarda los items por chunk y borra o dibuja chunks según el entorno recibido. Contiene al `Jugador`. |
| `juego/graficos/camara.py` | `VistaJugador` | `QGraphicsView`: zoom con la rueda y registro de las teclas presionadas en un `set`. |
| `juego/graficos/recursos.py` | `GestorActivos` | Recorta las tiles de pasto y agua de `sprites_basicos.png` con coordenadas fijas. |
| `juego/graficos/sprite_jugador.py` | `Jugador` | `QGraphicsPixmapItem`: divide `Pawn_Run.png` en 6 frames, anima cada 100 ms, voltea el sprite al mirar a la izquierda y convierte `cor_x`/`cor_y` en posición isométrica. **Hoy guarda la posición lógica del jugador** (eso se moverá al núcleo). |
| `herramientas/cortador_imagenes.py` | `CortadorSprites` | Separa los frames de un spritesheet detectando las columnas transparentes (PyQt5 + Pillow). |

### Cómo se conectan hoy

```
main.py → VentanaJuego (graficos/ventana.py)
             ├─ MapaProcedimental (nucleo/mundo.py)   genera datos 0/1 por chunk
             ├─ MapaVisual (graficos/escena.py)        datos → tiles isométricas (usa GestorActivos)
             │     └─ Jugador (graficos/sprite_jugador.py)   sprite + posición lógica
             └─ VistaJugador (graficos/camara.py)      cámara + teclado

QTimer 16 ms → loop_movimiento → mueve Jugador → centerOn
             → ¿cambió de chunk? → mapa.obtener_entorno() → escena.actualizar_chunks_visibles()
```

### Cómo debería conectarse al terminar la Fase 1

```
QTimer → ventana.loop()
          1. entrada  = leer teclas de la cámara            (graficos)
          2. dt       = tiempo real desde el frame anterior
          3. jugador.actualizar(dt, entrada)                (nucleo, sin Qt)
          4. mundo.actualizar(jugador.x, jugador.y)         (nucleo, sin Qt)
          5. escena.sincronizar(mundo, jugador)             (graficos: solo dibuja)
          6. camara.centerOn(sprite_jugador)
```

La idea es que **el núcleo decide y los gráficos dibujan**. Los gráficos leen el estado del núcleo; el núcleo nunca sabe que existen los gráficos.

---

## 2. Reglas de la arquitectura

1. **`juego/nucleo/` nunca importa PyQt5.** Solo usa la biblioteca estándar y `juego.config`. Así la lógica se puede probar con `pytest` sin abrir ventanas.
2. **`juego/graficos/` puede importar `nucleo` y `config`**, pero no al revés.
3. **`juego/config.py` no importa nada de `juego`.** Es la hoja de parámetros; si un número o una ruta aparece dos veces en el código, va aquí.
4. **`assets/` solo tiene imágenes y sonidos**, nunca código.
5. **`herramientas/` no se importa desde el juego.** Son programas aparte.
6. **Una sola fórmula isométrica**, en `nucleo/coordenadas.py`. Nadie más calcula `iso_x`/`iso_y` a mano.

### Sistemas de coordenadas (usar siempre estos nombres)

| Nombre | Qué es | Tipo | Ejemplo |
|---|---|---|---|
| **mundo** `(x, y)` | Posición en tiles del mundo infinito | `float` (jugador) o `int` (tile) | `(12.4, -3.7)` |
| **tile** `(tx, ty)` | Tile que contiene a un punto: `floor(x)`, `floor(y)` | `int` | `(12, -4)` |
| **chunk** `(cx, cy)` | Chunk que contiene a un tile: `floor(tx / TAMANO_CHUNK)` | `int` | `(1, -1)` |
| **local** `(lx, ly)` | Tile dentro de su chunk, de 0 a 7 | `int` | `(4, 4)` |
| **iso** `(ix, iy)` | Píxeles en la escena de Qt | `float` | `(866.2, 255.0)` |
| **pantalla** | Píxeles en la ventana, depende de cámara y zoom | `int` | lo maneja `QGraphicsView` |

Cuidado con los negativos: usa `math.floor` o `//`, nunca `int()`, porque `int(-0.5)` da `0` y debe dar `-1`.

---

## 3. Problemas pendientes (de mayor a menor importancia)

- [ ] **1. El mundo no es determinista.** `mundo.py` usa `random` sin semilla; un chunk que se vuelve a generar sale distinto. → Fase 2.
- [ ] **2. El terreno es ruido aleatorio por tile** (sal y pimienta), sin continuidad entre chunks. → Fase 2.
- [ ] **3. La memoria crece sin límite.** `chunk_generados` nunca descarga nada. → Fase 3.
- [x] **4. `print(item)` por cada tile** en `graficos/escena.py:43` (64 prints por chunk, causa tirones) y otro print en `graficos/ventana.py:69`. → Fase 0.
- [ ] **5. La lógica del jugador vive en los gráficos.** El movimiento está en `ventana.py`, la posición en el sprite (`sprite_jugador.py`) y `nucleo/entidades/jugador.py` está vacío. → Fase 1.
- [ ] **6. Las diagonales son ~41 % más rápidas** y la velocidad depende de los FPS (no hay *delta time*). → Fase 1.
- [x] **7. La fórmula isométrica está duplicada** con el número mágico `9` en `graficos/escena.py:29` y `graficos/sprite_jugador.py:58`. → Fase 0.
- [x] ~~**8. El hook de errores nunca se ejecuta.**~~ Corregido en `main.py` (`sys.excepthook = hook`).
- [x] **9. Cámara.** `ScrollHandDrag` (`camara.py:18`) choca con la cámara que sigue al jugador; `senal_mover_camara` y `VELOCIDAD_CAMARA` no se usan; `Antialiasing` (`camara.py:14`) vuelve borroso el pixel art. → Fase 0.
- [x] **10. Código muerto.** Import sin uso de `MapaProcedimental` en `escena.py:2`; `import math` sin uso en `sprite_jugador.py:1`; `TILE_X, TILE_Y` importados sin uso en `ventana.py:4`; escalado comentado en `recursos.py:32-43`; `self.chunks_dibujados[...]` mal indentado en `escena.py:44` (se asigna en cada fila; no rompe nada). → Fase 0.
- [x] **11. Rutas relativas.** El juego solo arranca desde la raíz del proyecto (rutas en `config.py:21` y `config.py:35`). El `.gitignore` ya está; falta confirmar en el commit que los `.pyc` y `.DS_Store` salieron del repo. → Fase 0.
- [ ] **12. Decisión pendiente sobre los assets.** *Tiny Swords* es un pack **top-down**, no isométrico, y `Pawn_Run.png` sale de ahí. Mezclarlo con tiles isométricas genera inconsistencias. → Decisión antes de la Fase 4 (ver sección 5).
- [x] **13. `README.md` desactualizado.** Describe la estructura antigua de `frontend/`. → Fase 0.

---

## 4. Hoja de ruta

Orden recomendado: **0 → 1 → 2 → 3 → (decisión de assets) → 4 → 5 → 6 → 7**. Cada fase deja el juego funcionando; no empieces una nueva con la anterior a medias.

---

### Fase 0: Limpieza y reorganización

**Objetivo:** que el código quede ordenado, sin duplicados y que arranque desde cualquier carpeta, **sin cambiar cómo se juega**.

- [x] Crear `.gitignore`.
- [x] Mover los archivos a la estructura nueva y actualizar los imports.
- [x] Unificar los dos `parametros.py` en `juego/config.py`.
- [x] **Rutas absolutas en `config.py`.**
- [x] **Crear `nucleo/coordenadas.py`** y usarlo en `escena.py` y `sprite_jugador.py`.
- [x] **Limpieza:** quitar los prints, `ScrollHandDrag`, el antialiasing y el código muerto (problemas 4, 9 y 10).
- [x] **Actualizar `README.md`** con la estructura nueva (o enlazar a este documento).
- [ ] **Commit** de la reorganización.

#### 0.1 Rutas absolutas

En `juego/config.py`, reemplazar `os.path.join("assets", ...)` por rutas que partan de la ubicación del archivo:

```python
from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent   # juego/config.py → raíz
CARPETA_ASSETS = RAIZ_PROYECTO / "assets"

RUTA_IMAGEN = str(CARPETA_ASSETS / "terreno" / "sprites_basicos.png")
RUTA_SPRITE_JUGADOR = str(CARPETA_ASSETS / "personajes" / "Pawn_Run.png")
```

`QPixmap` acepta `str`, por eso el `str(...)`. Comprueba además que la imagen cargó: `QPixmap(ruta).isNull()` devuelve `True` si la ruta está mal, y hoy eso falla en silencio.

#### 0.2 `nucleo/coordenadas.py`

Un solo lugar para todas las conversiones. Ese `9` es el "grosor" del sprite de la tile; se le da un nombre en `config.py`:

```python
# juego/config.py
GROSOR_TILE = 9              # píxeles del borde inferior del sprite que no son superficie
ALTO_SUPERFICIE = TILE_Y - GROSOR_TILE   # 62
```

```python
# juego/nucleo/coordenadas.py
import math
from juego.config import TILE_X, ALTO_SUPERFICIE, TAMANO_CHUNK

MEDIO_X = TILE_X / 2
MEDIO_Y = ALTO_SUPERFICIE / 2

def mundo_a_iso(x, y):
    return (x - y) * MEDIO_X, (x + y) * MEDIO_Y

def iso_a_mundo(ix, iy):
    a = ix / MEDIO_X          # = x - y
    b = iy / MEDIO_Y          # = x + y
    return (a + b) / 2, (b - a) / 2

def mundo_a_tile(x, y):
    return math.floor(x), math.floor(y)

def tile_a_chunk(tx, ty):
    return tx // TAMANO_CHUNK, ty // TAMANO_CHUNK

def tile_a_local(tx, ty):
    return tx % TAMANO_CHUNK, ty % TAMANO_CHUNK   # en Python, % con negativos da 0..7

def mundo_a_chunk(x, y):
    return tile_a_chunk(*mundo_a_tile(x, y))
```

Después, en `escena.py` y `sprite_jugador.py` se cambian las dos líneas de `iso_x`/`iso_y` por `iso_x, iso_y = mundo_a_iso(cor_x, cor_y)`. En `ventana.py`, el cálculo de `chunk_x`/`chunk_y` pasa a `mundo_a_chunk(...)`.

`iso_a_mundo` servirá en la Fase 3 (saber qué tiles se ven) y para hacer clic en el mapa.

#### 0.3 Limpieza

| Archivo | Cambio |
|---|---|
| `escena.py` | Borrar `print(item)` (línea 43); sacar `self.chunks_dibujados[...] = ...` del `for` de filas (bajar un nivel de indentación); borrar el import de `MapaProcedimental`. |
| `ventana.py` | Borrar el print de "¡Nuevo Chunk!" o cambiarlo por `logging.debug`; borrar `TILE_X, TILE_Y` del import. |
| `camara.py` | Cambiar `ScrollHandDrag` por `NoDrag`; cambiar `Antialiasing` por `SmoothPixmapTransform` en `False` (pixel art nítido); borrar `senal_mover_camara` y `VELOCIDAD_CAMARA` si no se van a usar. Agregar `self.setFocusPolicy(Qt.StrongFocus)` para que siempre reciba el teclado. |
| `sprite_jugador.py` | Borrar `import math`. |
| `recursos.py` | Borrar el bloque de escalado comentado, o moverlo a una función `escalar(pixmap, ancho)` si lo vas a usar. |
| `config.py` | Borrar `VELOCIDAD_CAMARA` si se borró de la cámara. |

**Lista cuando:** `python main.py` funciona igual que antes **desde la raíz y desde otra carpeta** (`cd assets && python ../main.py`), la consola queda limpia al caminar y `git status` no muestra `.pyc`.

---

### Fase 1: El jugador pasa al núcleo

**Objetivo:** la posición y el movimiento del jugador viven en `nucleo/entidades/jugador.py`. El sprite solo dibuja. Las diagonales van a la misma velocidad y el movimiento no depende de los FPS.

**Archivos:** `nucleo/entidades/jugador.py` (nuevo contenido), `graficos/sprite_jugador.py`, `graficos/ventana.py`, `graficos/escena.py`, `config.py`.

- [ ] Crear la clase lógica `JugadorLogico`.
- [ ] Convertir WASD en una dirección en coordenadas de mundo.
- [ ] Medir *delta time* en el loop.
- [ ] El sprite lee el estado del jugador lógico (`sincronizar`).
- [ ] Cambiar `VELOCIDAD_JUGADOR` a tiles por segundo.

#### 1.1 Jugador lógico (sin Qt)

```python
# juego/nucleo/entidades/jugador.py
import math
from juego.config import VELOCIDAD_JUGADOR   # tiles por segundo

class JugadorLogico:
    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y
        self.velocidad = VELOCIDAD_JUGADOR
        self.en_movimiento = False
        self.mirando_izquierda = False

    def actualizar(self, dt, dir_x, dir_y):
        """dir_x, dir_y: dirección en coordenadas de MUNDO, sin normalizar."""
        largo = math.hypot(dir_x, dir_y)
        self.en_movimiento = largo > 0
        if not self.en_movimiento:
            return
        dir_x /= largo                      # normalizar: la diagonal ya no es más rápida
        dir_y /= largo
        self.x += dir_x * self.velocidad * dt
        self.y += dir_y * self.velocidad * dt
        # mirar a la izquierda si en pantalla se mueve hacia la izquierda (iso_x baja)
        if dir_x - dir_y != 0:
            self.mirando_izquierda = (dir_x - dir_y) < 0
```

#### 1.2 Teclado → dirección de mundo

Las teclas son direcciones **de pantalla**; hay que pasarlas a direcciones **de mundo** (igual que hoy, pero en una función aparte que se pueda probar):

| Tecla | En pantalla | En mundo `(dx, dy)` |
|---|---|---|
| W | arriba | `(-1, -1)` |
| S | abajo | `(+1, +1)` |
| A | izquierda | `(-1, +1)` |
| D | derecha | `(+1, -1)` |

```python
# juego/nucleo/entrada.py  (sin Qt: recibe booleanos, no teclas de Qt)
def direccion_desde_teclas(arriba, abajo, izquierda, derecha):
    dx = dy = 0
    if arriba:    dx -= 1; dy -= 1
    if abajo:     dx += 1; dy += 1
    if izquierda: dx -= 1; dy += 1
    if derecha:   dx += 1; dy -= 1
    return dx, dy
```

En `ventana.py` se traduce `Qt.Key_W in self.vista.teclas_presionadas` a `arriba=True`, etc. Así el núcleo no conoce `Qt.Key_W`.

#### 1.3 Delta time en el loop

```python
# juego/graficos/ventana.py
import time

self.ultimo_tiempo = time.perf_counter()

def loop(self):
    ahora = time.perf_counter()
    dt = min(ahora - self.ultimo_tiempo, 0.1)   # tope: si la ventana se congela, no teletransportar
    self.ultimo_tiempo = ahora

    teclas = self.vista.teclas_presionadas
    dx, dy = direccion_desde_teclas(Qt.Key_W in teclas, Qt.Key_S in teclas,
                                    Qt.Key_A in teclas, Qt.Key_D in teclas)
    self.jugador.actualizar(dt, dx, dy)
    self.escena.sprite_jugador.sincronizar(self.jugador)
    self.vista.centerOn(self.escena.sprite_jugador)
    self.actualizar_mundo_por_posicion()
```

**Velocidad:** hoy W sola mueve 0.05 en x y 0.05 en y por frame a ~60 FPS, es decir `0.05 × √2 × 60 ≈ 4.2` tiles por segundo. Para que se sienta igual: `VELOCIDAD_JUGADOR = 4.2` (tiles/s).

#### 1.4 El sprite solo dibuja

`Jugador` (en `sprite_jugador.py`) conviene renombrarlo a `SpriteJugador` para no confundirlo con `JugadorLogico`. Pierde `cor_x`/`cor_y` y gana:

```python
def sincronizar(self, jugador):
    self.en_movimiento = jugador.en_movimiento
    self.mirando_izquierda = jugador.mirando_izquierda
    iso_x, iso_y = mundo_a_iso(jugador.x, jugador.y)
    self.setPos(iso_x, iso_y)
    self.setZValue(iso_y + 1)
```

La animación (`QTimer` de 100 ms) se puede quedar como está. Más adelante conviene avanzarla con el mismo `dt` del loop, para tener un solo reloj.

**Lista cuando:** caminar en recto y en diagonal recorre la misma distancia en el mismo tiempo; con el juego a 30 o 60 FPS se avanza lo mismo por segundo; `sprite_jugador.py` ya no tiene `cor_x`.

---

### Fase 2: Generación determinista y coherente (el corazón del proyecto)

**Objetivo:** con la misma semilla, el mundo siempre es el mismo; el terreno forma islas, lagos y costas en vez de tiles sueltos, y los chunks encajan sin costuras.

**Archivos nuevos:** `nucleo/ruido.py`, `nucleo/biomas.py`, `nucleo/chunk.py`, `tests/test_mundo.py`. **Cambia:** `nucleo/mundo.py`, `graficos/escena.py`, `graficos/recursos.py`, `config.py`.

- [ ] `ruido.py`: ruido con semilla, evaluado en coordenadas de mundo.
- [ ] `biomas.py`: tipos de terreno y la función `tipo_tile(x, y, semilla)`.
- [ ] `chunk.py`: clase con los datos de un chunk.
- [ ] `mundo.py`: `GestorMundo` con semilla, que genera usando `tipo_tile`.
- [ ] `recursos.py` y `escena.py` dibujan según el tipo de terreno (con un tile de reserva para los tipos sin sprite).
- [ ] Tests de determinismo.

#### 2.1 La idea clave

Hoy cada chunk se "tira a la suerte". Con ruido coherente, el tipo de un tile depende **solo de `(x, y)` del mundo y de la semilla**: `tipo = f(x, y, semilla)`. Consecuencias:

- No hace falta guardar chunks: si se borran, se regeneran idénticos.
- Los bordes encajan solos, porque el tile `(7, 0)` del chunk A y el `(0, 0)` del chunk B son puntos vecinos de la misma función.
- Se puede preguntar por cualquier tile (útil para bordes y colisiones) sin generar su chunk.

#### 2.2 `ruido.py` (sin dependencias)

Opción A: instalar `opensimplex` (`pip install opensimplex`) y usar `OpenSimplex(semilla).noise2(x, y)`.
Opción B (sin dependencias): *value noise* con un hash entero. Es más simple y suficiente para empezar:

```python
# juego/nucleo/ruido.py
import math

def _hash(ix, iy, semilla):
    """Entero → valor en [-1, 1]. Determinista (no usar hash() de Python: cambia entre ejecuciones)."""
    h = (ix * 374761393 + iy * 668265263 + semilla * 144665) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFF) / 0xFFFF * 2 - 1

def _suavizar(t):
    return t * t * (3 - 2 * t)          # smoothstep: evita "escalones" visibles

def ruido_valor(x, y, semilla):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = _suavizar(x - ix), _suavizar(y - iy)
    a = _hash(ix,     iy,     semilla)
    b = _hash(ix + 1, iy,     semilla)
    c = _hash(ix,     iy + 1, semilla)
    d = _hash(ix + 1, iy + 1, semilla)
    arriba = a + (b - a) * fx
    abajo  = c + (d - c) * fx
    return arriba + (abajo - arriba) * fy          # [-1, 1]

def fbm(x, y, semilla, octavas=4, persistencia=0.5, lacunaridad=2.0):
    """Suma de octavas: formas grandes + detalle pequeño."""
    total, amplitud, frecuencia, normal = 0.0, 1.0, 1.0, 0.0
    for o in range(octavas):
        total += ruido_valor(x * frecuencia, y * frecuencia, semilla + o * 1013) * amplitud
        normal += amplitud
        amplitud *= persistencia
        frecuencia *= lacunaridad
    return total / normal                          # [-1, 1]
```

#### 2.3 `biomas.py`

```python
# juego/nucleo/biomas.py
from enum import IntEnum
from juego.nucleo.ruido import fbm
from juego.config import ESCALA_ALTURA, ESCALA_HUMEDAD

class Terreno(IntEnum):
    AGUA_PROFUNDA = 0
    AGUA = 1
    ARENA = 2
    PASTO = 3
    BOSQUE = 4
    ROCA = 5

def tipo_tile(x, y, semilla):
    altura  = fbm(x * ESCALA_ALTURA,  y * ESCALA_ALTURA,  semilla)
    humedad = fbm(x * ESCALA_HUMEDAD, y * ESCALA_HUMEDAD, semilla + 999)
    if altura < -0.3: return Terreno.AGUA_PROFUNDA
    if altura <  0.0: return Terreno.AGUA
    if altura < 0.05: return Terreno.ARENA
    if altura >  0.6: return Terreno.ROCA
    return Terreno.BOSQUE if humedad > 0.3 else Terreno.PASTO
```

Valores iniciales en `config.py`: `ESCALA_ALTURA = 0.02` (continentes de ~50 tiles) y `ESCALA_HUMEDAD = 0.03`. Ajusta los umbrales a ojo hasta que el mapa se vea bien.

**Ojo:** hoy en el código `0 = agua` y `1 = pasto`. Al pasar a `Terreno` hay que cambiar los números en `recursos.py` y `escena.py`. Mientras solo haya sprites de pasto y agua, `recursos.py` puede mapear `AGUA_PROFUNDA/AGUA → agua` y el resto → pasto.

#### 2.4 `chunk.py` y `mundo.py`

```python
# juego/nucleo/chunk.py
from dataclasses import dataclass, field

@dataclass
class Chunk:
    cx: int
    cy: int
    tiles: list                 # tiles[ly][lx] → Terreno
    modificado: bool = False    # True si el jugador cambió algo (Fase 7: solo estos se guardan)
```

```python
# juego/nucleo/mundo.py
from juego.config import TAMANO_CHUNK, SEMILLA
from juego.nucleo.chunk import Chunk
from juego.nucleo.biomas import tipo_tile

class GestorMundo:
    def __init__(self, semilla=SEMILLA):
        self.semilla = semilla
        self.chunks = {}                         # (cx, cy) → Chunk

    def generar_chunk(self, cx, cy):
        base_x, base_y = cx * TAMANO_CHUNK, cy * TAMANO_CHUNK
        tiles = [[tipo_tile(base_x + lx, base_y + ly, self.semilla)
                  for lx in range(TAMANO_CHUNK)]
                 for ly in range(TAMANO_CHUNK)]
        return Chunk(cx, cy, tiles)

    def obtener_chunk(self, cx, cy):
        if (cx, cy) not in self.chunks:
            self.chunks[(cx, cy)] = self.generar_chunk(cx, cy)
        return self.chunks[(cx, cy)]

    def obtener_entorno(self, centro_cx, centro_cy, radio=1):
        return {(cx, cy): self.obtener_chunk(cx, cy)
                for cx in range(centro_cx - radio, centro_cx + radio + 1)
                for cy in range(centro_cy - radio, centro_cy + radio + 1)}
```

`escena.py` recibe objetos `Chunk` en vez de listas; usa `chunk.tiles`.

#### 2.5 Tests

```python
# tests/test_mundo.py
from juego.nucleo.mundo import GestorMundo
from juego.nucleo.coordenadas import mundo_a_iso, iso_a_mundo, mundo_a_chunk

def test_misma_semilla_mismo_chunk():
    assert GestorMundo(42).generar_chunk(5, -3).tiles == GestorMundo(42).generar_chunk(5, -3).tiles

def test_semillas_distintas_dan_mundos_distintos():
    a = [GestorMundo(1).generar_chunk(i, 0).tiles for i in range(5)]
    b = [GestorMundo(2).generar_chunk(i, 0).tiles for i in range(5)]
    assert a != b

def test_iso_ida_y_vuelta():
    for x, y in [(0, 0), (3.5, -2.25), (-100, 40)]:
        rx, ry = iso_a_mundo(*mundo_a_iso(x, y))
        assert abs(rx - x) < 1e-9 and abs(ry - y) < 1e-9

def test_chunk_con_negativos():
    assert mundo_a_chunk(-0.5, 0) == (-1, 0)
    assert mundo_a_chunk(8.0, 7.99) == (1, 0)
```

Agregar `pytest` a `requirements.txt` y ejecutar con `python -m pytest tests/` desde la raíz.

**Lista cuando:** los tests pasan; al caminar lejos y volver, el terreno es el mismo; no se ven cortes rectos en los bordes de los chunks.

---

### Fase 3: Mundo "casi infinito" con buen rendimiento

**Objetivo:** caminar en una dirección durante minutos sin que crezca la memoria y sin tirones al cruzar chunks.

**Archivos:** `nucleo/mundo.py`, `graficos/escena.py`, `graficos/ventana.py`, `graficos/camara.py`, nuevo `graficos/generador_hilo.py`.

- [ ] Radio de carga según lo que muestra la cámara.
- [ ] Descargar chunks lejanos de la escena y de la memoria.
- [ ] Pre-renderizar cada chunk en un solo `QPixmap`.
- [ ] Generar los datos de los chunks en segundo plano.
- [ ] Capas Z: suelo abajo y fijo; objetos ordenados por la Y de sus pies.

#### 3.1 Qué chunks cargar

En vez del 3×3 fijo, se calculan los chunks que toca la zona visible (si alejas el zoom ves más):

```python
# graficos/ventana.py
rect = self.vista.mapToScene(self.vista.viewport().rect()).boundingRect()
esquinas = [iso_a_mundo(rect.left(), rect.top()), iso_a_mundo(rect.right(), rect.top()),
            iso_a_mundo(rect.left(), rect.bottom()), iso_a_mundo(rect.right(), rect.bottom())]
chunks = [mundo_a_chunk(x, y) for x, y in esquinas]
min_cx = min(c[0] for c in chunks) - 1;  max_cx = max(c[0] for c in chunks) + 1   # +1 de margen
min_cy = min(c[1] for c in chunks) - 1;  max_cy = max(c[1] for c in chunks) + 1
```

Por ser isométrico, el rectángulo de pantalla es un rombo en el mundo; tomar el rectángulo que lo envuelve carga algunos chunks de más en las esquinas, y está bien.

#### 3.2 Descargar

Dos radios para no cargar y descargar el mismo chunk una y otra vez en el borde (*histéresis*):

- **Radio visible** (3.1): se dibujan.
- **Radio de retención** (visible + 2): se mantienen en memoria. Lo que queda fuera se borra de la escena **y** de `GestorMundo.chunks`, salvo si `chunk.modificado` es `True`.

```python
def descargar_lejanos(self, centro_cx, centro_cy, radio):
    for clave in list(self.chunks):
        cx, cy = clave
        lejos = abs(cx - centro_cx) > radio or abs(cy - centro_cy) > radio
        if lejos and not self.chunks[clave].modificado:
            del self.chunks[clave]
```

#### 3.3 Un `QPixmap` por chunk (la mejora más grande)

Hoy son 64 `QGraphicsPixmapItem` por chunk (576 con 3×3). Se pueden pintar los 64 tiles una vez sobre una imagen y poner **un solo item**:

```python
# graficos/escena.py
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

def renderizar_chunk(self, chunk):
    n = TAMANO_CHUNK
    ancho = n * TILE_X                              # rombo de n tiles de ancho
    alto = n * ALTO_SUPERFICIE + GROSOR_TILE
    lienzo = QPixmap(int(ancho), int(alto))
    lienzo.fill(Qt.transparent)
    pintor = QPainter(lienzo)
    origen_x = ancho / 2                            # el tile local (0,0) queda arriba al centro
    for ly in range(n):                             # de atrás hacia adelante: y creciente
        for lx in range(n):
            ix, iy = mundo_a_iso(lx, ly)
            pixmap = self.objetos_graficos.obtener_terreno(chunk.tiles[ly][lx])
            pintor.drawPixmap(int(origen_x + ix - TILE_X / 2), int(iy), pixmap)
    pintor.end()
    item = QGraphicsPixmapItem(lienzo)
    base_x, base_y = mundo_a_iso(chunk.cx * n, chunk.cy * n)
    item.setPos(base_x - origen_x, base_y)
    item.setZValue(Z_SUELO)
    return item
```

Verifica a ojo que los bordes entre chunks quedan alineados (si hay una línea de 1 píxel, revisa los `int()` y usa `QPointF`).

#### 3.4 Generación en segundo plano

Regla de Qt: **en otro hilo no se puede crear `QPixmap` ni tocar la escena.** Sí se puede calcular los datos (`generar_chunk` del núcleo, que es Python puro) y también pintar sobre `QImage`.

```python
# graficos/generador_hilo.py
from PyQt5.QtCore import QObject, QRunnable, pyqtSignal

class Senales(QObject):
    chunk_listo = pyqtSignal(object)        # emite un Chunk

class TareaChunk(QRunnable):
    def __init__(self, mundo, cx, cy, senales):
        super().__init__()
        self.mundo, self.cx, self.cy, self.senales = mundo, cx, cy, senales
    def run(self):
        self.senales.chunk_listo.emit(self.mundo.generar_chunk(self.cx, self.cy))
```

En `ventana.py`: `QThreadPool.globalInstance().start(TareaChunk(...))` para cada chunk que falta, y conectar `chunk_listo` a un método que lo guarde en el mundo y lo dibuje (eso corre en el hilo principal). Lleva un `set` de chunks "pedidos" para no pedir dos veces el mismo. Haz esto **al final** de la fase: si 3.3 basta para que no haya tirones, puede esperar.

#### 3.5 Capas Z

En `config.py`: `Z_SUELO = -1_000_000`. Todo el suelo usa ese Z; el jugador, los árboles y los enemigos usan `Z = iso_y` de sus pies. Así un árbol tapa al jugador cuando el jugador está detrás, y nunca el suelo tapa a nadie.

**Lista cuando:** caminar 5 minutos en una dirección mantiene la memoria estable (Administrador de tareas); el número de items en la escena (`len(self.escena.items())`) se mantiene acotado; no hay tirones al cruzar chunks.

---

### Decisión antes de la Fase 4: ¿qué perspectiva y qué assets?

Las transiciones de terreno y los objetos necesitan sprites dibujados para la perspectiva del juego. Hay dos caminos:

| | **A. Seguir isométrico** | **B. Cambiar a top-down** |
|---|---|---|
| Assets | Conseguir un pack isométrico con bordes de agua/pasto (hay packs CC0 gratuitos) y un personaje isométrico | Usar *Tiny Swords* completo (terreno, árboles, edificios y unidades ya combinan) |
| Código | Nada cambia | Solo cambian `mundo_a_iso`/`iso_a_mundo` en `coordenadas.py` (pasan a `x * TILE, y * TILE`) y el mapeo de WASD en `entrada.py` (W = `(0, -1)`, etc.) |
| Ventaja | Es el objetivo original | Muchos assets coherentes de inmediato |

Gracias a la Fase 0 (una sola fórmula en `coordenadas.py`), cambiar de perspectiva es barato. Decide antes de dibujar bordes u objetos.

- [ ] Decisión tomada y anotada en el Registro de cambios.

---

### Fase 4: Transiciones de terreno (autotiling)

**Objetivo:** que la costa entre agua y pasto tenga borde, en vez de un corte recto entre rombos.

**Archivos:** nuevo `nucleo/autotiling.py`, `graficos/recursos.py`, `graficos/escena.py`.

- [ ] Calcular una *bitmask* de 4 vecinos para cada tile de tierra.
- [ ] Cargar los sprites de borde en `recursos.py`, indexados por máscara.
- [ ] Dibujar el borde encima del tile base al pre-renderizar el chunk.

```python
# juego/nucleo/autotiling.py
from juego.nucleo.biomas import tipo_tile, Terreno

ES_AGUA = {Terreno.AGUA, Terreno.AGUA_PROFUNDA}

def mascara_costa(x, y, semilla):
    """Bit encendido = el vecino en esa dirección es agua. 16 combinaciones (0..15)."""
    m = 0
    if tipo_tile(x, y - 1, semilla) in ES_AGUA: m |= 1   # norte
    if tipo_tile(x + 1, y, semilla) in ES_AGUA: m |= 2   # este
    if tipo_tile(x, y + 1, semilla) in ES_AGUA: m |= 4   # sur
    if tipo_tile(x - 1, y, semilla) in ES_AGUA: m |= 8   # oeste
    return m
```

Como `tipo_tile` funciona en cualquier punto del mundo, los vecinos de otro chunk se consultan sin cargarlo (gracias a la Fase 2). Guarda la máscara en el `Chunk` al generarlo (`chunk.mascaras[ly][lx]`) para no recalcularla al dibujar. Si el pack trae 47 variantes (con esquinas), se usa la versión de 8 vecinos con la misma idea.

**Lista cuando:** la costa se ve continua, también justo en el borde entre dos chunks.

---

### Fase 5: Objetos, decoración y colisiones

**Objetivo:** árboles y rocas repartidos de forma natural y determinista; el jugador no atraviesa agua ni objetos.

**Archivos:** nuevo `nucleo/objetos.py`, nuevo `nucleo/colisiones.py`, `nucleo/chunk.py`, `nucleo/entidades/jugador.py`, nuevo `graficos/sprite_objeto.py`.

- [ ] Colocar objetos de forma determinista.
- [ ] Dibujar objetos como items separados, con Z por la Y de los pies.
- [ ] Definir qué es caminable.
- [ ] Resolver las colisiones del jugador en el núcleo.

#### 5.1 Colocar objetos

Cuadrícula con desplazamiento aleatorio (*jittered grid*): cada celda de 3×3 tiles tiene como mucho un objeto, en una posición que decide el hash. Es determinista, rápido y evita que los objetos se amontonen (parecido a Poisson, pero mucho más simple):

```python
# juego/nucleo/objetos.py
from juego.nucleo.ruido import _hash
from juego.nucleo.biomas import tipo_tile, Terreno

CELDA = 3

def objetos_en_celda(celda_x, celda_y, semilla):
    tx = celda_x * CELDA + int((_hash(celda_x, celda_y, semilla + 7) + 1) / 2 * CELDA) % CELDA
    ty = celda_y * CELDA + int((_hash(celda_x, celda_y, semilla + 8) + 1) / 2 * CELDA) % CELDA
    terreno = tipo_tile(tx, ty, semilla)
    suerte = _hash(tx, ty, semilla + 9)
    if terreno == Terreno.BOSQUE and suerte > -0.2: return ("arbol", tx, ty)
    if terreno == Terreno.PASTO and suerte > 0.7:   return ("arbol", tx, ty)
    if terreno == Terreno.ROCA and suerte > 0.3:    return ("roca", tx, ty)
    return None
```

Agrega a `Chunk` dos campos nuevos: `objetos: list = field(default_factory=list)` y `tiles_ocupados: set = field(default_factory=set)` (los tiles que bloquea cada objeto). `GestorMundo.generar_chunk` recorre las celdas que caen dentro del chunk y los llena.Si el jugador tala un árbol, se borra de `chunk.objetos` y de `chunk.tiles_ocupados`, y se marca `chunk.modificado = True`.

#### 5.2 Colisiones

```python
# juego/nucleo/colisiones.py
NO_CAMINABLE = {Terreno.AGUA, Terreno.AGUA_PROFUNDA}

def es_caminable(mundo, tx, ty):
    chunk = mundo.obtener_chunk(*tile_a_chunk(tx, ty))
    lx, ly = tile_a_local(tx, ty)
    return chunk.tiles[ly][lx] not in NO_CAMINABLE and (tx, ty) not in chunk.tiles_ocupados
```

En `JugadorLogico.actualizar`, mover **primero en x y después en y**, comprobando cada eje por separado. Si un eje choca, se cancela solo ese eje; así el jugador "resbala" por las paredes en vez de quedarse pegado:

```python
nuevo_x = self.x + dir_x * paso
if es_caminable(mundo, *mundo_a_tile(nuevo_x, self.y)):
    self.x = nuevo_x
nuevo_y = self.y + dir_y * paso
if es_caminable(mundo, *mundo_a_tile(self.x, nuevo_y)):
    self.y = nuevo_y
```

Para eso `actualizar` recibe el mundo (o una función `es_caminable`). Más adelante se puede usar un radio de colisión del jugador (por ejemplo, 0.3 tiles) comprobando sus 4 esquinas en vez de un solo punto.

**Lista cuando:** el jugador no entra al agua ni atraviesa árboles; se desliza por las costas en diagonal; los árboles aparecen en el mismo lugar con la misma semilla.

---

### Fase 6: Primer enemigo y combate

**Objetivo:** cumplir los puntos 4 y 5 del `README.md`: un enemigo que persigue al jugador y un sistema de combate simple.

**Archivos:** nuevo `nucleo/entidades/entidad.py`, nuevo `nucleo/entidades/enemigo.py`, nuevo `nucleo/combate.py`, nuevo `graficos/sprite_enemigo.py`.

- [ ] Clase base `Entidad` (posición, vida, velocidad, `actualizar(dt)`), de la que heredan `JugadorLogico` y `Enemigo`.
- [ ] `Enemigo` con una máquina de estados simple: `QUIETO` → `PERSIGUIENDO` (si el jugador está a menos de N tiles) → `ATACANDO` (si está a menos de 1 tile) → vuelve a `QUIETO` si se aleja.
- [ ] El enemigo usa las mismas colisiones que el jugador (Fase 5).
- [ ] `combate.py`: `atacar(atacante, objetivo)` resta vida si está en rango y si el *cooldown* del atacante terminó (se mide con `dt`, no con `QTimer`).
- [ ] Tecla de ataque (por ejemplo, espacio) → `jugador.atacar()`; animación de ataque en el sprite.
- [ ] Barra de vida simple (`QGraphicsRectItem` encima del sprite) y muerte (el enemigo desaparece; el jugador reaparece en `(0, 0)`).
- [ ] La lista de entidades vive en el mundo (`mundo.entidades`), y el loop llama `actualizar(dt)` en todas.

```python
# juego/nucleo/entidades/entidad.py
class Entidad:
    def __init__(self, x, y, vida, velocidad):
        self.x, self.y = x, y
        self.vida = self.vida_maxima = vida
        self.velocidad = velocidad
        self.tiempo_hasta_ataque = 0.0

    @property
    def viva(self):
        return self.vida > 0

    def actualizar(self, dt, mundo):
        self.tiempo_hasta_ataque = max(0.0, self.tiempo_hasta_ataque - dt)
```

**Lista cuando:** el enemigo persigue, rodea el agua (o al menos no la cruza), ataca con un ritmo fijo, y el jugador puede matarlo.

---

### Fase 7: Persistencia y extras

- [ ] **Semilla configurable:** al iniciar, leer `guardado/mundo.json` (`{"semilla": 12345}`); si no existe, crear una semilla aleatoria y guardarla.
- [ ] **Guardar solo lo modificado:** los chunks con `modificado = True` se guardan agrupados por región (32×32 chunks) en `guardado/regiones/r_{rx}_{ry}.json`, con solo las diferencias (por ejemplo, objetos quitados). Al generar un chunk, se aplica su diferencia si existe.
- [ ] **Guardar al jugador:** posición y vida en `mundo.json`.
- [ ] **Ciclo día/noche:** un `QGraphicsRectItem` del tamaño de la vista, encima de todo, con color negro-azulado y opacidad según la hora del juego (avanza con `dt`).
- [ ] **Elevación:** usar la altura del ruido para dibujar tiles más arriba (restar a `iso_y`) y acantilados.
- [ ] **NPCs** pacíficos reutilizando `Entidad`.

Agregar `guardado/` al `.gitignore`.

---

## 5. Cómo verificar cada fase

| Fase | Prueba |
|---|---|
| 0 | `python main.py` desde la raíz **y** desde otra carpeta; la consola queda limpia al caminar; `git status` sin `.pyc`. |
| 1 | Cronometrar 3 segundos en recto y en diagonal: misma distancia. |
| 2 | `python -m pytest tests/` pasa; caminar lejos y volver muestra el mismo terreno; no hay costuras entre chunks. |
| 3 | 5 minutos caminando: memoria estable y `len(escena.items())` acotado; sin tirones. |
| 4 | La costa es continua, también en los bordes de chunk. |
| 5 | No se cruza agua ni objetos; mismos árboles con la misma semilla. |
| 6 | Se puede ganar y perder una pelea contra un enemigo. |
| 7 | Cerrar y abrir el juego mantiene el mundo, la posición y los cambios. |

---

## 6. Registro de cambios

| Fecha | Cambio | Fase |
|---|---|---|
| 2026-12-07 | Revisión inicial y creación de este documento | — |
| 2026-12-07 | Corrección de `sys.excepthook` en `main.py` | 0 |
| 2026-12-07 | Reorganización a `juego/` (`config`, `nucleo`, `graficos`), `assets/` y `herramientas/`; solo cambiaron imports y rutas de imágenes. Los dos `parametros.py` quedaron en `juego/config.py`. `.gitignore` y `requirements.txt` creados | 0 |
| 2026-12-07 | Documento actualizado a la estructura nueva; hoja de ruta detallada por fase y nueva Fase 6 (enemigo y combate) según el `README.md` | — |
| 2026-12-08 | Fase 0: rutas absolutas en `config.py` (y error claro si una imagen no carga); `nucleo/coordenadas.py` usado en `escena.py`, `sprite_jugador.py` y `ventana.py` (adiós al `9` mágico: ahora `GROSOR_TILE`); sin prints; cámara con `NoDrag`, sin antialiasing, con `StrongFocus`; código muerto borrado (`VELOCIDAD_CAMARA`, `senal_mover_camara`, imports sin uso, escalado comentado, indentación de `chunks_dibujados`); `README.md` actualizado. Probado desde la raíz y desde `assets/` | 0 |
