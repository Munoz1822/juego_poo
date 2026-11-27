"""Configuración general del juego.

En el UML, Settings es una clase «utility»: solo guarda constantes y nunca
se crean objetos de ella. Las demás clases la consultan, por ejemplo
Settings.SCREEN_WIDTH.
"""


class Settings:
    """Constantes de configuración compartidas por todo el juego."""

    SCREEN_WIDTH: int = 800  # ancho de la ventana en píxeles
    SCREEN_HEIGHT: int = 600  # alto de la ventana en píxeles
    FPS: int = 60  # fotogramas por segundo del bucle principal
