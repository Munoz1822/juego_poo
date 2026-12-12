"""Pruebas de Item (clase abstracta de lo que cae). Ejecutar con: uv run pytest

Igual que con GameObject, usamos una hija mínima (ItemDePrueba) para poder
probar lo que Item hace por sí misma: caer, salir de pantalla y dibujarse.
"""

import pygame
import pytest

from juego_poo.game_object import GameObject
from juego_poo.item import Item
from juego_poo.player import Player
from juego_poo.settings import Settings

AZUL = (0, 0, 255)


class ItemDePrueba(Item):
    """Hija mínima: solo implementa apply_effect(), que es lo obligatorio."""

    def apply_effect(self, player: Player) -> int:
        return 5


def test_item_hereda_de_game_object():
    assert issubclass(Item, GameObject)
    assert isinstance(ItemDePrueba(0, 0, AZUL), GameObject)


def test_una_hija_sin_apply_effect_no_se_puede_crear():
    class SinEfecto(Item):
        pass

    with pytest.raises(TypeError):
        SinEfecto(0, 0, AZUL)


def test_valores_por_defecto():
    item = ItemDePrueba(10, 20, AZUL)
    assert (item.rect.width, item.rect.height) == (30, 30)
    assert item._speed == 3.0


def test_fall_baja_exactamente_su_velocidad():
    item = ItemDePrueba(10, 20, AZUL, speed=5.0)
    item.fall()
    assert item.rect.y == 25
    assert item.rect.x == 10  # al caer no se mueve en horizontal


def test_is_off_screen_justo_en_el_borde():
    # Con la parte de arriba en el borde inferior todavía no ha salido.
    item = ItemDePrueba(0, Settings.SCREEN_HEIGHT, AZUL)
    assert not item.is_off_screen()
    # Un píxel más abajo ya ha salido.
    item = ItemDePrueba(0, Settings.SCREEN_HEIGHT + 1, AZUL)
    assert item.is_off_screen()


def test_draw_pinta_con_su_color():
    pantalla = pygame.Surface((100, 100))
    item = ItemDePrueba(10, 10, AZUL)
    item.draw(pantalla)
    centro = item.rect.center
    assert pantalla.get_at(centro)[:3] == AZUL


def test_apply_effect_de_la_hija():
    assert ItemDePrueba(0, 0, AZUL).apply_effect(Player(0, 500)) == 5
