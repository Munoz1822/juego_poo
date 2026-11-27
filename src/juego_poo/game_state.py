"""Estados posibles del juego.

En el UML, GameState es una «enumeration». En Python se representa con
Enum: cada estado es un valor fijo con nombre, y así evitamos usar cadenas
de texto como "menu" que se pueden escribir mal.
"""

from enum import Enum, auto


class GameState(Enum):
    """Pantalla o fase en la que se encuentra el juego."""

    MENU = auto()  # pantalla inicial, esperando a empezar
    PLAYING = auto()  # partida en curso
    GAME_OVER = auto()  # el jugador ha perdido toda la vida
