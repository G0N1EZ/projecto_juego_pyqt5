# Proceso Creativo de RPG en PyQt5

## Logs
- 23/12/2025: Inicialmente tengo la idea de hacer el RPG en python ocupando PyQt5, se que probablemente no es lo mejor ni es lo mas rapido, pero creo que puedo aprender más cosas valiosas haciendolo de esta manera. Ejemplo de esto es movimiento y colocacion manual de pixeles en pantalla. Estoy intentando aprender lo más posible haciendo este projecto por lo que tampoco estoy ocupando mucho herramientas IA. La idea es afirmar y profundizar mis conocimientos de progra avanzada. Respecto a el juego mismo todavia no decido nada, simplemente estoy probando conceptos fundamentales para ver que funciona, de esta manera comienzo intentado entender como puedo mover a un personaje en pantalla y generar coalisiones de objetos. tengo pensado hacer una ventana simple de prueba y un personaje con un sprite donde pueda colocar ciertos obstaculos y generar coalisiones.

-24/12/2025 1:27 am: me di cuenta que tenia mal la aproximacion, empece a ocupar entonces los metodos especializados de pyqt5 que se usan para configurar un espacio 2d. logre hacer un espacio negro y un sprite que se mueve con wasd. Lo proximo seria revisar coalisiones y mejorar la interaccion del sprite.

-18/1/2026 16:43 pm: empezamos a agregar a un enemigo en el juego y a hacer la logica de coalisiones, el enemigo por ahora es solo un obstaculo, una vez desarrollada la implementacion de la coalicion  entre dos cosas podemos lograr hacer un arma y pasarle un hitbox.

-15/03/2026 19:40 pm: He decidido reiniciar este projecto y empezar de nuevo a programar desde 0 un juego de mapa infinito procedimental y punto de vista 3d isometrico.
para esto vamos a ocupar principalmente a la hora de procesar objetos 2d a 3d las siguientes formulas del mapa:


## Tareas por hacer (lo mas cercano)
1. movimiento del jugador y sprite (actualmente)
2. objetos en mapa y orden.
3. coalisiones
4. 1 enemigo
5. Sistema de combate
6. ...

## Cómo ejecutar
```
pip install -r requirements.txt
python main.py
```
Se puede ejecutar desde cualquier carpeta: las rutas de las imágenes se calculan desde `juego/config.py`.

## Estructura del proyecto
```
projecto_juego_pyqt5/
├── main.py                 # punto de entrada
├── requirements.txt
├── assets/                 # solo imágenes (terreno, personajes, TinySwords)
├── herramientas/           # programas aparte (cortador de sprites), no se importan desde el juego
└── juego/
    ├── config.py           # todos los parámetros y rutas (única fuente de "números mágicos")
    ├── nucleo/             # lógica pura, NUNCA importa PyQt5
    │   ├── coordenadas.py  # única fórmula isométrica y conversiones mundo/tile/chunk
    │   ├── mundo.py        # MapaProcedimental: genera los chunks
    │   └── entidades/      # lógica de jugador, enemigos... (Fase 1 en adelante)
    └── graficos/           # todo lo que usa PyQt5
        ├── ventana.py      # VentanaJuego: orquesta y corre el game loop (QTimer 16 ms)
        ├── escena.py       # MapaVisual: dibuja los chunks como tiles isométricas
        ├── camara.py       # VistaJugador: zoom y registro del teclado
        ├── recursos.py     # GestorActivos: recorta las tiles de la hoja de sprites
        └── sprite_jugador.py  # Jugador: sprite animado
```

**Regla principal:** el núcleo decide y los gráficos dibujan. `nucleo/` no conoce PyQt5; `graficos/` lee el estado del núcleo.

La revisión completa, las reglas de arquitectura y la hoja de ruta por fases están en [`REVISION_Y_HOJA_DE_RUTA.md`](REVISION_Y_HOJA_DE_RUTA.md).

12-12-2026: decidi arreglar el sistema de coordenadas, para unificar todo el cambio desde funciones centralizadas. En el mismo modulo de ```coordenadas.py``` estan los cambios:

- ```mundo_a_iso(x,y)```:  entrega la posición logica de la cuadricula local y la traduce a la posición de los pixeles en pantalla para una vista isometrica.
- ```iso_a_mundo(ix,iy)```: Hace la conversión revera a la anterior.
- ```mundo_a_tile(tx,ty)```: recibe la ubicacion del mundo logica, y devuelve la casilla donde se encuentra esa ubicacion, dado que hay mucha distancia entre casilla y casilla. Las casillas son en sí la cuadricula que permite pintar el mundo de forma más facil y reconocible para el jugador.
- ```tile_a_chunk(tx,ty)```: Se usa para a partir de la ubicacion de la casilla saber en que chunk esta ubicado el jugador.
- ```tile_a_local(tx,ty)```: recibe una casilla y retorna su posición relativa dentro del chunk en el que se encuentra. La posicion dentro de el chunk siempre es de o a 7 porque hay 8 casillas por chunk. Notar que en python % con negativos da positivos.
-```mundo_a_chunk```: recibe una posicion float relativa del mundo y devuelve el chunk donde se encuentra ese punto, como alternatva a la conversion isometrica normal o a pasar por tile.