"""Clase base de todos los objetos que aparecen en pantalla.

En el UML, GameObject es abstracta: no se dibuja nada "genérico", sino que
sus hijas (Player e Item) deciden cómo se dibujan. Por eso draw() es un
método abstracto.

Visibilidad del UML en Python:
    #  protegido -> un guion bajo (_x, _y, _speed)
    +  público   -> sin guion (rect, draw)
"""

from abc import ABC, abstractmethod

import pygame


class GameObject(ABC):
    """Objeto con posición, velocidad y un rectángulo para colisiones."""

    def __init__(
        self, x: float, y: float, width: int, height: int, speed: float
    ) -> None:
        self._x: float = x
        self._y: float = y
        self._speed: float = speed
        # El rectángulo de Pygame sirve para dibujar y detectar colisiones.
        self.rect: pygame.Rect = pygame.Rect(int(x), int(y), width, height)

    def _update_rect(self) -> None:
        """Copia la posición (_x, _y) al rectángulo tras moverse."""
        self.rect.x = int(self._x)
        self.rect.y = int(self._y)

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja el objeto en la superficie. Cada hija lo implementa."""
