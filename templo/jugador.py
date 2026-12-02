"""El jugador (el arqueologo): como se mueve, salta, pierde corazones y se anima.

Hay dos clases:
    AnimacionJugador   elige y dibuja el dibujito (sprite) correcto
    Jugador            la fisica: caminar, saltar, gravedad, corazones

Los numeros que puedes cambiar (velocidad, salto, corazones...) estan en config.py.
"""
import math
import os
import pygame
from .config import (
    GRAVEDAD, VELOCIDAD, FUERZA_SALTO, CORAZONES_POR_NIVEL, FRAMES_INVULNERABLE, EMPUJE_ENEMIGO,
)
from .recursos import CARPETA_IMAGENES


# =============================================================== ANIMACION
class AnimacionJugador:
    """Usa la hoja de dibujitos recursos/imagenes/jugador_hoja.png
    (11 cuadros de 32x32 en una fila):

        0-1   quieto        2-7   caminando (6 cuadros)
        8     salto subiendo   9  salto cayendo      10  herido
    """
    LADO = 32                 # tamano de cada cuadro de la hoja
    TICKS_POR_PASO = 5        # cuanto dura cada cuadro de la caminata
    CUADROS_NECESARIOS = 11

    QUIETO = (0, 1)
    CAMINA = (2, 3, 4, 5, 6, 7)
    SALTA, CAE, HERIDO = 8, 9, 10

    def __init__(self):
        lado = self.LADO
        self.derecha = []     # los cuadros mirando a la derecha

        # Cortamos la hoja en cuadritos de 32x32
        ruta = os.path.join(CARPETA_IMAGENES, "jugador_hoja.png")
        if os.path.exists(ruta):
            hoja = pygame.image.load(ruta).convert_alpha()
            if hoja.get_height() == lado and hoja.get_width() >= lado * self.CUADROS_NECESARIOS:
                for i in range(hoja.get_width() // lado):
                    self.derecha.append(hoja.subsurface((i * lado, 0, lado, lado)).copy())

        # Si no hay hoja, usamos un cuadro rojo
        if len(self.derecha) < self.CUADROS_NECESARIOS:
            cuadro = pygame.Surface((lado, lado), pygame.SRCALPHA)
            cuadro.fill((229, 72, 59), (3, lado - 26, 26, 26))
            self.derecha = [cuadro] * self.CUADROS_NECESARIOS

        # Los mismos cuadros pero volteados, para cuando mira a la izquierda
        self.izquierda = []
        for cuadro in self.derecha:
            self.izquierda.append(pygame.transform.flip(cuadro, True, False))

        # Aura morada que se ve cuando los controles estan invertidos
        self.aura = pygame.Surface((56, 56), pygame.SRCALPHA)
        pygame.draw.circle(self.aura, (155, 120, 245, 45), (28, 28), 26)
        pygame.draw.circle(self.aura, (190, 160, 255, 110), (28, 28), 26, 2)

        self.mirando = 1      # 1 = derecha, -1 = izquierda
        self.tiempo = 0
        self.cuadro = 0       # cual cuadro de la hoja se dibuja ahora

    def actualizar(self, direccion, en_suelo, velocidad_y, herido):
        """Se llama una vez por cuadro del juego.
        direccion: -1 (izquierda), 0 (quieto) o 1 (derecha)."""
        self.tiempo += 1
        if direccion > 0:
            self.mirando = 1
        elif direccion < 0:
            self.mirando = -1

        if herido:
            self.cuadro = self.HERIDO
        elif not en_suelo:
            if velocidad_y < 0:
                self.cuadro = self.SALTA
            else:
                self.cuadro = self.CAE
        elif direccion != 0:
            paso = (self.tiempo // self.TICKS_POR_PASO) % len(self.CAMINA)
            self.cuadro = self.CAMINA[paso]
        else:
            # Casi siempre el cuadro 0; cada ~3 segundos parpadea un instante
            if self.tiempo % 170 >= 155:
                self.cuadro = self.QUIETO[1]
            else:
                self.cuadro = self.QUIETO[0]

    def dibujar(self, superficie, rect, cam_x, cam_y, invertido, invulnerable):
        """Dibuja al arqueologo con los pies sobre la parte de abajo de su caja."""
        centro_x = rect.centerx - cam_x
        base_y = rect.bottom - cam_y

        if invertido:
            pulso = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 180)
            self.aura.set_alpha(int(150 + 105 * pulso))
            superficie.blit(self.aura, self.aura.get_rect(center=(centro_x, base_y - 13)))

        if self.mirando > 0:
            imagen = self.derecha[self.cuadro]
        else:
            imagen = self.izquierda[self.cuadro]

        # Al ser golpeado parpadea (medio transparente cada 4 cuadros)
        if invulnerable and (self.tiempo // 4) % 2 == 1:
            imagen.set_alpha(110)
        else:
            imagen.set_alpha(255)
        superficie.blit(imagen, imagen.get_rect(midbottom=(centro_x, base_y)))


# ================================================================ JUGADOR
class Jugador:
    """El arqueologo: su caja de colision, su fisica, sus corazones y su animacion."""

    def __init__(self):
        self.rect = pygame.Rect(40, 514, 26, 26)   # la caja con la que choca
        self.animacion = AnimacionJugador()
        self.reiniciar(self.rect.topleft)

    def reiniciar(self, posicion):
        """Lo pone en 'posicion' con todos los corazones (se usa al cargar un nivel)."""
        self.rect.topleft = posicion
        self.velocidad_y = 0                # positivo = cayendo, negativo = subiendo
        self.en_suelo = False
        self.velocidad = VELOCIDAD          # velocidad al caminar (el jefe azul la baja)
        self.movimiento_x = 0               # -1, 0 o 1: hacia donde empuja (para la animacion)
        self.empuje_x = 0.0                 # empujon horizontal despues de un golpe
        self.corazones = CORAZONES_POR_NIVEL
        self.corazones_tope = CORAZONES_POR_NIVEL   # cuantos huecos de corazon se muestran
        self.invulnerable = 0               # cuadros que faltan para que te puedan golpear otra vez

    # ------------------------------------------------------------ movimiento
    def mover(self, teclas, obstaculos, ancho_mapa, invertido):
        """Camina, salta y cae. 'obstaculos' es la lista de rectangulos solidos."""
        # --- Izquierda y derecha ---
        mover = 0
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            mover = 1
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            mover = -1
        if invertido:
            mover = -mover          # el jefe rojo: izquierda es derecha y derecha es izquierda
        self.movimiento_x = mover

        # El empujon de un golpe se suma al movimiento y se va apagando solo
        dx = mover * self.velocidad + int(self.empuje_x)
        self.empuje_x *= 0.82
        if abs(self.empuje_x) < 0.8:
            self.empuje_x = 0.0

        # Movemos y, si chocamos con algo, nos paramos pegados a el
        rect = self.rect
        rect.x += dx
        rect.x = max(0, min(ancho_mapa - rect.width, rect.x))   # no salirse del mapa
        for obstaculo in obstaculos:
            if rect.colliderect(obstaculo):
                if dx > 0:
                    rect.right = obstaculo.left
                elif dx < 0:
                    rect.left = obstaculo.right

        # --- Salto ---  Normal: flecha arriba / W / espacio.   Invertido: flecha abajo / S.
        if invertido:
            quiere_saltar = teclas[pygame.K_DOWN] or teclas[pygame.K_s]
        else:
            quiere_saltar = teclas[pygame.K_UP] or teclas[pygame.K_w] or teclas[pygame.K_SPACE]
        if quiere_saltar and self.en_suelo:
            self.velocidad_y = FUERZA_SALTO

        # --- Gravedad ---
        self.velocidad_y = min(self.velocidad_y + GRAVEDAD, 14)
        rect.y += self.velocidad_y
        for obstaculo in obstaculos:
            if rect.colliderect(obstaculo):
                if self.velocidad_y > 0:
                    rect.bottom = obstaculo.top      # caimos sobre algo
                else:
                    rect.top = obstaculo.bottom      # nos pegamos la cabeza
                self.velocidad_y = 0

        # Estamos en el suelo si hay algo solido justo debajo de los pies
        self.en_suelo = False
        if self.velocidad_y >= 0:
            for obstaculo in obstaculos:
                if rect.move(0, 1).colliderect(obstaculo):
                    self.en_suelo = True

    def actualizar_estado(self):
        """Una vez por cuadro: elige el dibujito de la animacion."""
        recien_herido = self.invulnerable > FRAMES_INVULNERABLE - 24
        self.animacion.actualizar(self.movimiento_x, self.en_suelo, self.velocidad_y, recien_herido)

    # ------------------------------------------------------------------ vida
    def esta_invulnerable(self):
        return self.invulnerable > 0

    def recibir_golpe(self, desde_x, rebote):
        """Pierde UN corazon. Devuelve True si se quedo sin corazones.
        Si sobrevive: queda invulnerable un rato y sale rebotado.
        desde_x = posicion x de lo que lo golpeo (para empujarlo al lado contrario)."""
        self.corazones -= 1
        if self.corazones <= 0:
            return True

        self.invulnerable = FRAMES_INVULNERABLE
        self.velocidad_y = rebote
        self.en_suelo = False
        if desde_x is None:
            self.empuje_x = 0.0
        elif self.rect.centerx >= desde_x:
            self.empuje_x = float(EMPUJE_ENEMIGO)      # lo golpearon desde la izquierda: sale a la derecha
        else:
            self.empuje_x = float(-EMPUJE_ENEMIGO)
        return False

    def ganar_corazon(self):
        self.corazones += 1
        self.corazones_tope = max(self.corazones_tope, self.corazones)

    def dibujar(self, superficie, cam_x, cam_y, invertido):
        self.animacion.dibujar(superficie, self.rect, cam_x, cam_y, invertido,
                               self.esta_invulnerable())
