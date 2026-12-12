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

    GERM_BASE_SPEED: float = 4.0  # velocidad inicial de un germen (px/fotograma)
    GERM_SPEED_INCREASE: float = 0.05  # cuánto sube cada segundo aguantado
    GERM_MAX_SPEED: float = 9.0  # tope (se alcanza a los 100 segundos)

    SPAWN_INTERVAL_START: int = 45  # fotogramas entre objetos al empezar
    SPAWN_INTERVAL_DECREASE: float = 0.25  # fotogramas que se quitan por segundo
    SPAWN_INTERVAL_MIN: int = 15  # tope: nunca más de 4 objetos por segundo

    # Porcentaje de gérmenes entre los objetos que caen. Sube con el tiempo;
    # lo que queda se reparte entre vida y escudo (25 a 5, como al principio).
    GERM_CHANCE_START: float = 70.0  # % de gérmenes al empezar
    GERM_CHANCE_INCREASE: float = 0.2  # % que sube cada segundo aguantado
    GERM_CHANCE_MAX: float = 90.0  # tope (se alcanza a los 100 segundos)
