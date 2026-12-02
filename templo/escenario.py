"""El escenario de un nivel: lee el mapa de niveles.py y se encarga de todo lo que NO es
el jugador: bloques, plataformas (fijas, moviles, fragiles), pinchos, lava, llaves,
corazones extra, la bandera y los enemigos.

    escenario = Escenario()
    escenario.cargar(0)                       # arma el nivel 0
    escenario.actualizar(jugador)             # una vez por cuadro
    escenario.dibujar(mundo, cam_x, cam_y)
"""
import math
import random
import pygame
from .config import (
    ANCHO, ALTO, FPS, TAM_TILE, GROSOR_PLATAFORMA, RADIO_LLAVE,
    VELOCIDAD_MOVIL, RECORRIDO_H, RECORRIDO_V, ESPERA_AZAR, TINTE_FRAGIL, TINTE_AZAR,
    FRAMES_FRAGIL, FRAMES_AVISO_AZAR, FRAMES_OCULTA, ALTURA_PUAS, SUBIDA_PUAS, UMBRAL_PUAS,
)
from .niveles import NIVELES
from .enemigos import crear_enemigos, actualizar_enemigos, dibujar_enemigos
from .recursos import cargar_imagen, tenir, imagen_larga


def espera_azar():
    return random.randint(int(ESPERA_AZAR[0] * FPS), int(ESPERA_AZAR[1] * FPS))


def parado_sobre(jugador, rect):
    """True si el jugador tiene los pies justo encima de 'rect'."""
    sobre_arriba = abs(jugador.bottom - rect.top) <= 1
    dentro_de_lado = jugador.right > rect.left and jugador.left < rect.right
    return sobre_arriba and dentro_de_lado


# Las plataformas especiales son clases pequenas: cada una sabe moverse / desaparecer y dibujarse.
class PlataformaMovil:
    """'h' va y viene de lado; 'v' sube y baja. Si el jugador esta encima, se lo lleva."""

    def __init__(self, tipo, x, y, cuadros, imagen):
        self.rect = pygame.Rect(x, y, cuadros * TAM_TILE, GROSOR_PLATAFORMA)
        self.imagen = imagen
        self.tipo = tipo            # "h" o "v"
        self.origen = (x, y)
        self.recorrido = RECORRIDO_H if tipo == "h" else RECORRIDO_V
        self.pos = 0.0              # cuanto se ha alejado de su lugar de origen
        self.dir = 1                # 1 = alejandose, -1 = volviendo

    def actualizar(self, jugador, ancho_mapa):
        rect_j = jugador.rect
        encima = jugador.velocidad_y >= 0 and parado_sobre(rect_j, self.rect)

        self.pos += VELOCIDAD_MOVIL * self.dir
        if self.pos >= self.recorrido:
            self.pos = self.recorrido
            self.dir = -1
        elif self.pos <= 0:
            self.pos = 0
            self.dir = 1

        x_antes = self.rect.x
        if self.tipo == "h":
            self.rect.x = self.origen[0] + round(self.pos)
        else:
            self.rect.y = self.origen[1] - round(self.pos)

        # Si el jugador va encima, se lo lleva
        if encima:
            rect_j.x += self.rect.x - x_antes
            rect_j.x = max(0, min(ancho_mapa - rect_j.width, rect_j.x))
            rect_j.bottom = self.rect.top

    def dibujar(self, mundo, cam_x, cam_y):
        mundo.blit(self.imagen, (self.rect.x - cam_x, self.rect.y - cam_y))


