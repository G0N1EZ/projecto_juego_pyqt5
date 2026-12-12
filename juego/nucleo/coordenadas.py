'''
Unico lugar donde se convierten coordenadas entre sistemas:
mundo (x, y) -> tile (tx, ty) -> chunk (cx, cy) / local (lx, ly), y mundo <-> iso (pixeles de la escena).
Sin PyQt5: se puede probar sin abrir ventanas.
'''
import math
from juego.config import TILE_X, ALTO_SUPERFICIE, TAMANO_CHUNK

MEDIO_X = TILE_X / 2
MEDIO_Y = ALTO_SUPERFICIE / 2


def mundo_a_iso(x, y):
    return (x - y) * MEDIO_X, (x + y) * MEDIO_Y


def iso_a_mundo(ix, iy):
    a = ix / MEDIO_X  # = x - y
    b = iy / MEDIO_Y  # = x + y
    return (a + b) / 2, (b - a) / 2


def mundo_a_tile(x, y):
    # floor y no int(): int(-0.5) da 0 y debe dar -1
    return math.floor(x), math.floor(y)


def tile_a_chunk(tx, ty):
    return tx // TAMANO_CHUNK, ty // TAMANO_CHUNK


def tile_a_local(tx, ty):
    return tx % TAMANO_CHUNK, ty % TAMANO_CHUNK  # en Python, % con negativos da 0..7


def mundo_a_chunk(x, y):
    return tile_a_chunk(*mundo_a_tile(x, y))
