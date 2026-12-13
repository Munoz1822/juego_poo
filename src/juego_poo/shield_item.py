"""Escudo: al cogerlo, recarga el escudo del jugador."""

import pygame

from .item import Item
from .player import Player


class ShieldItem(Item):
    """Mini poción de escudo: un frasquito azul que recarga el escudo."""

    __COLOR = (70, 170, 255)  # azul celeste (el líquido)
    __GLASS_COLOR = (200, 235, 255)  # cristal del frasco
    __CORK_COLOR = (150, 100, 60)  # tapón marrón
    __SHINE_COLOR = (255, 255, 255)  # brillo

    def __init__(self, x: float, y: float, shield_amount: int = 25) -> None:
        super().__init__(x, y, self.__COLOR)
        self.__shield_amount: int = shield_amount

    def apply_effect(self, player: Player) -> int:
        player.recharge_shield(self.__shield_amount)
        return 0  # no da puntos

    def draw(self, surface: pygame.Surface) -> None:
        """Sobrescribe Item.draw(): dibuja un frasquito de poción azul."""
        r = self.rect
        cx = r.centerx
        bottom_radius = r.width // 2 - 3  # la parte redonda del frasco
        bottom_center = (cx, r.bottom - bottom_radius - 1)

        # 1. Cuello del frasco y tapón.
        neck = pygame.Rect(0, 0, 8, 9)
        neck.midbottom = (cx, bottom_center[1] - bottom_radius + 3)
        pygame.draw.rect(surface, self.__GLASS_COLOR, neck)
        cork = pygame.Rect(0, 0, 10, 5)
        cork.midbottom = neck.midtop
        pygame.draw.rect(surface, self.__CORK_COLOR, cork, border_radius=2)

        # 2. Cuerpo: cristal claro y dentro el líquido azul.
        pygame.draw.circle(surface, self.__GLASS_COLOR, bottom_center, bottom_radius)
        pygame.draw.circle(surface, self._color, bottom_center, bottom_radius - 2)

        # 3. Brillo pequeño arriba a la izquierda (parece de cristal).
        shine = (bottom_center[0] - 4, bottom_center[1] - 4)
        pygame.draw.circle(surface, self.__SHINE_COLOR, shine, 2)
