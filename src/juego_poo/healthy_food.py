"""Comida sana: al cogerla, suma puntos."""

import pygame

from .item import Item
from .player import Player


class HealthyFood(Item):
    """Pez dorado: la comida favorita de la nutria. Da puntos al cogerlo."""

    __COLOR = (255, 170, 50)  # naranja dorado (cuerpo), a juego con las estrellas
    __FIN_COLOR = (230, 110, 30)  # naranja oscuro (cola y aleta)
    __BELLY_COLOR = (255, 225, 140)  # tripa clara
    __EYE_COLOR = (255, 255, 255)
    __PUPIL_COLOR = (0, 0, 0)

    def __init__(self, x: float, y: float, points: int = 10) -> None:
        super().__init__(x, y, self.__COLOR)
        self.__points: int = points

    def apply_effect(self, player: Player) -> int:
        return self.__points

    def draw(self, surface: pygame.Surface) -> None:
        """Sobrescribe Item.draw(): dibuja un pececito mirando a la derecha."""
        r = self.rect
        cy = r.centery

        # 1. Cola: un triángulo a la izquierda.
        tail = [(r.left, cy - 8), (r.left, cy + 8), (r.left + 9, cy)]
        pygame.draw.polygon(surface, self.__FIN_COLOR, tail)

        # 2. Cuerpo ovalado y tripa más clara.
        body = pygame.Rect(r.left + 6, cy - 9, r.width - 6, 18)
        pygame.draw.ellipse(surface, self._color, body)
        belly = pygame.Rect(body.left + 5, cy + 1, body.width - 10, 6)
        pygame.draw.ellipse(surface, self.__BELLY_COLOR, belly)

        # 3. Aleta de arriba.
        fin = [(body.centerx - 5, body.top + 2), (body.centerx + 3, body.top + 2), (body.centerx - 3, body.top - 4)]
        pygame.draw.polygon(surface, self.__FIN_COLOR, fin)

        # 4. Ojo cerca de la cabeza (a la derecha).
        eye = (body.right - 6, cy - 2)
        pygame.draw.circle(surface, self.__EYE_COLOR, eye, 3)
        pygame.draw.circle(surface, self.__PUPIL_COLOR, eye, 1)
