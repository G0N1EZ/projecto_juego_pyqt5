from pathlib import Path

# rutas base: se calculan desde la ubicacion de este archivo,
# asi el juego arranca desde cualquier carpeta
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent   # juego/config.py -> raiz
CARPETA_ASSETS = RAIZ_PROYECTO / "assets"

# parametros ventana grafica
DIMENSION_X = 800
DIMENSION_Y = 600


# parametros mapa visual
TILE_X = 105  # El ancho exacto al que escalas en GestorSprites
TILE_Y = 71  # La mitad perfecta para isometría
TAMANO_CHUNK = 8
GROSOR_TILE = 9  # pixeles del borde inferior del sprite que no son superficie
ALTO_SUPERFICIE = TILE_Y - GROSOR_TILE  # 62



# parametros camara
NIVEL_ZOOM = 1.0
FACTOR_ZOOM = 1.15

# parametros de cortado de imagen
RUTA_IMAGEN = str(CARPETA_ASSETS / "terreno" / "sprites_basicos.png")

COORDENADA_IMAGEN_PASTO_X = 6
COORDENADA_IMAGEN_PASTO_Y = 11
ANCHO_TYLE_PASTO = 105
ALTO_TYLE_PASTO = 71

COORDENADA_IMAGEN_AGUA_X = 1061
COORDENADA_IMAGEN_AGUA_Y = 11
ANCHO_TYLE_AGUA = 105
ALTO_TYLE_AGUA = 71

# JUGADOR
RUTA_SPRITE_JUGADOR = str(CARPETA_ASSETS / "personajes" / "Pawn_Run.png")
VELOCIDAD_JUGADOR = 0.05 # Velocidad de movimiento lógico por frame
