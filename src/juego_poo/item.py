"""Clase abstracta para todo lo que cae del cielo.

Item hereda de GameObject. Todos los objetos que caen hacen lo mismo
(caer, saber si han salido de la pantalla y dibujarse), pero cada uno tiene
un efecto distinto sobre el jugador. Por eso apply_effect() es abstracto:
lo implementan HealthyFood, Germ y ShieldItem.
"""

from abc import abstractmethod

import pygame

from .game_object import GameObject
from .player import Player
from .settings import Settings


class Item(GameObject):
    """Objeto que cae y produce un efecto al tocar al jugador."""

    def __init__(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        size: int = 30,
        speed: float = 3.0,
    ) -> None:
        super().__init__(x, y, size, size, speed)
        self._color = color  # cada hija elige su color

    def fall(self) -> None:
        """Baja el objeto según su velocidad. Se llama en cada fotograma."""
        self._y += self._speed
        self._update_rect()

    def is_off_screen(self) -> bool:
        """True si ya ha pasado por debajo de la ventana."""
        return self.rect.top > Settings.SCREEN_HEIGHT

    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja un círculo del color del objeto."""
        pygame.draw.ellipse(surface, self._color, self.rect)

    @abstractmethod
    def apply_effect(self, player: Player) -> int:
        """Aplica el efecto al jugador y devuelve los puntos que suma."""
