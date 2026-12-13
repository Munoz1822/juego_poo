"""Configuración general del juego.

En el UML, Settings es una clase «utility»: solo guarda constantes y nunca
se crean objetos de ella. Las demás clases la consultan, por ejemplo
Settings.SCREEN_WIDTH.

¿Por qué existe esta clase?
    Si el tamaño de la ventana estuviera escrito "a mano" (800, 600) en
    varios archivos, para cambiarlo habría que buscar y tocar todos.
    Con Settings, se cambia el número AQUÍ y todo el juego se adapta.

¿Por qué en el UML aparecen subrayados?
    Subrayado = estático = pertenece a la CLASE, no a un objeto.
    En Python eso es un atributo escrito dentro de la clase pero fuera de
    cualquier método (fuera de __init__).

Cómo se usa desde otro archivo:
    from .settings import Settings
    ancho = Settings.SCREEN_WIDTH      # sin crear Settings()
"""


class Settings:
    """Constantes de configuración compartidas por todo el juego."""

    # Las MAYÚSCULAS son la convención de Python para decir "esto es una
    # constante: léela, pero no la cambies mientras el juego funciona".

    SCREEN_WIDTH: int = 800  # ancho de la ventana en píxeles
    SCREEN_HEIGHT: int = 600  # alto de la ventana en píxeles

    # FPS = "frames per second" (fotogramas por segundo).
    # Game usa este número para que el bucle principal se repita 60 veces
    # por segundo. Más FPS = más fluido; menos FPS = el juego va más lento.
    FPS: int = 60

    # ---------- Dificultad progresiva ----------
    # Cuanto más tiempo aguanta el jugador, más rápido caen los gérmenes y
    # más a menudo aparecen objetos. Los topes evitan que sea imposible.

    GERM_BASE_SPEED: float = 5.0  # velocidad inicial de un germen (px/fotograma)
    GERM_SPEED_INCREASE: float = 0.12  # cuánto sube cada segundo aguantado
    GERM_MAX_SPEED: float = 12.0  # tope (se alcanza a los ~58 segundos)

    SPAWN_INTERVAL_START: int = 40  # fotogramas entre objetos al empezar
    SPAWN_INTERVAL_DECREASE: float = 0.5  # fotogramas que se quitan por segundo
    SPAWN_INTERVAL_MIN: int = 10  # tope: 6 objetos por segundo (a los 60 s)

    # Porcentaje de gérmenes entre los objetos que caen. Sube con el tiempo;
    # lo que queda se reparte entre vida y escudo (25 a 5, como al principio).
    GERM_CHANCE_START: float = 75.0  # % de gérmenes al empezar
    GERM_CHANCE_INCREASE: float = 0.3  # % que sube cada segundo aguantado
    GERM_CHANCE_MAX: float = 92.0  # tope (se alcanza a los ~57 segundos)

    # Grupos de gérmenes: a veces, en vez de uno, caen varios en fila.
    # La probabilidad de grupo sube con el tiempo hasta un tope.
    GERM_GROUP_CHANCE_START: float = 10.0  # % de gérmenes que salen en grupo al empezar
    GERM_GROUP_CHANCE_INCREASE: float = 1.0  # % que sube cada segundo
    GERM_GROUP_CHANCE_MAX: float = 50.0  # tope (a los 40 segundos)
    GERM_GROUP_MAX_SIZE: int = 3  # un grupo tiene 2 o 3 gérmenes
    GERM_GROUP_GAP: int = 40  # píxeles entre un germen y el siguiente del grupo

    # ---------- Jugador ----------
    PLAYER_MAX_HEALTH: int = 100  # vida al empezar (y máximo de la barra)
    PLAYER_MAX_SHIELD: int = 50  # tope de escudo (y máximo de su barra)

    # ---------- HUD (marcador de arriba) ----------
    HUD_HEIGHT: int = 44  # alto de la franja negra de arriba
    HUD_ALPHA: int = 160  # opacidad de la franja: 0 invisible, 255 negro total
    HUD_BAR_WIDTH: int = 170  # ancho de las barras de vida y escudo
    HUD_BAR_HEIGHT: int = 22  # alto de las barras
