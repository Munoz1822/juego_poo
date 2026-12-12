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
