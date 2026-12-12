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


def _jugar_segundos(spawner: ItemSpawner, segundos: int) -> None:
    for _ in range(segundos * Settings.FPS):
        spawner.update()


def test_dificultad_inicial():
    spawner = ItemSpawner()
    assert spawner.get_spawn_interval() == Settings.SPAWN_INTERVAL_START
    assert spawner.get_germ_speed() == Settings.GERM_BASE_SPEED


def test_dificultad_sube_con_el_tiempo():
    spawner = ItemSpawner()
    _jugar_segundos(spawner, 20)
    assert spawner.get_elapsed_seconds() == 20
    assert spawner.get_spawn_interval() < Settings.SPAWN_INTERVAL_START
    assert spawner.get_germ_speed() > Settings.GERM_BASE_SPEED


def test_dificultad_tiene_tope():
    spawner = ItemSpawner()
    _jugar_segundos(spawner, 600)
    assert spawner.get_spawn_interval() == Settings.SPAWN_INTERVAL_MIN
    assert spawner.get_germ_speed() == Settings.GERM_MAX_SPEED


def test_germenes_nuevos_salen_mas_rapidos(monkeypatch):
    spawner = ItemSpawner()
    _jugar_segundos(spawner, 60)
    # Forzamos que el siguiente objeto sea un germen.
    monkeypatch.setattr("random.choices", lambda opciones, weights: [Germ])
    germen = None
    while germen is None:
        germen = spawner.update()
    y_antes = germen.rect.y
    germen.fall()
    assert germen.rect.y - y_antes == pytest.approx(spawner.get_germ_speed(), abs=1)
    assert spawner.get_germ_speed() > Settings.GERM_BASE_SPEED


def test_reset_vuelve_a_dificultad_inicial():
    spawner = ItemSpawner()
    _jugar_segundos(spawner, 60)
    spawner.reset()
    assert spawner.get_elapsed_seconds() == 0
    assert spawner.get_spawn_interval() == Settings.SPAWN_INTERVAL_START
    assert spawner.get_germ_speed() == Settings.GERM_BASE_SPEED


def test_probabilidades_iniciales():
    comida, germen, escudo = ItemSpawner().get_item_weights()
    resto = 100 - Settings.GERM_CHANCE_START
    assert germen == pytest.approx(Settings.GERM_CHANCE_START)
    assert comida == pytest.approx(resto * 5 / 6)
    assert escudo == pytest.approx(resto / 6)


def test_mas_germenes_con_el_tiempo():
    spawner = ItemSpawner()
    _jugar_segundos(spawner, 20)
    comida, germen, escudo = spawner.get_item_weights()
    esperado = Settings.GERM_CHANCE_START + 20 * Settings.GERM_CHANCE_INCREASE
    assert germen == pytest.approx(esperado)
    assert germen > Settings.GERM_CHANCE_START
    assert comida + germen + escudo == pytest.approx(100)
    _jugar_segundos(spawner, 600)
    assert spawner.get_item_weights()[1] == pytest.approx(Settings.GERM_CHANCE_MAX)
