"""Pruebas de GameObject (clase abstracta base). Ejecutar con: uv run pytest

Como GameObject es abstracta no se puede crear directamente, así que aquí
creamos una hija mínima (ObjetoDePrueba) solo para poder probarla.
"""

import pygame
import pytest

from juego_poo.game_object import GameObject


class ObjetoDePrueba(GameObject):
    """Hija mínima: solo implementa draw(), que es lo obligatorio."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, 20, 10, speed=3.0)
        self.dibujado = False

    def draw(self, surface: pygame.Surface) -> None:
        self.dibujado = True

    def mover_derecha(self) -> None:
        self._x += self._speed
        self._update_rect()


def test_no_se_puede_crear_directamente():
    with pytest.raises(TypeError):
        GameObject(0, 0, 10, 10, 1)


def test_una_hija_sin_draw_tampoco_se_puede_crear():
    class SinDraw(GameObject):
        pass

    with pytest.raises(TypeError):
        SinDraw(0, 0, 10, 10, 1)


def test_guarda_posicion_tamano_y_velocidad():
    obj = ObjetoDePrueba(50, 80)
    assert (obj.rect.x, obj.rect.y) == (50, 80)
    assert (obj.rect.width, obj.rect.height) == (20, 10)
    assert obj._speed == 3.0


def test_el_rect_sigue_a_la_posicion_al_moverse():
    obj = ObjetoDePrueba(50, 80)
    obj.mover_derecha()
    assert obj.rect.x == 53
    assert obj.rect.y == 80


def test_las_posiciones_decimales_se_redondean_hacia_abajo_en_el_rect():
    obj = ObjetoDePrueba(10.7, 20.2)
    assert (obj.rect.x, obj.rect.y) == (10, 20)


def test_draw_de_la_hija_se_puede_llamar():
    obj = ObjetoDePrueba(0, 0)
    obj.draw(pygame.Surface((100, 100)))
    assert obj.dibujado
