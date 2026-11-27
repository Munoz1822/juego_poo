"""Pruebas de los objetos que caen, el spawner y las colisiones."""

import pytest

from juego_poo.collision_manager import CollisionManager
from juego_poo.germ import Germ
from juego_poo.healthy_food import HealthyFood
from juego_poo.item import Item
from juego_poo.item_spawner import ItemSpawner
from juego_poo.player import Player
from juego_poo.settings import Settings
from juego_poo.shield_item import ShieldItem

SUELO = 500


def test_item_es_abstracta():
    with pytest.raises(TypeError):
        Item(0, 0, (0, 0, 0))


def test_item_cae_y_sale_de_pantalla():
    comida = HealthyFood(100, 0)
    comida.fall()
    assert comida.rect.y > 0
    assert not comida.is_off_screen()
    for _ in range(1000):
        comida.fall()
    assert comida.is_off_screen()


def test_efectos():
    p = Player(100, SUELO)
    assert HealthyFood(0, 0, points=10).apply_effect(p) == 10
    assert Germ(0, 0, damage=20).apply_effect(p) == 0
    assert p.get_health() == 80
    assert ShieldItem(0, 0, shield_amount=25).apply_effect(p) == 0
    assert p.get_shield() == 25


def test_spawner_crea_cada_intervalo():
    spawner = ItemSpawner(spawn_interval=3)
    assert spawner.update() is None
    assert spawner.update() is None
    item = spawner.update()
    assert isinstance(item, Item)
    assert 0 <= item.rect.x <= Settings.SCREEN_WIDTH - item.rect.width


def test_spawner_reset():
    spawner = ItemSpawner(spawn_interval=2)
    spawner.update()
    spawner.reset()
    assert spawner.update() is None


def test_colisiones():
    p = Player(100, SUELO)
    encima = HealthyFood(p.rect.x, p.rect.y)  # toca al jugador
    lejos = Germ(700, 0)  # no lo toca
    items = [encima, lejos]
    puntos = CollisionManager().check_collisions(p, items)
    assert puntos == 10
    assert items == [lejos]
