"""Germen: al tocarlo, el jugador pierde vida (o escudo)."""

from .item import Item
from .player import Player
from .settings import Settings


class Germ(Item):
    """Objeto rojo que hace daño al jugador."""

    __COLOR = (220, 50, 50)  # rojo

    def __init__(
        self,
        x: float,
        y: float,
        damage: int = 20,
        speed: float = Settings.GERM_BASE_SPEED,
    ) -> None:
        # speed lo decide ItemSpawner: va subiendo cuanto más dura la partida.
        super().__init__(x, y, self.__COLOR, speed=speed)
        self.__damage: int = damage

    def apply_effect(self, player: Player) -> int:
        player.take_damage(self.__damage)
        return 0  # no da puntos
