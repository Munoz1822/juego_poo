"""Jugador controlado por el usuario.

Player hereda de GameObject. Se mueve a izquierda y derecha, salta, cae
por la gravedad y tiene vida y escudo. Cuando recibe daño, el escudo lo
absorbe primero y lo que sobra se resta de la vida.

Visibilidad del UML en Python:
    -  privado -> dos guiones bajos (__health, __shield...)
    +  público -> sin guion (move, jump, get_health...)
"""

import pygame

from .game_object import GameObject
from .settings import Settings


class Player(GameObject):
    """Personaje del jugador."""

    # Constantes de clase (en el UML: - GRAVITY y - JUMP_STRENGTH)
    __GRAVITY: float = 0.6
    __JUMP_STRENGTH: float = 12.0

    __COLOR = (60, 120, 220)  # azul
    __SHIELD_COLOR = (250, 210, 60)  # amarillo

    def __init__(
        self,
        x: float,
        ground_y: float,
        width: int = 50,
        height: int = 50,
        speed: float = 5.0,
        health: int = 100,
        max_shield: int = 50,
    ) -> None:
        # El jugador empieza de pie sobre el suelo: su parte de arriba
        # está a "height" píxeles por encima de ground_y.
        super().__init__(x, ground_y - height, width, height, speed)
        self.__ground_y: float = ground_y
        self.__velocity_y: float = 0.0
        self.__on_ground: bool = True
        self.__health: int = health
        self.__shield: int = 0
        self.__max_shield: int = max_shield

    # ---------- Movimiento ----------

    def move(self, dx: int) -> None:
        """Mueve en horizontal. dx = -1 izquierda, 1 derecha, 0 quieto."""
        self._x += dx * self._speed
        # No dejamos que salga de la ventana.
        max_x = Settings.SCREEN_WIDTH - self.rect.width
        self._x = max(0, min(self._x, max_x))
        self._update_rect()

    def jump(self) -> None:
        """Salta, pero solo si está apoyado en el suelo."""
        if self.__on_ground:
            # En Pygame el eje Y crece hacia abajo: subir es velocidad negativa.
            self.__velocity_y = -self.__JUMP_STRENGTH
            self.__on_ground = False

    def apply_gravity(self) -> None:
        """Se llama en cada fotograma: acelera hacia abajo y frena en el suelo."""
        self.__velocity_y += self.__GRAVITY
        self._y += self.__velocity_y

        suelo = self.__ground_y - self.rect.height
        if self._y >= suelo:
            self._y = suelo
            self.__velocity_y = 0.0
            self.__on_ground = True

        self._update_rect()

    # ---------- Vida y escudo ----------

    def take_damage(self, amount: int) -> None:
        """Resta daño: primero al escudo y lo que sobre a la vida."""
        absorbido = min(self.__shield, amount)
        self.__shield -= absorbido
        self.__health = max(0, self.__health - (amount - absorbido))

    def recharge_shield(self, amount: int) -> None:
        """Suma escudo sin pasar de max_shield."""
        self.__shield = min(self.__max_shield, self.__shield + amount)

    def is_dead(self) -> bool:
        return self.__health <= 0

    def get_health(self) -> int:
        return self.__health

    def get_shield(self) -> int:
        return self.__shield

    # ---------- Dibujo ----------

    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja un rectángulo azul; si tiene escudo, un borde amarillo."""
        pygame.draw.rect(surface, self.__COLOR, self.rect)
        if self.__shield > 0:
            pygame.draw.rect(surface, self.__SHIELD_COLOR, self.rect, width=4)
