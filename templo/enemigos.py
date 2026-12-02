"""Los enemigos. Todos te quitan un corazon al tocarlos.

    Guardian (E)     idolo de piedra que patrulla; lo puedes matar pisandolo
    Murcielago (M)   vuela en ondas y atraviesa paredes
    Sombra (e)       duerme hasta que te acercas y entonces te persigue

Los numeros (velocidades, distancias...) estan en config.py.
"""
import math
import pygame
from .config import (
    GRAVEDAD, VEL_GUARDIAN, PISAR_GUARDIAN, AMPLITUD_X, AMPLITUD_Y,
    RADIO_DESPERTAR, RADIO_OLVIDAR, VEL_SOMBRA, VEL_SOMBRA_VOLVER,
)
from .recursos import cargar_imagen


class Enemigo:
    """Lo que tienen en comun todos los enemigos. Cada tipo de enemigo
    (Guardian, Murcielago, Sombra) completa lo suyo."""
    pisable = False      # True = se puede matar saltando encima

    def __init__(self, cx, cy):
        self.rect = pygame.Rect(0, 0, 24, 26)
        self.rect.center = (cx, cy)
        self.vivo = True
        self.tiempo = 0

    def zona_peligro(self):
        """La zona que te hace dano: un poco mas chica que el dibujo, para que sea justo."""
        return self.rect.inflate(-4, -4)

    def actualizar(self, jugador, solidos):
        pass

    def dibujar(self, superficie, cam_x, cam_y):
        pass


