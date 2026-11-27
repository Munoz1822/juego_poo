"""Paquete del juego. main() es el punto de entrada (comando: uv run juego-poo)."""


def main() -> None:
    from .game import Game

    Game().run()
