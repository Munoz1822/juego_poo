"""Escudo: al cogerlo, recarga el escudo del jugador."""

from .item import Item
from .player import Player


class ShieldItem(Item):
    """Objeto amarillo que recarga el escudo."""

    __COLOR = (250, 210, 60)  # amarillo

    def __init__(self, x: float, y: float, shield_amount: int = 25) -> None:
        super().__init__(x, y, self.__COLOR)
        self.__shield_amount: int = shield_amount

    def apply_effect(self, player: Player) -> int:
        player.recharge_shield(self.__shield_amount)
        return 0  # no da puntos