class Guardian(Enemigo):
    """Idolo de piedra: patrulla de lado a lado sobre la plataforma."""
    pisable = PISAR_GUARDIAN

    def __init__(self, cx, cy):
        super().__init__(cx, cy)
        self.rect.midbottom = (cx, cy + 16)    # nace parado sobre el cuadro de abajo
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.vy = 0.0                          # velocidad vertical (para caer)
        self.dir = 1                           # 1 = va a la derecha, -1 = a la izquierda
        self.en_suelo = False

        self.imagen_derecha = cargar_imagen("enemigo_guardian.png", (32, 32), (150, 60, 40))
        self.imagen_izquierda = pygame.transform.flip(self.imagen_derecha, True, False)

    def actualizar(self, jugador, solidos):
        self.tiempo += 1

        # 1) Gravedad
        self.vy = min(self.vy + GRAVEDAD, 10)
        self.y += self.vy
        self.rect.y = round(self.y)
        self.en_suelo = False
        for s in solidos:
            if self.rect.colliderect(s):
                if self.vy > 0:
                    self.rect.bottom = s.top
                    self.en_suelo = True
                else:
                    self.rect.top = s.bottom
                self.y = float(self.rect.y)
                self.vy = 0.0

        # 2) Caminar; si choca con una pared, da la vuelta
        self.x += self.dir * VEL_GUARDIAN
        self.rect.x = round(self.x)
        for s in solidos:
            if self.rect.colliderect(s):
                if self.dir > 0:
                    self.rect.right = s.left
                else:
                    self.rect.left = s.right
                self.x = float(self.rect.x)
                self.dir *= -1
                break

        # 3) Si va a caerse de la plataforma, da la vuelta
        if self.en_suelo:
            if self.dir > 0:
                punto_x = self.rect.right + 2
            else:
                punto_x = self.rect.left - 3
            punto_y = self.rect.bottom + 2
            hay_piso = False
            for s in solidos:
                if s.collidepoint((punto_x, punto_y)):
                    hay_piso = True
            if not hay_piso:
                self.dir *= -1

    def dibujar(self, superficie, cam_x, cam_y):
        if self.dir < 0:
            imagen = self.imagen_izquierda
        else:
            imagen = self.imagen_derecha
        # Un pequeno "pasito" al caminar
        salto = 0
        if (self.tiempo // 8) % 2 == 1:
            salto = 1
        posicion = (self.rect.centerx - cam_x, self.rect.bottom - cam_y - salto)
        superficie.blit(imagen, imagen.get_rect(midbottom=posicion))


class Murcielago(Enemigo):
    """Vuela en ondas alrededor de su punto de origen y atraviesa las paredes."""

    def __init__(self, cx, cy):
        super().__init__(cx, cy)
        self.origen = (cx, cy)
        self.imagen1 = cargar_imagen("enemigo_murcielago1.png", (32, 32), (120, 40, 160))
        self.imagen2 = cargar_imagen("enemigo_murcielago2.png", (32, 32), (120, 40, 160))

    def actualizar(self, jugador, solidos):
        self.tiempo += 1
        self.rect.centerx = self.origen[0] + int(math.sin(self.tiempo * 0.025) * AMPLITUD_X)
        self.rect.centery = self.origen[1] + int(math.sin(self.tiempo * 0.07) * AMPLITUD_Y)

    def dibujar(self, superficie, cam_x, cam_y):
        if (self.tiempo // 8) % 2 == 0:
            imagen = self.imagen1      # alas arriba
        else:
            imagen = self.imagen2      # alas abajo
        posicion = (self.rect.centerx - cam_x, self.rect.centery - cam_y)
        superficie.blit(imagen, imagen.get_rect(center=posicion))


class Sombra(Enemigo):
    """Duerme hasta que te acercas, entonces te persigue. Si te alejas, vuelve a su sitio."""

    def __init__(self, cx, cy):
        super().__init__(cx, cy)
        self.origen = (cx, cy)
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        self.despierta = False
        self.imagen = cargar_imagen("enemigo_sombra.png", (32, 32), (30, 200, 180))

    def actualizar(self, jugador, solidos):
        self.tiempo += 1

        # Distancia al jugador
        dx = jugador.centerx - self.x
        dy = jugador.centery - self.y
        distancia = math.hypot(dx, dy)

        if distancia < RADIO_DESPERTAR:
            self.despierta = True
        elif distancia > RADIO_OLVIDAR:
            self.despierta = False

        # Despierta: va hacia el jugador. Dormida: vuelve a su punto de origen.
        if self.despierta:
            objetivo = jugador.center
            velocidad = VEL_SOMBRA
        else:
            objetivo = self.origen
            velocidad = VEL_SOMBRA_VOLVER

        falta_x = objetivo[0] - self.x
        falta_y = objetivo[1] - self.y
        falta = math.hypot(falta_x, falta_y)
        if falta > 1:
            self.x += falta_x / falta * velocidad
            self.y += falta_y / falta * velocidad
        self.rect.center = (round(self.x), round(self.y))

    def dibujar(self, superficie, cam_x, cam_y):
        flota = math.sin(self.tiempo * 0.08) * 3
        # Dormida se ve tenue; despierta, a toda su forma
        if self.despierta:
            self.imagen.set_alpha(255)
        else:
            self.imagen.set_alpha(110)
        posicion = (self.rect.centerx - cam_x, self.rect.centery - cam_y + flota)
        superficie.blit(self.imagen, self.imagen.get_rect(center=posicion))


# ===================================================== funciones para el escenario
def crear_enemigos(inicios):
    """inicios = lista de (x, y, letra) que arma el Escenario al leer el mapa."""
    enemigos = []
    for x, y, letra in inicios:
        if letra == "E":
            enemigos.append(Guardian(x, y))
        elif letra == "M":
            enemigos.append(Murcielago(x, y))
        elif letra == "e":
            enemigos.append(Sombra(x, y))
    return enemigos


def actualizar_enemigos(enemigos, jugador, solidos):
    for e in enemigos:
        if e.vivo:
            e.actualizar(jugador, solidos)


def dibujar_enemigos(superficie, enemigos, cam_x, cam_y):
    for e in enemigos:
        if e.vivo:
            e.dibujar(superficie, cam_x, cam_y)


def revisar_contacto(enemigos, jugador, velocidad_y, invulnerable):
    """Mira si el jugador toca a algun enemigo. Devuelve una pareja (resultado, enemigo):
         ("pisa", e)   lo pisaste y murio
         ("dano", e)   te toco y te quita un corazon
         (None, None)  no pasa nada (o estas en los segundos de invulnerabilidad)
    Pisar a un guardian siempre funciona, incluso estando invulnerable."""
    for e in enemigos:
        if not e.vivo:
            continue
        if not jugador.colliderect(e.zona_peligro()):
            continue

        cae_encima = velocidad_y > 0 and jugador.bottom - e.rect.top <= 8 + velocidad_y
        if e.pisable and cae_encima:
            e.vivo = False
            return "pisa", e
        if invulnerable:
            continue
        return "dano", e
    return None, None
