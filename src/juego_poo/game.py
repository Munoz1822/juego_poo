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

# Path sirve para construir rutas de archivos que funcionan en Windows,
# Mac y Linux (no hace falta escribir "\" o "/" a mano).
from pathlib import Path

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
    # Color de reserva: solo se usa si no se encuentra la imagen de fondo.
    __BG_COLOR = (15, 25, 55)  # azul noche
    __GROUND_COLOR = (170, 185, 230)  # azul claro para la línea del suelo
    __TEXT_COLOR = (255, 255, 255)  # blanco: se lee bien sobre el cielo oscuro
    __SHADOW_COLOR = (0, 0, 0)  # sombra negra detrás de los textos
    __TITLE_COLOR = (255, 215, 90)  # dorado, a juego con las estrellas
    # Colores de las barras del HUD.
    __HEALTH_HIGH_COLOR = (70, 200, 90)  # verde
    __HEALTH_MID_COLOR = (240, 200, 50)  # amarillo
    __HEALTH_LOW_COLOR = (230, 60, 60)  # rojo
    __SHIELD_BAR_COLOR = (70, 170, 255)  # azul, como la poción de escudo

    # Ruta de la imagen de fondo. __file__ es la ruta de ESTE archivo
    # (game.py), así que .parent es la carpeta src/juego_poo/.
    __BG_IMAGE_PATH = Path(__file__).parent / "assets" / "fondo.jpg"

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
        self.__title_font = pygame.font.Font(None, 80)  # para títulos grandes
        self.__bar_font = pygame.font.Font(None, 26)  # números dentro de las barras

        # El fondo se prepara UNA sola vez aquí, no en cada fotograma:
        # cargar y escalar una imagen es lento, y el bucle va a 60 FPS.
        self.__background: pygame.Surface | None = self.__load_background()
        # Franja semitransparente del suelo (también se crea una sola vez).
        self.__ground_band: pygame.Surface = self.__make_ground_band()
        # Franja negra semitransparente del HUD (se crea una sola vez).
        self.__hud_band = pygame.Surface(
            (Settings.SCREEN_WIDTH, Settings.HUD_HEIGHT), pygame.SRCALPHA
        )
        self.__hud_band.fill((0, 0, 0, Settings.HUD_ALPHA))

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

    def __load_background(self) -> pygame.Surface | None:
        """Carga la imagen de fondo, la ajusta a la ventana y la oscurece un poco.

        Devuelve None si la imagen no existe: así el juego sigue funcionando
        (con un color liso) aunque alguien borre o mueva el archivo.
        """
        try:
            # .convert() pasa la imagen al formato de la pantalla: así se
            # dibuja mucho más rápido en cada fotograma.
            image = pygame.image.load(self.__BG_IMAGE_PATH).convert()
        except (FileNotFoundError, pygame.error):
            return None

        # smoothscale estira la imagen al tamaño exacto de la ventana
        # suavizando los bordes (si la imagen ya mide 800x600, no cambia nada).
        size = (Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT)
        image = pygame.transform.smoothscale(image, size)

        # Capa negra semitransparente encima: oscurece un poco el fondo para
        # que el jugador y los objetos que caen destaquen sobre las estrellas.
        # SRCALPHA = la superficie admite transparencia.
        # El 4º número del color es la opacidad: 0 = invisible, 255 = opaco.
        shade = pygame.Surface(size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 70))
        image.blit(shade, (0, 0))
        return image

    def __make_ground_band(self) -> pygame.Surface:
        """Crea la franja oscura y semitransparente que hace de suelo."""
        height = Settings.SCREEN_HEIGHT - self.__GROUND_Y  # 80 píxeles
        band = pygame.Surface((Settings.SCREEN_WIDTH, height), pygame.SRCALPHA)
        band.fill((5, 10, 30, 190))  # casi negro, algo transparente
        return band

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
        """Cerrar la ventana, ESC para salir, ESPACIO para empezar, FLECHA ARRIBA para saltar."""
        # pygame.event.get() devuelve todo lo que ha pasado desde el último
        # fotograma: teclas pulsadas, clic en la X de la ventana, etc.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  # clic en la X de la ventana
                self.__running = False
            elif event.type == pygame.KEYDOWN:  # se acaba de pulsar una tecla
                if event.key == pygame.K_ESCAPE:
                    self.__running = False
                elif event.key == pygame.K_UP:
                    # Flecha arriba = saltar (solo mientras se juega).
                    if self.__game_state == GameState.PLAYING:
                        self.__player.jump()
                elif event.key == pygame.K_SPACE:
                    # En MENU o GAME_OVER, espacio empieza partida.
                    if self.__game_state != GameState.PLAYING:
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
        # 1. Borramos el fotograma anterior pintando el fondo encima.
        #    blit(imagen, (0, 0)) pega la imagen desde la esquina de arriba
        #    a la izquierda. Si no hay imagen, usamos el color liso.
        if self.__background is not None:
            self.__screen.blit(self.__background, (0, 0))
        else:
            self.__screen.fill(self.__BG_COLOR)

        # 2. Dibujamos lo que toque según el estado.
        if self.__game_state == GameState.MENU:
            # Panel oscuro detrás del texto para que se lea sobre las estrellas.
            self.__draw_panel(pygame.Rect(140, 150, 520, 220))
            self.__draw_text("JUEGO POO", 215, title=True)
            self.__draw_text("Pulsa ESPACIO para empezar", 285)
            self.__draw_text("Flechas: moverse   Flecha arriba: saltar", 330)
        elif self.__game_state == GameState.PLAYING:
            # Suelo: primero la franja oscura (desde el suelo hasta abajo)...
            self.__screen.blit(self.__ground_band, (0, self.__GROUND_Y))
            # ...y encima una línea clara de 3 px que marca el borde.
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

            self.__draw_hud()
        else:  # GAME_OVER
            self.__draw_panel(pygame.Rect(110, 160, 580, 210))
            self.__draw_text("GAME OVER", 225, title=True)
            self.__draw_text(f"Puntuación: {self.__score}", 290)
            self.__draw_text("ESPACIO para jugar otra vez, ESC para salir", 335)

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

    def __draw_hud(self) -> None:
        """Marcador de arriba: franja negra con puntos, vida y escudo en barras."""
        # 1. Franja negra semitransparente: se lee bien, pero se ve el fondo.
        self.__screen.blit(self.__hud_band, (0, 0))

        # 2. Puntos a la izquierda.
        bar_y = (Settings.HUD_HEIGHT - Settings.HUD_BAR_HEIGHT) // 2
        score = self.__font.render(f"Puntos: {self.__score}", True, self.__TEXT_COLOR)
        self.__blit_with_shadow(score, (14, (Settings.HUD_HEIGHT - score.get_height()) // 2))

        # 3. Barras a la derecha: vida y escudo (usamos los getters porque
        #    la vida y el escudo del jugador son privados).
        health = self.__player.get_health()
        right = Settings.SCREEN_WIDTH - 14
        shield_x = right - Settings.HUD_BAR_WIDTH
        health_x = shield_x - 30 - Settings.HUD_BAR_WIDTH
        self.__draw_bar(
            health_x, bar_y, health, Settings.PLAYER_MAX_HEALTH,
            self.__health_color(health), "+",
        )
        self.__draw_bar(
            shield_x, bar_y, self.__player.get_shield(), Settings.PLAYER_MAX_SHIELD,
            self.__SHIELD_BAR_COLOR, "",
        )

    def __health_color(self, health: int) -> tuple[int, int, int]:
        """Verde con mucha vida, amarillo a media vida y rojo con poca."""
        fraction = health / Settings.PLAYER_MAX_HEALTH
        if fraction > 0.5:
            return self.__HEALTH_HIGH_COLOR
        if fraction > 0.25:
            return self.__HEALTH_MID_COLOR
        return self.__HEALTH_LOW_COLOR

    def __draw_bar(
        self, x: int, y: int, value: int, maximum: int,
        color: tuple[int, int, int], icon: str,
    ) -> None:
        """Dibuja una barra rellena según value/maximum con el número dentro.

        icon "+" = cruz de vida; "" = escudo (se dibuja un rombo).
        """
        w, h = Settings.HUD_BAR_WIDTH, Settings.HUD_BAR_HEIGHT
        back = pygame.Rect(x, y, w, h)

        # Fondo gris oscuro (la parte "vacía" de la barra).
        pygame.draw.rect(self.__screen, (40, 40, 50), back, border_radius=4)
        # Relleno: tan ancho como la proporción de vida/escudo que queda.
        fill_width = int(w * max(0, min(value, maximum)) / maximum)
        if fill_width > 0:
            fill = pygame.Rect(x, y, fill_width, h)
            pygame.draw.rect(self.__screen, color, fill, border_radius=4)
        pygame.draw.rect(self.__screen, (230, 230, 230), back, width=2, border_radius=4)

        # Icono a la izquierda de la barra.
        icon_center = (x - 13, y + h // 2)
        if icon == "+":  # cruz de vida
            pygame.draw.rect(self.__screen, color, (icon_center[0] - 3, icon_center[1] - 9, 6, 18))
            pygame.draw.rect(self.__screen, color, (icon_center[0] - 9, icon_center[1] - 3, 18, 6))
        else:  # rombo de escudo
            cx, cy = icon_center
            pygame.draw.polygon(
                self.__screen, color, [(cx, cy - 10), (cx + 8, cy), (cx, cy + 10), (cx - 8, cy)]
            )

        # Número centrado dentro de la barra, con sombra para que se lea.
        number = self.__bar_font.render(str(value), True, self.__TEXT_COLOR)
        self.__blit_with_shadow(number, number.get_rect(center=back.center).topleft)

    def __draw_text(self, text: str, y: int, title: bool = False) -> None:
        """Escribe un texto centrado horizontalmente a la altura y.

        Con title=True usa la fuente grande y el color dorado.
        """
        font = self.__title_font if title else self.__font
        color = self.__TITLE_COLOR if title else self.__TEXT_COLOR
        surface = font.render(text, True, color)
        # get_rect(center=...) coloca el centro del texto en mitad de la
        # pantalla (en horizontal) y a la altura y.
        rect = surface.get_rect(center=(Settings.SCREEN_WIDTH // 2, y))
        self.__blit_with_shadow(surface, rect.topleft)

    def __blit_with_shadow(self, surface: pygame.Surface, pos: tuple[int, int]) -> None:
        """Pega un texto con una sombra negra 2 px abajo a la derecha.

        La sombra hace que el texto se lea aunque detrás haya estrellas.
        """
        # Hacemos una copia del texto pintada de negro: es la sombra.
        shadow = surface.copy()
        # BLEND_RGB_MULT multiplica los colores: por (0, 0, 0) todo queda
        # negro, pero se conserva la forma de las letras.
        shadow.fill(self.__SHADOW_COLOR, special_flags=pygame.BLEND_RGB_MULT)
        self.__screen.blit(shadow, (pos[0] + 2, pos[1] + 2))
        self.__screen.blit(surface, pos)

    def __draw_panel(self, rect: pygame.Rect) -> None:
        """Dibuja un rectángulo oscuro semitransparente con esquinas redondeadas."""
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        # border_radius = radio de las esquinas redondeadas, en píxeles.
        pygame.draw.rect(panel, (5, 10, 30, 170), panel.get_rect(), border_radius=16)
        # Borde fino dorado, a juego con las estrellas del fondo.
        pygame.draw.rect(panel, (255, 215, 90, 120), panel.get_rect(), width=2, border_radius=16)
        self.__screen.blit(panel, rect.topleft)
