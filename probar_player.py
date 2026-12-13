"""Prueba visual del Player (todavía no es el juego completo).

Ejecutar con: uv run python probar_player.py
Flechas para moverse, flecha arriba para saltar, D para recibir daño,
S para recargar escudo. Cierra la ventana para salir.
"""

import pygame

from juego_poo.player import Player
from juego_poo.settings import Settings

pygame.init()
pantalla = pygame.display.set_mode((Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT))
pygame.display.set_caption("Prueba del Player")
reloj = pygame.time.Clock()
fuente = pygame.font.Font(None, 32)

suelo = Settings.SCREEN_HEIGHT - 80
jugador = Player(Settings.SCREEN_WIDTH // 2, suelo)

corriendo = True
while corriendo:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            corriendo = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_UP:
                jugador.jump()
            elif evento.key == pygame.K_d:
                jugador.take_damage(10)
            elif evento.key == pygame.K_s:
                jugador.recharge_shield(10)

    teclas = pygame.key.get_pressed()
    jugador.move(teclas[pygame.K_RIGHT] - teclas[pygame.K_LEFT])
    jugador.apply_gravity()

    pantalla.fill((200, 230, 255))
    pygame.draw.line(
        pantalla, (60, 60, 60), (0, suelo), (Settings.SCREEN_WIDTH, suelo), 3
    )
    jugador.draw(pantalla)
    texto = f"Vida: {jugador.get_health()}  Escudo: {jugador.get_shield()}"
    pantalla.blit(fuente.render(texto, True, (0, 0, 0)), (10, 10))
    pygame.display.flip()
    reloj.tick(Settings.FPS)

pygame.quit()
