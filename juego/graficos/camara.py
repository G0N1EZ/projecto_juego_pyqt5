from PyQt5.QtGui import QKeyEvent, QWheelEvent, QPainter
from PyQt5.QtWidgets import QGraphicsView
from PyQt5.QtCore import Qt
from juego.config import NIVEL_ZOOM, FACTOR_ZOOM


class VistaJugador(QGraphicsView):
    def __init__(self, escena):
        super().__init__(escena)
        self.escena = escena
        self.zoom_camara = NIVEL_ZOOM
        # pixel art nitido: sin suavizado al escalar con el zoom
        self.setRenderHint(QPainter.SmoothPixmapTransform, False)
        self.setBackgroundBrush(Qt.darkGray)

        # configuraciones de camara
        self.setDragMode(QGraphicsView.NoDrag)  # la camara la mueve el jugador, no el raton
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.setFocusPolicy(Qt.StrongFocus)  # siempre recibe el teclado
        self.teclas_presionadas = set()

    def wheelEvent(self, event: QWheelEvent | None) -> None:
        if event.angleDelta().y() > 0:
            self.scale(FACTOR_ZOOM, FACTOR_ZOOM)
        elif event.angleDelta().y() < 0:
            self.scale(1/FACTOR_ZOOM, 1/FACTOR_ZOOM)

    def keyPressEvent(self, event: QKeyEvent | None) -> None:
        self.teclas_presionadas.add(event.key())

    def keyReleaseEvent(self, event: QKeyEvent | None) -> None:
        if event.key() in self.teclas_presionadas:
            self.teclas_presionadas.remove(event.key())
