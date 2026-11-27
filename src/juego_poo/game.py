"""Clase principal: une todas las demás y contiene el bucle del juego.

Game tiene (composición) un Player, un ItemSpawner, un CollisionManager y
una lista de Items. En cada vuelta del bucle hace siempre lo mismo:
    1. handle_events() -> lee teclado y ratón
    2. update()        -> mueve todo y comprueba colisiones
    3. render()        -> dibuja la pantalla
Lo que hace cada paso depende del estado (GameState).
"""

import pygame

from .collision_manager import CollisionManager
from .game_state import GameState
from .item import Item
from .item_spawner import ItemSpawner
from .player import Player
from .settings import Settings


class Game:
    """Controla la ventana, el bucle principal y los estados del juego."""

    __BG_COLOR = (200, 230, 255)
    __GROUND_COLOR = (60, 60, 60)
    __TEXT_COLOR = (0, 0, 0)
    __GROUND_Y = Settings.SCREEN_HEIGHT - 80

    def __init__(self) -> None:
        pygame.init()
        self.__screen: pygame.Surface = pygame.display.set_mode(
            (Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption("Juego POO")
        self.__clock: pygame.time.Clock = pygame.time.Clock()
        self.__font = pygame.font.Font(None, 36)
        self.__running: bool = True
        self.__score: int = 0
        self.__game_state: GameState = GameState.MENU
        self.__player: Player = self.__new_player()
        self.__item_spawner: ItemSpawner = ItemSpawner()
        self.__items: list[Item] = []
        self.__collision_manager: CollisionManager = CollisionManager()

    def __new_player(self) -> Player:
        return Player(Settings.SCREEN_WIDTH // 2 - 25, self.__GROUND_Y)

    # ---------- Bucle principal ----------

    def run(self) -> None:
        """Bucle del juego: se repite FPS veces por segundo hasta cerrar."""
        while self.__running:
            self.handle_events()
            self.update()
            self.render()
            self.__clock.tick(Settings.FPS)
        pygame.quit()

    def handle_events(self) -> None:
        """Cerrar la ventana, ESC para salir, ESPACIO para empezar o saltar."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.__running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.__running = False
                elif event.key == pygame.K_SPACE:
                    if self.__game_state == GameState.PLAYING:
                        self.__player.jump()
                    else:  # en MENU o GAME_OVER, espacio empieza partida
                        self.start_game()

    def update(self) -> None:
        """Mueve jugador y objetos, aplica colisiones y mira si ha perdido."""
        if self.__game_state != GameState.PLAYING:
            return

        keys = pygame.key.get_pressed()
        self.__player.move(keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        self.__player.apply_gravity()

        new_item = self.__item_spawner.update()
        if new_item is not None:
            self.__items.append(new_item)

        for item in self.__items:
            item.fall()

        self.__score += self.__collision_manager.check_collisions(
            self.__player, self.__items
        )
        self.remove_offscreen_items()

        if self.__player.is_dead():
            self.__game_state = GameState.GAME_OVER

    def render(self) -> None:
        """Dibuja la pantalla según el estado."""
        self.__screen.fill(self.__BG_COLOR)

        if self.__game_state == GameState.MENU:
            self.__draw_text("JUEGO POO", 200)
            self.__draw_text("Pulsa ESPACIO para empezar", 260)
            self.__draw_text("Flechas: moverse   Espacio: saltar", 310)
        elif self.__game_state == GameState.PLAYING:
            pygame.draw.line(
                self.__screen,
                self.__GROUND_COLOR,
                (0, self.__GROUND_Y),
                (Settings.SCREEN_WIDTH, self.__GROUND_Y),
                3,
            )
            for item in self.__items:
                item.draw(self.__screen)
            self.__player.draw(self.__screen)
            hud = (
                f"Puntos: {self.__score}   Vida: {self.__player.get_health()}"
                f"   Escudo: {self.__player.get_shield()}"
            )
            self.__screen.blit(
                self.__font.render(hud, True, self.__TEXT_COLOR), (10, 10)
            )
        else:  # GAME_OVER
            self.__draw_text("GAME OVER", 220)
            self.__draw_text(f"Puntuación: {self.__score}", 270)
            self.__draw_text("ESPACIO para jugar otra vez, ESC para salir", 320)

        pygame.display.flip()

    def start_game(self) -> None:
        """Reinicia todo y pasa al estado PLAYING."""
        self.__score = 0
        self.__player = self.__new_player()
        self.__items = []
        self.__item_spawner.reset()
        self.__game_state = GameState.PLAYING

    def remove_offscreen_items(self) -> None:
        """Quita de la lista los objetos que ya han salido por abajo."""
        self.__items = [item for item in self.__items if not item.is_off_screen()]

    # ---------- Ayudas privadas ----------

    def __draw_text(self, text: str, y: int) -> None:
        """Escribe un texto centrado horizontalmente a la altura y."""
        surface = self.__font.render(text, True, self.__TEXT_COLOR)
        rect = surface.get_rect(center=(Settings.SCREEN_WIDTH // 2, y))
        self.__screen.blit(surface, rect)
