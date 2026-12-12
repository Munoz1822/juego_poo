"""Pruebas de los objetos que caen, el spawner y las colisiones."""

import pygame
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


def test_germen_dibujado_es_rojo_en_el_centro():
    pantalla = pygame.Surface((100, 100))
    germen = Germ(20, 20)
    germen.draw(pantalla)
    r, g, b = pantalla.get_at((germen.rect.centerx, germen.rect.bottom - 8))[:3]
    assert r > 150 and g < 100 and b < 100  # rojo


def test_escudo_dibujado_es_azul():
    pantalla = pygame.Surface((100, 100))
    escudo = ShieldItem(20, 20)
    escudo.draw(pantalla)
    r, g, b = pantalla.get_at((escudo.rect.centerx + 3, escudo.rect.bottom - 8))[:3]
    assert b > 200 and r < 150  # azul


def test_grupos_de_germenes(monkeypatch):
    spawner = ItemSpawner(spawn_interval=5)
    monkeypatch.setattr("random.choices", lambda opciones, weights: [Germ])
    monkeypatch.setattr("random.random", lambda: 0.0)  # siempre grupo
    monkeypatch.setattr("random.randint", lambda a, b: b)  # grupo grande, x máxima
    items = [spawner.update() for _ in range(5 + Settings.GERM_GROUP_MAX_SIZE - 1)]
    germenes = [i for i in items if i is not None]
    assert len(germenes) == Settings.GERM_GROUP_MAX_SIZE
    xs = [g.rect.x for g in germenes]
    assert xs[1] - xs[0] == Settings.GERM_GROUP_GAP
    assert max(g.rect.right for g in germenes) <= Settings.SCREEN_WIDTH


def test_probabilidad_de_grupo_sube_con_tope():
    spawner = ItemSpawner()
    assert spawner.get_group_chance() == Settings.GERM_GROUP_CHANCE_START
    _jugar_segundos(spawner, 600)
    assert spawner.get_group_chance() == Settings.GERM_GROUP_CHANCE_MAX


def test_pez_dibujado_es_dorado():
    pantalla = pygame.Surface((100, 100))
    pez = HealthyFood(20, 20)
    pez.draw(pantalla)
    r, g, b = pantalla.get_at(pez.rect.center)[:3]
    assert r > 200 and g > 120 and b < 100  # naranja dorado


def test_pez_ocupa_su_hitbox():
    """El dibujo del pez llena su rect: hay color cerca de los cuatro bordes."""
    fondo = (0, 0, 0)
    pantalla = pygame.Surface((100, 100))
    pantalla.fill(fondo)
    pez = HealthyFood(20, 20)
    pez.draw(pantalla)
    r = pez.rect
    assert pantalla.get_at((r.left + 1, r.centery))[:3] != fondo  # cola
    assert pantalla.get_at((r.right - 2, r.centery))[:3] != fondo  # cabeza
    assert pantalla.get_at((r.centerx, r.top + 4))[:3] != fondo  # lomo
    assert pantalla.get_at((r.centerx, r.bottom - 5))[:3] != fondo  # tripa
