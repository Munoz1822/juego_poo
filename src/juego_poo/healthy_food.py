"""Comida sana: al cogerla, suma puntos."""

from .item import Item
from .player import Player


class HealthyFood(Item):
    """Objeto verde que da puntos al jugador."""

    __COLOR = (60, 180, 75)  # verde

    def __init__(self, x: float, y: float, points: int = 10) -> None:
        super().__init__(x, y, self.__COLOR)
        self.__points: int = points

    def apply_effect(self, player: Player) -> int:
        return self.__points
