"""Fábrica de objetos que caen.

En el UML, ItemSpawner es una «factory»: es la única clase que decide qué
objeto se crea (comida, germen o escudo). Así Game no necesita conocer las
clases concretas, solo recibe un Item.

Además controla la dificultad: cuenta cuánto tiempo lleva la partida y,
cuanto más aguanta el jugador, más rápido caen los gérmenes y más a menudo
aparecen objetos (con un tope para que siga siendo jugable). Los números
están en Settings.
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

    def __init__(self, spawn_interval: int = Settings.SPAWN_INTERVAL_START) -> None:
        self.__spawn_timer: int = 0
        self.__start_interval: int = spawn_interval  # en fotogramas
        self.__elapsed_frames: int = 0  # fotogramas jugados en esta partida

    def update(self) -> Item | None:
        """Se llama en cada fotograma. Devuelve un Item cuando toca crear uno."""
        self.__elapsed_frames += 1
        self.__spawn_timer += 1
        if self.__spawn_timer >= self.get_spawn_interval():
            self.__spawn_timer = 0
            return self.__create_random_item()
        return None

    def reset(self) -> None:
        """Pone los contadores a cero (al empezar una partida nueva)."""
        self.__spawn_timer = 0
        self.__elapsed_frames = 0

    def get_elapsed_seconds(self) -> int:
        """Segundos enteros que lleva la partida."""
        return self.__elapsed_frames // Settings.FPS

    def get_spawn_interval(self) -> int:
        """Fotogramas entre objeto y objeto: baja con el tiempo hasta un mínimo."""
        reduction = int(self.get_elapsed_seconds() * Settings.SPAWN_INTERVAL_DECREASE)
        # El mínimo nunca puede ser mayor que el intervalo con el que se empieza.
        minimum = min(Settings.SPAWN_INTERVAL_MIN, self.__start_interval)
        return max(minimum, self.__start_interval - reduction)

    def get_germ_speed(self) -> float:
        """Velocidad de los gérmenes nuevos: sube con el tiempo hasta un tope."""
        speed = (
            Settings.GERM_BASE_SPEED
            + self.get_elapsed_seconds() * Settings.GERM_SPEED_INCREASE
        )
        return min(Settings.GERM_MAX_SPEED, speed)

    def __create_random_item(self) -> Item:
        """Elige al azar qué objeto crear y en qué posición horizontal."""
        x = random.randint(0, Settings.SCREEN_WIDTH - self.__ITEM_SIZE)
        y = -self.__ITEM_SIZE  # aparece justo por encima de la ventana
        tipo = random.choices([HealthyFood, Germ, ShieldItem], weights=[25, 70, 5])[0]
        if tipo is Germ:
            return Germ(x, y, speed=self.get_germ_speed())
        return tipo(x, y)
