"""Detecta qué objetos toca el jugador.

CollisionManager usa los rectángulos de Pygame (colliderect). Cuando el
jugador toca un objeto, se aplica su efecto y el objeto desaparece.
"""

from .item import Item
from .player import Player


class CollisionManager:
    """Comprueba choques entre el jugador y los objetos que caen."""

    def check_collisions(self, player: Player, items: list[Item]) -> int:
        """Aplica los efectos, quita los objetos tocados y devuelve los puntos."""
        puntos = 0
        for item in items[:]:  # recorremos una copia porque borramos de la lista
            if player.rect.colliderect(item.rect):
                puntos += item.apply_effect(player)
                items.remove(item)
        return puntos
