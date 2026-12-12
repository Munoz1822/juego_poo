"""Clase principal: une todas las demás y contiene el bucle del juego.

Game tiene (composición) un Player, un ItemSpawner, un CollisionManager y
una lista de Items. En cada vuelta del bucle hace siempre lo mismo:
    1. handle_events() -> lee teclado y ratón
    2. update()        -> mueve todo y comprueba colisiones
    3. render()        -> dibuja la pantalla
Lo que hace cada paso depende del estado (GameState).

Composición (rombo negro en el UML): Game CREA estos objetos en su
__init__ y es su dueño. Si Game desaparece, ellos también.

Esta vuelta (eventos -> actualizar -> dibujar) se repite 60 veces por
segundo (Settings.FPS). Cada vuelta es un "fotograma".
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

    # ---------- Constantes de clase (privadas) ----------
    __BG_COLOR = (200, 230, 255)  # azul claro de fondo
    __GROUND_COLOR = (60, 60, 60)  # gris oscuro para la línea del suelo
    __TEXT_COLOR = (0, 0, 0)  # negro para los textos
    # El suelo está 80 píxeles por encima del borde de abajo de la ventana.
    __GROUND_Y = Settings.SCREEN_HEIGHT - 80

    def __init__(self) -> None:
        """Abre la ventana y crea todos los objetos del juego."""
        # pygame.init() arranca Pygame. Siempre va antes de usar pygame.
        pygame.init()

        # screen = la ventana. Todo lo que se dibuja se pinta sobre ella.
        self.__screen: pygame.Surface = pygame.display.set_mode(
            (Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption("Juego POO")  # título de la ventana

        # clock = reloj que controla la velocidad del bucle (los FPS).
        self.__clock: pygame.time.Clock = pygame.time.Clock()
        # Fuente para escribir textos. None = fuente por defecto, tamaño 36.
        self.__font = pygame.font.Font(None, 36)

        # Atributos del UML (todos privados "-"):
        self.__running: bool = True  # mientras sea True, el bucle sigue
        self.__score: int = 0  # puntuación
        self.__game_state: GameState = GameState.MENU  # se empieza en el menú

        # Composición: Game crea sus "piezas".
        self.__player: Player = self.__new_player()
        self.__item_spawner: ItemSpawner = ItemSpawner()
        self.__items: list[Item] = []  # objetos cayendo ahora mismo (0..*)
        self.__collision_manager: CollisionManager = CollisionManager()

    def __new_player(self) -> Player:
        """Crea un jugador nuevo centrado en el suelo (método privado de ayuda)."""
        # SCREEN_WIDTH // 2 = centro de la pantalla. Restamos 25 (la mitad
        # del ancho del jugador, 50) para que quede centrado de verdad.
        # "//" es división entera: 800 // 2 = 400 (sin decimales).
        return Player(Settings.SCREEN_WIDTH // 2 - 25, self.__GROUND_Y)

    # ---------- Bucle principal ----------

    def run(self) -> None:
        """Bucle del juego: se repite FPS veces por segundo hasta cerrar."""
        while self.__running:
            self.handle_events()  # 1. ¿Qué ha pulsado el usuario?
            self.update()  # 2. Mover cosas y aplicar reglas
            self.render()  # 3. Pintar el resultado
            # tick(60) espera lo justo para que el bucle no vaya a más de
            # 60 vueltas por segundo. Sin esto el juego iría a toda velocidad.
            self.__clock.tick(Settings.FPS)
        # Al salir del bucle (running = False) cerramos Pygame y la ventana.
        pygame.quit()

    def handle_events(self) -> None:
        """Cerrar la ventana, ESC para salir, ESPACIO para empezar o saltar."""
        # pygame.event.get() devuelve todo lo que ha pasado desde el último
        # fotograma: teclas pulsadas, clic en la X de la ventana, etc.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  # clic en la X de la ventana
                self.__running = False
            elif event.type == pygame.KEYDOWN:  # se acaba de pulsar una tecla
                if event.key == pygame.K_ESCAPE:
                    self.__running = False
                elif event.key == pygame.K_SPACE:
                    # La MISMA tecla hace cosas distintas según el estado.
                    if self.__game_state == GameState.PLAYING:
                        self.__player.jump()
                    else:  # en MENU o GAME_OVER, espacio empieza partida
                        self.start_game()

    def update(self) -> None:
        """Mueve jugador y objetos, aplica colisiones y mira si ha perdido."""
        # En el menú o en game over no se mueve nada: salimos sin hacer nada.
        if self.__game_state != GameState.PLAYING:
            return

        # --- Jugador ---
        # get_pressed() dice qué teclas están MANTENIDAS ahora mismo
        # (a diferencia de KEYDOWN, que solo avisa en el instante de pulsar).
        # True vale 1 y False vale 0, así que:
        #   solo derecha -> 1 - 0 = 1    solo izquierda -> 0 - 1 = -1
        #   ninguna o las dos -> 0 (quieto)
        keys = pygame.key.get_pressed()
        self.__player.move(keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        self.__player.apply_gravity()

        # --- Objetos que caen ---
        # El spawner devuelve un Item nuevo cada cierto tiempo, o None.
        new_item = self.__item_spawner.update()
        if new_item is not None:
            self.__items.append(new_item)

        # Todos caen igual: a Game no le importa si es comida, germen o escudo
        # (polimorfismo: los trata a todos como Item).
        for item in self.__items:
            item.fall()

        # --- Colisiones ---
        # CollisionManager aplica los efectos y devuelve los puntos ganados.
        self.__score += self.__collision_manager.check_collisions(
            self.__player, self.__items
        )
        self.remove_offscreen_items()

        # --- ¿Ha perdido? ---
        if self.__player.is_dead():
            self.__game_state = GameState.GAME_OVER

    def render(self) -> None:
        """Dibuja la pantalla según el estado."""
        # 1. Borramos el fotograma anterior pintando todo del color de fondo.
        self.__screen.fill(self.__BG_COLOR)

        # 2. Dibujamos lo que toque según el estado.
        if self.__game_state == GameState.MENU:
            self.__draw_text("JUEGO POO", 200)
            self.__draw_text("Pulsa ESPACIO para empezar", 260)
            self.__draw_text("Flechas: moverse   Espacio: saltar", 310)
        elif self.__game_state == GameState.PLAYING:
            # Línea del suelo: de (0, suelo) a (ancho, suelo), 3 px de grosor.
            pygame.draw.line(
                self.__screen,
                self.__GROUND_COLOR,
                (0, self.__GROUND_Y),
                (Settings.SCREEN_WIDTH, self.__GROUND_Y),
                3,
            )
            # Cada objeto sabe dibujarse a sí mismo (método draw()).
            for item in self.__items:
                item.draw(self.__screen)
            self.__player.draw(self.__screen)

            # HUD = marcador de arriba a la izquierda.
            # Usamos los getters porque la vida y el escudo son privados.
            hud = (
                f"Puntos: {self.__score}   Vida: {self.__player.get_health()}"
                f"   Escudo: {self.__player.get_shield()}"
            )
            # font.render crea una imagen con el texto; blit la pega en (10, 10).
            self.__screen.blit(
                self.__font.render(hud, True, self.__TEXT_COLOR), (10, 10)
            )
        else:  # GAME_OVER
            self.__draw_text("GAME OVER", 220)
            self.__draw_text(f"Puntuación: {self.__score}", 270)
            self.__draw_text("ESPACIO para jugar otra vez, ESC para salir", 320)

        # 3. Todo se ha pintado en "segundo plano"; flip() lo muestra de golpe.
        #    Así no se ve parpadear la pantalla.
        pygame.display.flip()

    def start_game(self) -> None:
        """Reinicia todo y pasa al estado PLAYING."""
        # Se usa al empezar la primera partida y al volver a jugar tras perder.
        self.__score = 0
        self.__player = self.__new_player()  # jugador nuevo con vida llena
        self.__items = []  # sin objetos en pantalla
        self.__item_spawner.reset()  # el contador de aparición vuelve a 0
        self.__game_state = GameState.PLAYING

    def remove_offscreen_items(self) -> None:
        """Quita de la lista los objetos que ya han salido por abajo."""
        # Si no los quitáramos, la lista crecería sin parar y el juego
        # iría cada vez más lento. Creamos una lista nueva solo con los que
        # siguen dentro de la pantalla (esto se llama "list comprehension").
        self.__items = [item for item in self.__items if not item.is_off_screen()]

    # ---------- Ayudas privadas ----------

    def __draw_text(self, text: str, y: int) -> None:
        """Escribe un texto centrado horizontalmente a la altura y."""
        surface = self.__font.render(text, True, self.__TEXT_COLOR)
        # get_rect(center=...) coloca el centro del texto en mitad de la
        # pantalla (en horizontal) y a la altura y.
        rect = surface.get_rect(center=(Settings.SCREEN_WIDTH // 2, y))
        self.__screen.blit(surface, rect)
