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
        # Gérmenes de un grupo que aún no han salido (uno por fotograma).
        self.__pending: list[Item] = []

    def update(self) -> Item | None:
        """Se llama en cada fotograma. Devuelve un Item cuando toca crear uno."""
        self.__elapsed_frames += 1
        self.__spawn_timer += 1
        # Si hay gérmenes de un grupo esperando, sale el siguiente.
        if self.__pending:
            return self.__pending.pop(0)
        if self.__spawn_timer >= self.get_spawn_interval():
            self.__spawn_timer = 0
            return self.__create_random_item()
        return None

    def reset(self) -> None:
        """Pone los contadores a cero (al empezar una partida nueva)."""
        self.__spawn_timer = 0
        self.__elapsed_frames = 0
        self.__pending = []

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

    def get_germ_chance(self) -> float:
        """Porcentaje de gérmenes: sube con el tiempo hasta un tope."""
        chance = (
            Settings.GERM_CHANCE_START
            + self.get_elapsed_seconds() * Settings.GERM_CHANCE_INCREASE
        )
        return min(Settings.GERM_CHANCE_MAX, chance)

    def get_group_chance(self) -> float:
        """Probabilidad (en %) de que un germen venga en grupo."""
        chance = (
            Settings.GERM_GROUP_CHANCE_START
            + self.get_elapsed_seconds() * Settings.GERM_GROUP_CHANCE_INCREASE
        )
        return min(Settings.GERM_GROUP_CHANCE_MAX, chance)

    def get_item_weights(self) -> list[float]:
        """Probabilidades (en %) de [comida, germen, escudo].

        Lo que no son gérmenes se reparte entre comida y escudo en la misma
        proporción de siempre: 25 a 5 (es decir, 5/6 comida y 1/6 escudo).
        """
        germ = self.get_germ_chance()
        rest = 100 - germ
        return [rest * 5 / 6, germ, rest * 1 / 6]

    def __create_random_item(self) -> Item:
        """Elige al azar qué objeto crear y en qué posición horizontal."""
        x = random.randint(0, Settings.SCREEN_WIDTH - self.__ITEM_SIZE)
        y = -self.__ITEM_SIZE  # aparece justo por encima de la ventana
        tipo = random.choices(
            [HealthyFood, Germ, ShieldItem], weights=self.get_item_weights()
        )[0]
        if tipo is Germ:
            return self.__create_germ_group(x, y)
        return tipo(x, y)

    def __create_germ_group(self, x: int, y: int) -> Item:
        """Crea un germen o, a veces, un grupo de 2 o 3 en fila.

        Devuelve el primero; el resto se guardan en __pending y salen en los
        fotogramas siguientes (así update() sigue devolviendo un solo Item).
        """
        size = 1
        if random.random() * 100 < self.get_group_chance():
            size = random.randint(2, Settings.GERM_GROUP_MAX_SIZE)

        # Si el grupo no cabe a la derecha, lo movemos a la izquierda.
        width = (size - 1) * Settings.GERM_GROUP_GAP + self.__ITEM_SIZE
        x = min(x, Settings.SCREEN_WIDTH - width)

        speed = self.get_germ_speed()
        germs = [
            Germ(x + i * Settings.GERM_GROUP_GAP, y, speed=speed) for i in range(size)
        ]
        self.__pending.extend(germs[1:])
        return germs[0]
