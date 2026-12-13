# Juego POO

Juego en Python + Pygame construido a partir del diagrama UML de la asignatura.
El jugador se mueve por el suelo y salta para coger lo que cae del cielo:

- Comida sana (verde): suma puntos.
- Germen (rojo): quita vida (primero gasta el escudo).
- Escudo (amarillo): recarga el escudo.

La partida termina cuando la vida llega a 0.

## Cómo ejecutarlo

```
uv sync
uv run python main.py
```

Controles: flechas izquierda/derecha para moverse, FLECHA ARRIBA para saltar, ESPACIO para empezar, ESC para salir.

## Pruebas

```
uv run pytest
```

## Estructura

```
juego_poo/
├── main.py                     punto de entrada
├── probar_player.py            prueba visual solo del jugador
├── src/juego_poo/
│   ├── settings.py             Settings («utility»): tamaño de ventana y FPS
│   ├── game_state.py           GameState («enumeration»): MENU, PLAYING, GAME_OVER
│   ├── game_object.py          GameObject (abstracta): posición, velocidad, rect
│   ├── player.py               Player: movimiento, salto, vida y escudo
│   ├── item.py                 Item (abstracta): caer, salir de pantalla, efecto
│   ├── healthy_food.py         HealthyFood: da puntos
│   ├── germ.py                 Germ: hace daño
│   ├── shield_item.py          ShieldItem: recarga escudo
│   ├── item_spawner.py         ItemSpawner («factory»): crea objetos al azar
│   ├── collision_manager.py    CollisionManager: choques jugador-objetos
│   └── game.py                 Game: bucle principal y estados
└── tests/                      pruebas con pytest
```
