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
    __OUTLINE_COLOR = (120, 50, 10)  # marrón oscuro: contorno para que destaque

    def __init__(self, x: float, y: float, points: int = 10) -> None:
        super().__init__(x, y, self.__COLOR)
        self.__points: int = points

    def apply_effect(self, player: Player) -> int:
        return self.__points

    def draw(self, surface: pygame.Surface) -> None:
        """Sobrescribe Item.draw(): dibuja un pez que ocupa todo su rect.

        El dibujo llena el cuadrado de colisión (self.rect), así lo que ves
        es justo lo que choca con la nutria.
        """
        r = self.rect
        cy = r.centery
        outline = self.__OUTLINE_COLOR

        # 1. Cola: triángulo pegado al borde izquierdo, de arriba a abajo.
        tail = [(r.left, r.top + 3), (r.left, r.bottom - 3), (r.left + 11, cy)]
        pygame.draw.polygon(surface, self.__FIN_COLOR, tail)
        pygame.draw.polygon(surface, outline, tail, 2)

        # 2. Cuerpo: óvalo que llega hasta el borde derecho y casi arriba/abajo.
        body = pygame.Rect(r.left + 7, r.top + 3, r.width - 7, r.height - 6)
        pygame.draw.ellipse(surface, self._color, body)
        belly = pygame.Rect(body.left + 5, cy + 2, body.width - 10, body.height // 2 - 4)
        pygame.draw.ellipse(surface, self.__BELLY_COLOR, belly)
        pygame.draw.ellipse(surface, outline, body, 2)  # contorno oscuro

        # 3. Ojo grande cerca de la cabeza (a la derecha).
        eye = (body.right - 7, cy - 3)
        pygame.draw.circle(surface, self.__EYE_COLOR, eye, 4)
        pygame.draw.circle(surface, self.__PUPIL_COLOR, (eye[0] + 1, eye[1]), 2)
