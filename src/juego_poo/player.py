"""Jugador controlado por el usuario.

Player hereda de GameObject. Se mueve a izquierda y derecha, salta, cae
por la gravedad y tiene vida y escudo. Cuando recibe daño, el escudo lo
absorbe primero y lo que sobra se resta de la vida.

Visibilidad del UML en Python:
    -  privado   -> dos guiones bajos (__health, __shield...)
    #  protegido -> un guion bajo (_x, _y, _speed: vienen de GameObject)
    +  público   -> sin guion (move, jump, get_health...)

Qué hereda de GameObject (no hace falta volver a escribirlo):
    _x, _y        posición (float, para moverse "con decimales")
    _speed        velocidad horizontal
    rect          rectángulo de Pygame: sirve para dibujar y para colisiones
    _update_rect  copia _x, _y dentro de rect después de moverse

Recordatorio: en Pygame el eje Y crece HACIA ABAJO.
    y = 0 es el borde de arriba de la ventana.
    Subir = restar a y.   Bajar = sumar a y.
"""

# Path sirve para construir rutas de archivos en cualquier sistema operativo.
from pathlib import Path

import pygame

from .game_object import GameObject
from .settings import Settings


# "class Player(GameObject)" = Player ES UN GameObject (herencia).
class Player(GameObject):
    """Personaje del jugador."""

    # ---------- Constantes de clase ----------
    # En el UML: - GRAVITY y - JUMP_STRENGTH. Son iguales para todos los
    # jugadores, por eso van aquí (en la clase) y no dentro de __init__.

    __GRAVITY: float = 0.6  # cuánto aumenta la velocidad de caída en cada fotograma
    __JUMP_STRENGTH: float = 12.0  # velocidad hacia arriba al empezar el salto

    # Colores en formato RGB: (rojo, verde, azul), cada uno de 0 a 255.
    __COLOR = (60, 120, 220)  # azul (solo si no se encuentra la imagen)
    __SHIELD_COLOR = (250, 210, 60)  # amarillo

    # ---------- Imagen del jugador (sprite) ----------
    # "Sprite" = imagen de un personaje en un juego 2D.
    # La nutria es un PNG con fondo transparente, en src/juego_poo/assets/.
    __SPRITE_PATH = Path(__file__).parent / "assets" / "nutria.png"
    __SPRITE_HEIGHT = 110  # alto en píxeles con el que se dibuja la nutria

    # Las imágenes se guardan en la CLASE (no en cada objeto) para cargarlas
    # una sola vez aunque se creen muchos jugadores (uno por partida).
    # Empiezan en None = "todavía no se han cargado".
    __sprite_right: pygame.Surface | None = None  # mirando a la derecha
    __sprite_left: pygame.Surface | None = None  # la misma, volteada
    __sprite_tried: bool = False  # ¿ya intentamos cargarla?

    def __init__(
        self,
        x: float,
        ground_y: float,
        width: int = 50,
        height: int = 80,  # algo más alto que ancho: la nutria es alta
        speed: float = 5.0,
        health: int = Settings.PLAYER_MAX_HEALTH,
        max_shield: int = Settings.PLAYER_MAX_SHIELD,
    ) -> None:
        """Crea al jugador de pie sobre el suelo.

        x         posición horizontal inicial (borde izquierdo)
        ground_y  altura (en píxeles) a la que está la línea del suelo
        Los demás parámetros tienen valor por defecto: si no se pasan,
        se usan esos números.
        """
        # El jugador empieza de pie sobre el suelo: su parte de arriba
        # está a "height" píxeles por encima de ground_y.
        # super().__init__(...) llama al __init__ de GameObject, que crea
        # _x, _y, _speed y rect. Así no repetimos ese código.
        super().__init__(x, ground_y - height, width, height, speed)

        # Atributos propios de Player (privados: "-" en el UML).
        self.__ground_y: float = ground_y  # dónde está el suelo
        self.__velocity_y: float = 0.0  # velocidad vertical (negativa = sube)
        self.__on_ground: bool = True  # ¿está apoyado? (solo así puede saltar)
        self.__health: int = health  # vida actual
        self.__shield: int = 0  # escudo actual (empieza sin escudo)
        self.__max_shield: int = max_shield  # tope de escudo
        self.__facing_left: bool = False  # ¿mira a la izquierda? (para voltear la imagen)

    # ---------- Movimiento ----------

    def move(self, dx: int) -> None:
        """Mueve en horizontal. dx = -1 izquierda, 1 derecha, 0 quieto."""
        # dx solo indica la dirección; _speed indica cuántos píxeles.
        # Ejemplo: dx = 1 y _speed = 5  ->  avanza 5 píxeles a la derecha.
        self._x += dx * self._speed

        # Recordamos hacia dónde mira, para dibujar la nutria girada.
        # Si dx es 0 (quieto) no cambia: sigue mirando a donde miraba.
        if dx < 0:
            self.__facing_left = True
        elif dx > 0:
            self.__facing_left = False

        # No dejamos que salga de la ventana.
        # max_x = la x más grande posible sin que el jugador se salga
        # por la derecha (ancho de pantalla menos ancho del jugador).
        max_x = Settings.SCREEN_WIDTH - self.rect.width
        # min(self._x, max_x) -> si se pasa por la derecha, lo deja en max_x.
        # max(0, ...)         -> si se pasa por la izquierda, lo deja en 0.
        self._x = max(0, min(self._x, max_x))

        # Hemos cambiado _x: hay que actualizar el rectángulo.
        self._update_rect()

    def jump(self) -> None:
        """Salta, pero solo si está apoyado en el suelo."""
        # Sin esta comprobación se podría saltar en el aire infinitas veces.
        if self.__on_ground:
            # En Pygame el eje Y crece hacia abajo: subir es velocidad negativa.
            # Aquí NO movemos al jugador: solo le damos velocidad.
            # Quien lo mueve de verdad es apply_gravity(), fotograma a fotograma.
            self.__velocity_y = -self.__JUMP_STRENGTH
            self.__on_ground = False

    def apply_gravity(self) -> None:
        """Se llama en cada fotograma: acelera hacia abajo y frena en el suelo."""
        # 1. La gravedad suma un poco de velocidad hacia abajo cada fotograma.
        #    Tras saltar: -12 -> -11.4 -> -10.8 ... -> 0 (punto más alto)
        #    -> 0.6 -> 1.2 ... (empieza a caer). Eso dibuja una parábola.
        self.__velocity_y += self.__GRAVITY

        # 2. Movemos al jugador según su velocidad vertical.
        self._y += self.__velocity_y

        # 3. ¿Ha atravesado el suelo? La y del jugador es su borde de ARRIBA,
        #    así que estará "de pie" cuando y = suelo - su altura.
        suelo = self.__ground_y - self.rect.height
        if self._y >= suelo:
            self._y = suelo  # lo colocamos justo encima del suelo
            self.__velocity_y = 0.0  # deja de caer
            self.__on_ground = True  # ya puede volver a saltar

        # 4. Hemos cambiado _y: actualizamos el rectángulo.
        self._update_rect()

    # ---------- Vida y escudo ----------

    def take_damage(self, amount: int) -> None:
        """Resta daño: primero al escudo y lo que sobre a la vida."""
        # absorbido = la parte del daño que se come el escudo.
        # Ejemplo: escudo 15, daño 20 -> absorbido = 15.
        absorbido = min(self.__shield, amount)
        self.__shield -= absorbido  # escudo: 15 - 15 = 0

        # Lo que no absorbió el escudo (20 - 15 = 5) se resta de la vida.
        # max(0, ...) evita que la vida sea negativa.
        self.__health = max(0, self.__health - (amount - absorbido))

    def recharge_shield(self, amount: int) -> None:
        """Suma escudo sin pasar de max_shield."""
        # min(...) hace de "tope": si la suma pasa de max_shield, se queda
        # en max_shield. Ejemplo: escudo 40 + 25 = 65 -> se queda en 50.
        self.__shield = min(self.__max_shield, self.__shield + amount)

    def is_dead(self) -> bool:
        """True si la vida ha llegado a 0. Game lo usa para pasar a GAME_OVER."""
        return self.__health <= 0

    # Getters: como __health y __shield son privados, otras clases no pueden
    # leerlos directamente. Estos métodos públicos les dejan CONSULTAR el
    # valor sin poder cambiarlo (encapsulación). Game los usa para el marcador.

    def get_health(self) -> int:
        """Devuelve la vida actual."""
        return self.__health

    def get_shield(self) -> int:
        """Devuelve el escudo actual."""
        return self.__shield

    # ---------- Dibujo ----------

    @classmethod
    def __load_sprites(cls) -> None:
        """Carga la nutria una sola vez y prepara sus dos versiones.

        @classmethod = el método trabaja con la CLASE (cls), no con un
        objeto concreto (self). Así las imágenes se comparten entre todos.
        """
        cls.__sprite_tried = True  # aunque falle, no lo volvemos a intentar
        try:
            image = pygame.image.load(cls.__SPRITE_PATH)
        except (FileNotFoundError, pygame.error):
            return  # sin imagen: draw() dibujará el rectángulo azul

        try:
            # convert_alpha() acelera el dibujo y conserva la transparencia.
            # Solo funciona si ya hay ventana abierta; si no, seguimos sin él.
            image = image.convert_alpha()
        except pygame.error:
            pass

        # La imagen ya viene guardada con el alto exacto (__SPRITE_HEIGHT), así
        # no se reescala y se ve nítida. Si alguien cambia el número o la
        # imagen, la escalamos manteniendo la proporción: ancho = alto × (ancho/alto).
        if image.get_height() != cls.__SPRITE_HEIGHT:
            width = round(cls.__SPRITE_HEIGHT * image.get_width() / image.get_height())
            image = pygame.transform.smoothscale(image, (width, cls.__SPRITE_HEIGHT))
        cls.__sprite_right = image
        # flip(imagen, True, False) = espejo horizontal (izquierda <-> derecha).
        cls.__sprite_left = pygame.transform.flip(cls.__sprite_right, True, False)

    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja la nutria (girada según la dirección) y, si hay escudo, una burbuja."""
        # draw() es abstracto en GameObject: aquí Player dice CÓMO se dibuja
        # (polimorfismo: cada hija de GameObject se dibuja a su manera).
        # surface = la pantalla (o la superficie) donde se pinta.

        # La imagen se carga la primera vez que se dibuja (no en __init__),
        # porque para cargarla bien Pygame necesita la ventana ya abierta.
        if not Player.__sprite_tried:
            Player.__load_sprites()

        sprite = Player.__sprite_left if self.__facing_left else Player.__sprite_right
        if sprite is None:
            # Plan B si falta la imagen: el rectángulo azul de siempre.
            pygame.draw.rect(surface, self.__COLOR, self.rect)
            if self.__shield > 0:
                pygame.draw.rect(surface, self.__SHIELD_COLOR, self.rect, width=4)
            return

        # Colocamos la nutria con los pies sobre el suelo y centrada en el
        # rectángulo de colisiones. midbottom = punto central del borde de abajo.
        # Ojo: la imagen es algo más grande que self.rect (50x50); las
        # colisiones siguen usando self.rect, que queda en el cuerpo.
        sprite_rect = sprite.get_rect(midbottom=self.rect.midbottom)

        if self.__shield > 0:
            self.__draw_shield_bubble(surface, sprite_rect)
        surface.blit(sprite, sprite_rect)

    def __draw_shield_bubble(self, surface: pygame.Surface, around: pygame.Rect) -> None:
        """Dibuja una burbuja amarilla semitransparente alrededor de la nutria."""
        # inflate(20, 12) = el mismo rectángulo, 20 px más ancho y 12 más alto.
        bubble_rect = around.inflate(20, 12)
        # Superficie con transparencia (SRCALPHA) del tamaño de la burbuja.
        bubble = pygame.Surface(bubble_rect.size, pygame.SRCALPHA)
        r, g, b = self.__SHIELD_COLOR
        # El 4º número es la opacidad (0 invisible, 255 opaco).
        pygame.draw.ellipse(bubble, (r, g, b, 45), bubble.get_rect())  # relleno suave
        pygame.draw.ellipse(bubble, (r, g, b, 200), bubble.get_rect(), width=3)  # borde
        surface.blit(bubble, bubble_rect)
