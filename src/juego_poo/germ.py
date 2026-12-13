"""Germen: al tocarlo, el jugador pierde vida (o escudo)."""

import math

import pygame

from .item import Item
from .player import Player
from .settings import Settings


class Germ(Item):
    """Virus rojo con pinchos y cara de enfadado que hace daño al jugador."""

    __COLOR = (220, 50, 50)  # rojo (cuerpo)
    __SPIKE_COLOR = (150, 20, 30)  # rojo oscuro (pinchos y contorno)
    __EYE_COLOR = (255, 255, 255)
    __PUPIL_COLOR = (0, 0, 0)
    __SPIKES = 8  # número de pinchos alrededor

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

    def draw(self, surface: pygame.Surface) -> None:
        """Sobrescribe Item.draw(): en vez de un círculo liso, un virus.

        Esto es polimorfismo: Game llama a item.draw() sin saber que es un
        germen, y cada clase se dibuja a su manera.
        """
        cx, cy = self.rect.center
        radius = self.rect.width // 2 - 4  # cuerpo (deja sitio a los pinchos)

        # 1. Pinchos: líneas que salen del centro hacia fuera, con una
        #    bolita en la punta. math.cos/sin dan la dirección de cada uno.
        for i in range(self.__SPIKES):
            angle = 2 * math.pi * i / self.__SPIKES
            tip = (cx + math.cos(angle) * (radius + 4), cy + math.sin(angle) * (radius + 4))
            pygame.draw.line(surface, self.__SPIKE_COLOR, (cx, cy), tip, 3)
            pygame.draw.circle(surface, self.__SPIKE_COLOR, tip, 2)

        # 2. Cuerpo redondo con contorno oscuro.
        pygame.draw.circle(surface, self._color, (cx, cy), radius)
        pygame.draw.circle(surface, self.__SPIKE_COLOR, (cx, cy), radius, 1)

        # 3. Ojos (blanco + pupila) y cejas de enfadado.
        for side in (-1, 1):  # -1 = ojo izquierdo, 1 = ojo derecho
            ex = cx + side * 4
            pygame.draw.circle(surface, self.__EYE_COLOR, (ex, cy - 1), 3)
            pygame.draw.circle(surface, self.__PUPIL_COLOR, (ex, cy), 1)
            pygame.draw.line(
                surface, self.__PUPIL_COLOR, (ex + side * 3, cy - 6), (ex - side * 2, cy - 4), 2
            )
