"""Estados posibles del juego.

En el UML, GameState es una «enumeration». En Python se representa con
Enum: cada estado es un valor fijo con nombre, y así evitamos usar cadenas
de texto como "menu" que se pueden escribir mal.

Ejemplo del problema que evita:
    estado = "plaing"            # error de escritura: Python NO avisa
    estado = GameState.PLAING    # error de escritura: Python SÍ avisa

El juego siempre está en UNO de estos tres estados, y Game decide qué hacer
(qué teclas escuchar, qué dibujar) según el estado actual:

    MENU ──ESPACIO──> PLAYING ──vida llega a 0──> GAME_OVER
                         ^                            │
                         └──────────ESPACIO───────────┘
"""

# Enum: la clase base de Python para crear enumeraciones.
# auto(): le pone a cada estado un número automáticamente (1, 2, 3...).
#         No nos importa qué número es; solo que sean distintos.
from enum import Enum, auto


class GameState(Enum):
    """Pantalla o fase en la que se encuentra el juego."""

    MENU = auto()  # pantalla inicial, esperando a que se pulse ESPACIO
    PLAYING = auto()  # partida en curso: el jugador se mueve y caen objetos
    GAME_OVER = auto()  # el jugador ha perdido toda la vida

    # Cómo se usa desde Game:
    #     self.__game_state = GameState.MENU
    #     if self.__game_state == GameState.PLAYING: ...
