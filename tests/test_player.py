"""Pruebas de las clases base. Ejecutar con: uv run pytest"""

import pytest

from juego_poo.game_object import GameObject
from juego_poo.game_state import GameState
from juego_poo.player import Player
from juego_poo.settings import Settings

SUELO = 500


def test_game_object_es_abstracta():
    with pytest.raises(TypeError):
        GameObject(0, 0, 10, 10, 1)


def test_estados():
    assert [e.name for e in GameState] == ["MENU", "PLAYING", "GAME_OVER"]


def test_empieza_en_el_suelo():
    p = Player(100, SUELO)
    assert p.rect.bottom == SUELO
    assert p.get_health() == 100
    assert p.get_shield() == 0


def test_no_sale_de_la_pantalla():
    p = Player(0, SUELO)
    p.move(-1)
    assert p.rect.left == 0
    for _ in range(1000):
        p.move(1)
    assert p.rect.right == Settings.SCREEN_WIDTH


def test_salta_y_vuelve_al_suelo():
    p = Player(100, SUELO)
    p.jump()
    p.apply_gravity()
    assert p.rect.bottom < SUELO  # ha subido
    for _ in range(100):
        p.apply_gravity()
    assert p.rect.bottom == SUELO  # ha vuelto a caer


def test_no_salta_en_el_aire():
    p = Player(100, SUELO)
    p.jump()
    p.apply_gravity()
    altura = p.rect.y
    p.jump()  # segundo salto en el aire: no debe hacer nada
    p.apply_gravity()
    assert p.rect.y >= altura - 12  # sigue la misma parábola


def test_escudo_absorbe_el_dano():
    p = Player(100, SUELO)
    p.recharge_shield(30)
    p.take_damage(50)
    assert p.get_shield() == 0
    assert p.get_health() == 80


def test_escudo_no_pasa_del_maximo():
    p = Player(100, SUELO, max_shield=50)
    p.recharge_shield(200)
    assert p.get_shield() == 50


def test_muere_sin_vida():
    p = Player(100, SUELO)
    p.take_damage(150)
    assert p.get_health() == 0
    assert p.is_dead()


def test_maximos_del_hud_coinciden_con_el_jugador():
    from juego_poo.player import Player
    from juego_poo.settings import Settings

    p = Player(0, 500)
    assert p.get_health() == Settings.PLAYER_MAX_HEALTH
    p.recharge_shield(10_000)
    assert p.get_shield() == Settings.PLAYER_MAX_SHIELD