class PlataformaQueDesaparece:
    """'f' (fragil): se rompe si te quedas encima.  'a' (azar): desaparece sola cada tanto.
    Estados:  normal -> (aviso) -> oculta -> vuelve a normal."""

    def __init__(self, tipo, x, y, cuadros, imagen):
        self.rect = pygame.Rect(x, y, cuadros * TAM_TILE, GROSOR_PLATAFORMA)
        self.imagen = imagen
        self.tipo = tipo
        self.estado = "normal"          # normal / aviso / oculta
        self.alpha = 255                # transparencia (255 = se ve completa)
        self.pisado = 0                 # 'f': cuadros que lleva el jugador encima
        self.espera = espera_azar()     # 'a': cuadros que faltan para empezar a parpadear
        self.temporizador = 0

    def ocultar(self):
        self.estado = "oculta"
        self.temporizador = FRAMES_OCULTA
        self.alpha = 0

    def actualizar(self, rect_j):
        if self.estado == "normal":
            if self.tipo == "f":
                # Fragil: se transparenta mientras estas encima, y se recupera si te bajas
                if parado_sobre(rect_j, self.rect):
                    self.pisado += 1
                else:
                    self.pisado = max(0, self.pisado - 1)
                self.alpha = 255 - int(195 * self.pisado / FRAMES_FRAGIL)
                if self.pisado >= FRAMES_FRAGIL:
                    self.ocultar()
            else:
                # Azar: espera un tiempo aleatorio y luego parpadea
                self.espera -= 1
                if self.espera <= 0:
                    self.estado = "aviso"
                    self.temporizador = FRAMES_AVISO_AZAR

        elif self.estado == "aviso":
            self.temporizador -= 1
            if (self.temporizador // 6) % 2 == 0:
                self.alpha = 255
            else:
                self.alpha = 70
            if self.temporizador <= 0:
                self.ocultar()

        else:  # oculta
            self.temporizador -= 1
            # Vuelve cuando se acaba el tiempo (y el jugador no esta dentro de ella)
            if self.temporizador <= 0 and not rect_j.colliderect(self.rect):
                self.estado = "normal"
                self.alpha = 255
                self.pisado = 0
                self.espera = espera_azar()

    def dibujar(self, mundo, cam_x, cam_y):
        if self.estado == "oculta":
            self.imagen.set_alpha(35)       # casi invisible: solo un fantasma
        else:
            self.imagen.set_alpha(self.alpha)
        mundo.blit(self.imagen, (self.rect.x - cam_x, self.rect.y - cam_y))


def dibujar_puas(superficie, x, base_y, ancho, altura):
    """Dibuja una fila de pinchos (triangulos de 16 px de ancho)."""
    if altura <= 0:
        return
    for px in range(x, x + ancho, 16):
        puntos = [(px, base_y), (px + 8, base_y - altura), (px + 16, base_y)]
        pygame.draw.polygon(superficie, (205, 210, 225), puntos)
        pygame.draw.polygon(superficie, (23, 21, 29), puntos, 2)


class Escenario:
    def __init__(self):
        self._cargar_imagenes()
        self.numero = 0
        self.vaciar()

    # ------------------------------------------------------------- imagenes
    def _cargar_imagenes(self):
        oscuro = (21, 19, 28)
        self.fondo = cargar_imagen("fondo.png", (ANCHO, ALTO), (205, 200, 220))
        self.bloque = cargar_imagen("camino.png", (TAM_TILE, TAM_TILE), oscuro)
        self.interior = cargar_imagen("bloque_1.png", (TAM_TILE, TAM_TILE), oscuro)
        self.delgada = cargar_imagen("plataforma_fina.png", (TAM_TILE, GROSOR_PLATAFORMA), oscuro)
        movil = cargar_imagen("plataforma_movil.png", (TAM_TILE, GROSOR_PLATAFORMA), oscuro)
        self.bandera = cargar_imagen("bandera.png", (24, 32), (229, 72, 59))
        self.bandera_bloqueada = cargar_imagen("bandera_bloqueada.png", (24, 32), (70, 74, 90))
        self.llave = cargar_imagen("llave.png", (30, 30), (240, 200, 76))
        self.corazon_extra = cargar_imagen("corazon_extra.png", (32, 32), (240, 200, 76))
        hoja_lava = cargar_imagen("lava_ola_anim.png", (TAM_TILE * 4, TAM_TILE), (255, 120, 20))
        self.frames_lava = [hoja_lava.subsurface((i * TAM_TILE, 0, TAM_TILE, TAM_TILE)) for i in range(4)]

        # Imagen base de cada plataforma especial (la letra del mapa es la llave)
        self.bases_especiales = {
            "h": movil,
            "v": movil,
            "f": tenir(self.delgada, TINTE_FRAGIL),
            "a": tenir(self.delgada, TINTE_AZAR),
        }

        # Brillo dorado que se dibuja detras de las llaves y corazones extra
        self.brillo = pygame.Surface((64, 64), pygame.SRCALPHA)
        for radio, alfa in ((30, 16), (23, 26), (16, 38)):
            pygame.draw.circle(self.brillo, (255, 214, 90, alfa), (32, 32), radio)

    # ----------------------------------------------------------------- carga
    def vaciar(self):
        """Todas las listas empiezan vacias en cada carga
        (si no, al morir o cambiar de nivel se acumularia lo del intento anterior)."""
        self.fijos = []            # bloques y plataformas delgadas (no se mueven ni desaparecen)
        self.capa_fija = None      # imagen con los fijos, ya armada (se arma 1 vez por nivel)
        self.moviles = []          # plataformas 'h' y 'v'
        self.desvanecibles = []    # plataformas 'f' y 'a'
        self.pinchos = []
        self.pinchos_suelo = []    # cuadros donde saldran los pinchos del suelo
        self.lava = []
        self.llaves = []           # cada llave es (x, y) (su centro); al recogerla se quita
        self.corazones_extra = []  # cada corazon extra es (x, y)
        self.enemigos = []
        self.llaves_necesarias = 0
        self.llaves_recogidas = 0
        self.destello_meta = 0     # cuadros del brillo que sale cuando la bandera se desbloquea
        self.puas_activas = False  # True cuando los pinchos del suelo ya salieron
        self.altura_puas = 0
        self.meta = pygame.Rect(0, 0, 24, 32)
        self.posicion_inicio = (40, 514)
        self.ancho_mapa = ANCHO
        self.alto_mapa = ALTO
        self.y_suelo = ALTO        # altura (y) de la parte de arriba del suelo del nivel

    def cargar(self, numero):
        self.numero = numero
        self.vaciar()
        datos = NIVELES[numero]
        mapa = datos["mapa"]

        self.alto_mapa = len(mapa) * TAM_TILE
        self.ancho_mapa = max(ANCHO, max(len(linea) for linea in mapa) * TAM_TILE)
        self.y_suelo = (len(mapa) - 1) * TAM_TILE

        bloques, interior, delgadas, enemigos_inicio = [], [], [], []

        for fila, linea in enumerate(mapa):
            columna = 0
            while columna < len(linea):
                caracter = linea[columna]
                x = columna * TAM_TILE
                y = fila * TAM_TILE

                # Plataformas especiales: los cuadros seguidos iguales forman una sola
                if caracter in self.bases_especiales:
                    fin = columna
                    while fin < len(linea) and linea[fin] == caracter:
                        fin += 1
                    self._crear_plataforma_especial(caracter, x, y, fin - columna)
                    columna = fin
                    continue

                if caracter == "O":
                    bloques.append(pygame.Rect(x, y, TAM_TILE, TAM_TILE))
                elif caracter == "#":
                    interior.append(pygame.Rect(x, y, TAM_TILE, TAM_TILE))
                elif caracter == "=":
                    delgadas.append(pygame.Rect(x, y, TAM_TILE, GROSOR_PLATAFORMA))
                elif caracter == "K":
                    self.llaves.append((x + 16, y + 16))
                elif caracter == "C":
                    self.corazones_extra.append((x + 16, y + 16))
                elif caracter == "L":
                    self.lava.append(pygame.Rect(x, y, TAM_TILE, TAM_TILE))
                elif caracter == "S":
                    self.posicion_inicio = (x + 3, y + 3)
                elif caracter == "X":
                    self.meta.topleft = (x + 4, y)
                elif caracter in ("M", "E", "e"):
                    enemigos_inicio.append((x + 16, y + 16, caracter))
                elif caracter == "^":
                    self.pinchos.append(pygame.Rect(x, y + 16, TAM_TILE, 16))

                columna += 1

        self.fijos = bloques + interior + delgadas
        self.enemigos = crear_enemigos(enemigos_inicio)

        # Los bloques y plataformas delgadas no se mueven: se dibujan una sola vez
        # en una imagen grande y despues cada cuadro solo se pega esa imagen.
        self.capa_fija = pygame.Surface((self.ancho_mapa, self.alto_mapa), pygame.SRCALPHA)
        for rect in interior:
            self.capa_fija.blit(self.interior, rect)
        for rect in bloques:
            self.capa_fija.blit(self.bloque, rect)
        for rect in delgadas:
            self.capa_fija.blit(self.delgada, rect)

        # Pinchos del suelo: ocupan la fila que esta justo encima del piso
        if datos.get("pinchos_suelo"):
            fila_suelo = len(mapa) - 2
            for columna, caracter in enumerate(mapa[fila_suelo]):
                if caracter != "#":
                    self.pinchos_suelo.append(
                        pygame.Rect(columna * TAM_TILE, fila_suelo * TAM_TILE, TAM_TILE, TAM_TILE))

        # Llaves y corazones extra tambien se pueden poner con coordenadas (x, y) en pixeles
        for x, y in datos.get("llaves", []):
            self.llaves.append((x, y))
        for x, y in datos.get("corazones", []):
            self.corazones_extra.append((x, y))

        # La bandera se abre cuando tienes todas las llaves del nivel (si no hay llaves, esta abierta)
        self.llaves_necesarias = min(datos.get("llaves_necesarias", len(self.llaves)), len(self.llaves))

    def _crear_plataforma_especial(self, tipo, x, y, cuadros):
        imagen = imagen_larga(self.bases_especiales[tipo], cuadros, TAM_TILE, GROSOR_PLATAFORMA)
        if tipo in ("h", "v"):
            self.moviles.append(PlataformaMovil(tipo, x, y, cuadros, imagen))
        else:
            self.desvanecibles.append(PlataformaQueDesaparece(tipo, x, y, cuadros, imagen))

    # ------------------------------------------------------------ consultas
    def solidos(self):
        """Todo lo que ahora mismo se puede pisar o chocar."""
        lista = list(self.fijos)
        for m in self.moviles:
            lista.append(m.rect)
        for d in self.desvanecibles:
            if d.estado != "oculta":
                lista.append(d.rect)
        return lista

    def bandera_abierta(self):
        return self.llaves_recogidas >= self.llaves_necesarias

    # ----------------------------------------------------------- actualizar
    def actualizar(self, jugador):
        """Mueve las plataformas, hace salir los pinchos y anima los enemigos.
        'jugador' es el Jugador (las plataformas moviles lo llevan encima)."""
        if self.destello_meta > 0:
            self.destello_meta -= 1
        for m in self.moviles:
            m.actualizar(jugador, self.ancho_mapa)
        for d in self.desvanecibles:
            d.actualizar(jugador.rect)

    def actualizar_enemigos(self, jugador):
        actualizar_enemigos(self.enemigos, jugador.rect, self.solidos())

    # ----------------------------------------------------- peligros y objetos
    def toca_pinchos(self, rect_j):
        """Hace salir los pinchos del suelo y dice si el jugador toca alguno."""
        # En cuanto el jugador se eleva del piso, salen los pinchos del suelo
        if self.pinchos_suelo and not self.puas_activas and rect_j.bottom < self.y_suelo - UMBRAL_PUAS:
            self.puas_activas = True
        if self.puas_activas and self.altura_puas < ALTURA_PUAS:
            self.altura_puas = min(ALTURA_PUAS, self.altura_puas + SUBIDA_PUAS)

        # Zona de dano de los pinchos fijos (un poco mas chica que el dibujo, para que sea justo)
        peligros = []
        for p in self.pinchos:
            peligros.append(p.inflate(-12, -4))

        # Zona de dano de los pinchos del suelo (solo cuando ya salieron lo suficiente)
        if self.altura_puas >= ALTURA_PUAS // 2:
            for cuadro in self.pinchos_suelo:
                peligros.append(pygame.Rect(
                    cuadro.x + 6, cuadro.bottom - self.altura_puas + 4,
                    TAM_TILE - 12, self.altura_puas - 4))

        for peligro in peligros:
            if rect_j.colliderect(peligro):
                return True
        return False

    def toca_lava(self, rect_j):
        for cuadro in self.lava:
            # inflate(-6, -6) para que la colision sea mas justa con el dibujo de la ola
            if rect_j.colliderect(cuadro.inflate(-6, -6)):
                return True
        return False

    def toca_meta(self, rect_j):
        return rect_j.colliderect(self.meta)

    def _cerca(self, rect_j, objeto):
        """True si el jugador esta lo bastante cerca de 'objeto' (x, y) para recogerlo."""
        dx = rect_j.centerx - objeto[0]
        dy = rect_j.centery - objeto[1]
        return dx * dx + dy * dy < RADIO_LLAVE * RADIO_LLAVE

    def recoger_llaves(self, rect_j):
        """Recoge las llaves que el jugador esta tocando. Devuelve cuantas recogio ahora."""
        recogidas = 0
        for llave in list(self.llaves):     # list(...) = una copia, porque vamos a quitar llaves
            if self._cerca(rect_j, llave):
                self.llaves.remove(llave)
                recogidas += 1

        self.llaves_recogidas += recogidas
        if recogidas > 0 and self.llaves_recogidas == self.llaves_necesarias:
            self.destello_meta = 90
        return recogidas

    def recoger_corazon(self, rect_j, puede_llevar_mas):
        """Recoge un corazon extra si el jugador lo puede llevar. Devuelve True si lo recogio."""
        if not puede_llevar_mas:
            return False      # ya tienes el maximo: se queda ahi para despues
        for corazon in self.corazones_extra:
            if self._cerca(rect_j, corazon):
                self.corazones_extra.remove(corazon)
                return True
        return False

    # --------------------------------------------------------------- dibujar
    def dibujar_fondo(self, mundo):
        mundo.blit(self.fondo, (0, 0))

    def dibujar(self, mundo, cam_x, cam_y):
        mundo.blit(self.capa_fija, (-cam_x, -cam_y))

        for m in self.moviles:
            m.dibujar(mundo, cam_x, cam_y)
        for d in self.desvanecibles:
            d.dibujar(mundo, cam_x, cam_y)

        for rect in self.pinchos:
            dibujar_puas(mundo, rect.x - cam_x, rect.bottom - cam_y, rect.width, rect.height)
        for cuadro in self.pinchos_suelo:
            dibujar_puas(mundo, cuadro.x - cam_x, cuadro.bottom - cam_y, cuadro.width, self.altura_puas)
        self._dibujar_lava(mundo, cam_x, cam_y)
        self._dibujar_bandera(mundo, cam_x, cam_y)
        self._dibujar_objetos(mundo, cam_x, cam_y)
        dibujar_enemigos(mundo, self.enemigos, cam_x, cam_y)

    def _dibujar_lava(self, mundo, cam_x, cam_y):
        if not self.lava:
            return
        # Frame en bucle cada 150 milisegundos
        frame = self.frames_lava[(pygame.time.get_ticks() // 150) % 4]
        ancho_v, alto_v = mundo.get_size()
        for cuadro in self.lava:
            x0 = cuadro.x - cam_x
            y0 = cuadro.y - cam_y
            # Solo dibuja si esta dentro del campo de vision de la camara
            if x0 < -TAM_TILE or x0 > ancho_v or y0 < -TAM_TILE or y0 > alto_v:
                continue
            mundo.blit(frame, (x0, y0))

    def _dibujar_objetos(self, mundo, cam_x, cam_y):
        """Llaves y corazones extra: flotan suavemente y tienen un brillo dorado."""
        t = pygame.time.get_ticks()
        for x, y in self.llaves:
            self._dibujar_flotando(mundo, self.llave, x - cam_x, y - cam_y, x, t / 250)
        for x, y in self.corazones_extra:
            self._dibujar_flotando(mundo, self.corazon_extra, x - cam_x, y - cam_y, x, t / 230)

    def _dibujar_flotando(self, mundo, imagen, x, y, x_mapa, tiempo):
        centro = (x, y + math.sin(tiempo + x_mapa * 0.05) * 3)
        mundo.blit(self.brillo, self.brillo.get_rect(center=centro))
        mundo.blit(imagen, imagen.get_rect(center=centro))

    def _dibujar_bandera(self, mundo, cam_x, cam_y):
        """Bandera cerrada (con cadenas y candado) hasta tener todas las llaves."""
        posicion = (self.meta.x - cam_x, self.meta.y - cam_y)
        if not self.bandera_abierta():
            mundo.blit(self.bandera_bloqueada, posicion)
            return

        mundo.blit(self.bandera, posicion)
        if self.destello_meta > 0:
            # anillos dorados que se expanden cuando se acaba de desbloquear
            centro = (self.meta.centerx - cam_x, self.meta.centery - cam_y)
            avance = 90 - self.destello_meta
            for retraso in (0, 18):
                radio = (avance - retraso) * 0.9
                if radio > 0:
                    pygame.draw.circle(mundo, (255, 214, 90), centro, int(radio), 2)
