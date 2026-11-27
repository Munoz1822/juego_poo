"""Fábrica de objetos que caen.

En el UML, ItemSpawner es una «factory»: es la única clase que decide qué
objeto se crea (comida, germen o escudo). Así Game no necesita conocer las
clases concretas, solo recibe un Item.
"""

import random

from .germ import Germ
from .healthy_food import HealthyFood
from .item import Item
from .settings import Settings
from .shield_item import ShieldItem


class ItemSpawner:
    """Crea un objeto nuevo cada cierto número de fotogramas."""

    __ITEM_SIZE = 30

    def __init__(self, spawn_interval: int = 45) -> None:
        self.__spawn_timer: int = 0
        self.__spawn_interval: int = spawn_interval  # en fotogramas

    def update(self) -> Item | None:
        """Se llama en cada fotograma. Devuelve un Item cuando toca crear uno."""
        self.__spawn_timer += 1
        if self.__spawn_timer >= self.__spawn_interval:
            self.__spawn_timer = 0
            return self.__create_random_item()
        return None

    def reset(self) -> None:
        """Pone el contador a cero (al empezar una partida nueva)."""
        self.__spawn_timer = 0

    def __create_random_item(self) -> Item:
        """Elige al azar qué objeto crear y en qué posición horizontal."""
        x = random.randint(0, Settings.SCREEN_WIDTH - self.__ITEM_SIZE)
        y = -self.__ITEM_SIZE  # aparece justo por encima de la ventana
        tipo = random.choices(
            [HealthyFood, Germ, ShieldItem], weights=[50, 35, 15]
        )[0]
        return tipo(x, y)
