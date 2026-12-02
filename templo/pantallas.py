"""Las pantallas que NO son un nivel: el menu, 'como jugar', la introduccion y el final.

    pantallas = Pantallas(interfaz, reloj, musica)
    pantallas.menu()      -> "jugar" o "salir"
    pantallas.intro()     historia del principio
    pantallas.final()     historia del final (cuando se terminan todos los niveles)

Los textos de la historia estan en historia.py. Aqui solo estan los dibujos y la logica.
Todo se dibuja en 'mundo' (800x600), igual que los niveles.
"""
import math
import random
import pygame
from .config import ANCHO, ALTO, FPS, LIENZO_ANCHO, LIENZO_ALTO, POSICION_JEFES, CUADROS_POR_PULSO
from .recursos import cargar_imagen
from .historia import REYES, INTRO, FINAL, CONTROLES, OBJETIVO

DORADO = (255, 214, 90)
BLANCO = (240, 236, 224)
GRIS = (150, 150, 145)
COLOR_VENTANA = (23, 21, 29)
CHARS_POR_CUADRO = 0.9        # velocidad de la maquina de escribir


class SalirDelJuego(Exception):
    """Se lanza cuando cierran la ventana durante una pantalla."""


def mezclar(a, b, f):
    """Color intermedio entre a y b (f de 0 a 1)."""
    f = max(0.0, min(1.0, f))
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


class Pantallas:
    def __init__(self, interfaz, reloj, musica):
        self.ui = interfaz
        self.mundo = interfaz.mundo
        self.reloj = reloj
        self.musica = musica
        self._halos = {}
        self._sprites = {}

        # ---- imagenes (si falta alguna, se usa un cuadro de color)
        self.fondo = cargar_imagen("fondo.png", (ANCHO, ALTO), (25, 45, 32))
        hoja = cargar_imagen("jugador_hoja.png", None, (229, 72, 59), (352, 32))
        self.cuadros_jugador = [hoja.subsurface((i * 32, 0, 32, 32)).copy() for i in range(11)]
        self.jefes = {
            n: [cargar_imagen(f"jefe_{n}_{i}.png", None, (8, 10, 8), (44, 70)) for i in range(5)]
            for n in POSICION_JEFES
        }
        self.icono_llave = cargar_imagen("llave.png", (48, 48), (240, 200, 76))
        self.icono_bandera = cargar_imagen("bandera.png", (48, 48), (240, 240, 240))
        self.icono_bandera_bloq = cargar_imagen("bandera_bloqueada.png", (48, 48), (120, 120, 120))
        self.icono_corazon = cargar_imagen("vida.png", (40, 40), (229, 72, 59))
        self.enemigos = [
            cargar_imagen("enemigo_guardian.png", (64, 64), (200, 80, 60)),
            cargar_imagen("enemigo_murcielago1.png", (64, 64), (120, 60, 160)),
            cargar_imagen("enemigo_sombra.png", (64, 64), (40, 40, 60)),
        ]

        # ---- letras
        self.f_titulo = pygame.font.SysFont("impact", 84)
        self.f_rey = pygame.font.SysFont("impact", 64)
        self.f_menu = pygame.font.SysFont("arial", 34, bold=True)
        self.f_pagina = pygame.font.SysFont("georgia", 26, bold=True)
        self.f_texto = pygame.font.SysFont("georgia", 21)
        self.f_peque = pygame.font.SysFont("arial", 16)
        self.f_normal = pygame.font.SysFont("arial", 22)

        # ---- decoracion que se calcula una sola vez
        azar = random.Random(5)
        self.copas_lejos = [(x, 300 + azar.randint(-14, 14), azar.randint(38, 66))
                            for x in range(-20, 840, 30)]
        self.copas_cerca = [(x, 345 + azar.randint(-10, 10), azar.randint(34, 58))
                            for x in range(-10, 840, 36)]
        self.polvo = [[azar.uniform(0, ANCHO), azar.uniform(0, ALTO), azar.uniform(1, 4)]
                      for _ in range(40)]
        self.panel = pygame.Surface((720, 200), pygame.SRCALPHA)
        self.panel.fill((8, 10, 8, 205))
        pygame.draw.rect(self.panel, (150, 130, 70), self.panel.get_rect(), 2, border_radius=6)

    # ================================================================ utilidades
    def _teclas(self):
        """Devuelve las teclas apretadas en este cuadro (maneja cerrar, F4 y M)."""
        teclas = []
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                raise SalirDelJuego()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_F4:
                    self.ui.alternar_pantalla_completa()
                elif evento.key == pygame.K_m:
                    self.musica.alternar_silencio()
                else:
                    teclas.append(evento.key)
        return teclas

    def _mostrar(self):
        pantalla = self.ui.pantalla
        pantalla.fill(COLOR_VENTANA)
        pantalla.blit(self.mundo, self.mundo.get_rect(center=(LIENZO_ANCHO // 2, LIENZO_ALTO // 2)))
        self.ui.presentar()

    def _fundir_negro(self, cuadros=18):
        """Oscurece poco a poco lo que hay en pantalla."""
        foto = self.mundo.copy()
        velo = pygame.Surface((ANCHO, ALTO))
        for i in range(cuadros):
            self._teclas()
            self.mundo.blit(foto, (0, 0))
            velo.set_alpha(int(255 * (i + 1) / cuadros))
            self.mundo.blit(velo, (0, 0))
            self._mostrar()
            self.reloj.tick(FPS)

    def _entrada_suave(self, t, duracion=20, color=(0, 0, 0)):
        """Pone un velo que se va quitando en los primeros cuadros de una pantalla."""
        if t < duracion:
            velo = pygame.Surface((ANCHO, ALTO))
            velo.fill(color)
            velo.set_alpha(int(255 * (1 - t / duracion)))
            self.mundo.blit(velo, (0, 0))

    def _texto(self, texto, fuente, color, centro=None, izquierda=None, derecha=None, sombra=True):
        imagen = fuente.render(texto, True, color)
        rect = imagen.get_rect()
        if centro:
            rect.center = centro
        elif izquierda:
            rect.topleft = izquierda
        elif derecha:
            rect.topright = derecha
        if sombra:
            self.mundo.blit(fuente.render(texto, True, (0, 0, 0)), rect.move(2, 2))
        self.mundo.blit(imagen, rect)
        return rect

    def _envolver(self, texto, fuente, ancho):
        """Parte un texto en lineas que caben en 'ancho' pixeles."""
        lineas = []
        for parrafo in texto.split("\n"):
            actual = ""
            for palabra in parrafo.split():
                prueba = (actual + " " + palabra).strip()
                if fuente.size(prueba)[0] <= ancho:
                    actual = prueba
                else:
                    lineas.append(actual)
                    actual = palabra
            lineas.append(actual)
        return lineas

    def _degradado(self, arriba, abajo, y0, y1):
        for y in range(y0, y1):
            pygame.draw.line(self.mundo, mezclar(arriba, abajo, (y - y0) / max(1, y1 - y0)),
                             (0, y), (ANCHO, y))

    def _halo(self, centro, radio, color, intensidad=1.0):
        """Brillo suave de un color alrededor de un punto."""
        clave = (radio, color)
        imagen = self._halos.get(clave)
        if imagen is None:
            imagen = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
            for r in range(radio, 0, -2):
                alfa = int(150 * (1 - r / radio) ** 1.6) + 4
                pygame.draw.circle(imagen, (*color, alfa), (radio, radio), r)
            self._halos[clave] = imagen
        imagen.set_alpha(int(255 * max(0.0, min(1.0, intensidad))))
        self.mundo.blit(imagen, imagen.get_rect(center=centro))

    def _arqueologo(self, cuadro, escala, pies, voltear=False, angulo=0):
        """Dibuja al arqueologo (cuadro de la hoja) con los pies en el punto 'pies'."""
        clave = (cuadro, escala, voltear, int(angulo))
        imagen = self._sprites.get(clave)
        if imagen is None:
            imagen = pygame.transform.scale(self.cuadros_jugador[cuadro], (32 * escala, 32 * escala))
            if voltear:
                imagen = pygame.transform.flip(imagen, True, False)
            if angulo:
                imagen = pygame.transform.rotate(imagen, angulo)
            self._sprites[clave] = imagen
        self.mundo.blit(imagen, imagen.get_rect(midbottom=pies) if not angulo
                        else imagen.get_rect(center=(pies[0], pies[1] - 16 * escala)))

    def _ojos(self, t, activos, tenues=()):
        """Dibuja los ojos de las ventanas: 'activos' brillan, 'tenues' parpadean flojito."""
        for nombre, pos in POSICION_JEFES.items():
            if nombre in activos:
                cuadro = 1 + (t // CUADROS_POR_PULSO) % 4
            elif nombre in tenues:
                cuadro = 1 if (t // 20) % 3 == 0 else 0
            else:
                cuadro = 0
            self.mundo.blit(self.jefes[nombre][cuadro], pos)

    def _fondo_oscuro(self, alfa):
        self.mundo.blit(self.fondo, (0, 0))
        velo = pygame.Surface((ANCHO, ALTO))
        velo.set_alpha(alfa)
        self.mundo.blit(velo, (0, 0))

    # ===================================================================== MENU
    def menu(self):
        """Menu principal. Devuelve 'jugar' o 'salir'."""
        self.musica.poner("menu")
        opciones = ["JUGAR", "CÓMO JUGAR", "SALIR"]
        elegida = 0
        t = 0
        while True:
            for tecla in self._teclas():
                if tecla in (pygame.K_UP, pygame.K_w):
                    elegida = (elegida - 1) % len(opciones)
                elif tecla in (pygame.K_DOWN, pygame.K_s):
                    elegida = (elegida + 1) % len(opciones)
                elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if elegida == 0:
                        return "jugar"
                    if elegida == 1:
                        self.como_jugar()
                    else:
                        return "salir"

            self._fondo_oscuro(110)
            self._ojos(t, activos=("naranja", "rojo", "azul") if (t // 150) % 2 else ())
            self._ojos(t, activos=(), tenues=("naranja", "rojo", "azul"))

            titulo = self.f_titulo.render("EL TEMPLO MALDITO", True, DORADO)
            if titulo.get_width() > ANCHO - 60:
                titulo = pygame.transform.smoothscale(titulo, (ANCHO - 60, int(titulo.get_height() * (ANCHO - 60) / titulo.get_width())))
            rect = titulo.get_rect(center=(ANCHO // 2, 105 + int(3 * math.sin(t / 25))))
            sombra = titulo.copy()
            sombra.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
            for dx, dy in ((4, 4), (-2, 3), (3, -2)):
                self.mundo.blit(sombra, rect.move(dx, dy))
            self.mundo.blit(titulo, rect)
            self._texto("Un arqueólogo. Tres reyes. Una salida.", self.f_normal, BLANCO, centro=(ANCHO // 2, 170))

            for i, texto in enumerate(opciones):
                y = 380 + i * 55
                seleccionada = i == elegida
                color = DORADO if seleccionada else GRIS
                rect = self._texto(texto, self.f_menu, color, centro=(ANCHO // 2, y))
                if seleccionada:
                    salto = int(4 * math.sin(t / 6))
                    pygame.draw.polygon(self.mundo, DORADO, [
                        (rect.left - 40 + salto, y - 12), (rect.left - 40 + salto, y + 12), (rect.left - 18 + salto, y)])
                    pygame.draw.polygon(self.mundo, DORADO, [
                        (rect.right + 40 - salto, y - 12), (rect.right + 40 - salto, y + 12), (rect.right + 18 - salto, y)])

            self._texto("ARRIBA / ABAJO para elegir     ENTER para aceptar     M música", self.f_peque, GRIS,
                        centro=(ANCHO // 2, ALTO - 24))
            self._entrada_suave(t)
            self._mostrar()
            self.reloj.tick(FPS)
            t += 1

    # ============================================================== COMO JUGAR
    def como_jugar(self):
        t = 0
        while True:
            for tecla in self._teclas():
                if tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE, pygame.K_SPACE):
                    return

            self._fondo_oscuro(170)
            self._texto("CÓMO JUGAR", self.f_rey, DORADO, centro=(ANCHO // 2, 70))

            for i, (tecla, accion) in enumerate(CONTROLES):
                y = 140 + i * 36
                self._texto(tecla, self.f_normal, DORADO, derecha=(ANCHO // 2 + 20, y))
                self._texto(accion, self.f_normal, BLANCO, izquierda=(ANCHO // 2 + 50, y))

            y = 380
            for linea in self._envolver(OBJETIVO, self.f_normal, 640):
                self._texto(linea, self.f_normal, BLANCO, centro=(ANCHO // 2, y))
                y += 28

            balanceo = int(4 * math.sin(t / 10))
            self.mundo.blit(self.icono_llave, (ANCHO // 2 - 120, 480 + balanceo))
            self.mundo.blit(self.icono_bandera_bloq, (ANCHO // 2 - 24, 480))
            self.mundo.blit(self.icono_corazon, (ANCHO // 2 + 80, 484 - balanceo))
            self._texto("ENTER para volver", self.f_peque, GRIS, centro=(ANCHO // 2, ALTO - 22))
            self._entrada_suave(t, 10)
            self._mostrar()
            self.reloj.tick(FPS)
            t += 1

    # ============================================================= HISTORIAS
    def intro(self):
        """Introduccion. ESC la salta."""
        self.musica.poner("menu")
        self._contar(INTRO, esc_va_al_final=False)
        self._fundir_negro()

    def final(self):
        """Final del juego. ESC salta al ultimo cartel."""
        self.musica.poner("final")
        self._contar(FINAL, esc_va_al_final=True)
        self._fundir_negro()

    def _contar(self, paginas, esc_va_al_final):
        escenas = {
            "entrada": self._escena_entrada, "caida": self._escena_caida,
            "templo": self._escena_templo, "rey": self._escena_rey,
            "reglas": self._escena_reglas, "luz": self._escena_luz,
            "temblor": self._escena_temblor, "pasadizo": self._escena_pasadizo,
            "amanecer": self._escena_amanecer, "ruinas": self._escena_ruinas,
            "fin": self._escena_fin,
        }
        i = 0
        while i < len(paginas):
            pagina = paginas[i]
            es_fin = pagina["escena"] == "fin"
            lineas = self._envolver(pagina["texto"], self.f_texto, 680)
            total = sum(len(linea) for linea in lineas)
            escrito = 0.0
            t = 0
            siguiente = False
            while not siguiente:
                for tecla in self._teclas():
                    if tecla == pygame.K_ESCAPE:
                        if not esc_va_al_final:
                            return                      # la intro se salta entera
                        if not es_fin:
                            i = len(paginas) - 2        # el final salta al ultimo cartel
                            siguiente = True
                    elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        if escrito < total:
                            escrito = total
                        else:
                            siguiente = True

                escenas[pagina["escena"]](t, pagina)
                if not es_fin:
                    self._panel(pagina["titulo"], lineas, int(escrito), escrito >= total, t)
                if pagina["escena"] != "amanecer":      # (amanecer entra desde blanco)
                    self._entrada_suave(t)
                self._mostrar()
                self.reloj.tick(FPS)
                escrito = min(total, escrito + CHARS_POR_CUADRO)
                t += 1
            if es_fin:
                return
            self._fundir_negro(12)
            i += 1

    def _panel(self, titulo, lineas, visibles, completo, t):
        self.mundo.blit(self.panel, (40, 385))
        self.mundo.blit(self.f_pagina.render(titulo, True, DORADO), (62, 396))
        if completo and (t // 30) % 2 == 0:
            self._texto("ENTER continuar", self.f_peque, GRIS, derecha=(750, 560), sombra=False)
        elif not completo:
            self._texto("ESC saltar", self.f_peque, (95, 95, 90), derecha=(750, 560), sombra=False)
        y = 440
        restantes = visibles
        for linea in lineas:
            if restantes <= 0:
                break
            self.mundo.blit(self.f_texto.render(linea[:restantes], True, (236, 230, 214)), (62, y))
            restantes -= len(linea)
            y += 27

    # ------------------------------------------------------- escenas: intro
    def _escena_entrada(self, t, pagina):
        """La selva y la entrada escondida del templo."""
        self._degradado((18, 40, 30), (70, 110, 60), 0, 360)
        for x, y, r in self.copas_lejos:
            pygame.draw.circle(self.mundo, (35, 80, 45), (x, y - 70), r)
        for x in range(30, ANCHO, 140):                                  # troncos
            pygame.draw.rect(self.mundo, (45, 30, 22), (x, 60, 18, 300))
        for x, y, r in self.copas_cerca:
            pygame.draw.circle(self.mundo, (22, 66, 36), (x, y - 140), r + 14)
        pygame.draw.rect(self.mundo, (40, 80, 40), (0, 335, ANCHO, 60))
        # entrada de piedra
        pygame.draw.rect(self.mundo, (104, 100, 90), (540, 190, 190, 150))
        pygame.draw.circle(self.mundo, (104, 100, 90), (635, 190), 95)
        pygame.draw.rect(self.mundo, (8, 8, 10), (595, 230, 80, 110))
        pygame.draw.circle(self.mundo, (8, 8, 10), (635, 232), 40)
        for k in range(6):                                                # lianas
            pygame.draw.line(self.mundo, (40, 100, 50), (560 + k * 30, 170), (565 + k * 30, 215 + (k % 3) * 20), 3)
        x = 90 + min(t * 0.9, 330)
        caminando = t * 0.9 < 330
        cuadro = 2 + (t // 6) % 6 if caminando else 0
        self._arqueologo(cuadro, 3, (int(x), 350))

    def _escena_caida(self, t, pagina):
        """El arqueologo cae por un pozo oscuro."""
        self.mundo.fill((6, 8, 8))
        self._degradado((20, 30, 22), (3, 4, 4), 0, 380)
        for lado in (0, 1):                                              # paredes del pozo
            x0 = 0 if lado == 0 else ANCHO - 170
            pygame.draw.rect(self.mundo, (22, 26, 22), (x0, 0, 170, ALTO))
            for y in range(-40 + (t * 3) % 48, ALTO, 48):
                pygame.draw.line(self.mundo, (14, 17, 14), (x0, y), (x0 + 170, y), 2)
        self._halo((ANCHO // 2, 10), 200, (170, 230, 120), 0.8 + 0.2 * math.sin(t / 20))
        for p in self.polvo:                                              # polvo que sube
            p[1] -= p[2] * 2.5
            if p[1] < 0:
                p[1] = ALTO
            pygame.draw.circle(self.mundo, (110, 130, 100), (int(170 + p[0] % 460), int(p[1])), 2)
        y = (t * 3.5) % 560 - 40
        self._arqueologo(9, 3, (ANCHO // 2, int(y + 60)), angulo=(t * 2) % 360)

    def _escena_templo(self, t, pagina):
        """Dentro del templo: tres pares de ojos lo miran."""
        self._fondo_oscuro(150)
        tenues = tuple(n for i, n in enumerate(POSICION_JEFES) if (t // 40) % 3 == i or t > 200)
        self._ojos(t, activos=(), tenues=tenues or tuple(POSICION_JEFES))
        pygame.draw.rect(self.mundo, (14, 16, 14), (0, 378, ANCHO, 12))
        mira_arriba = (t // 60) % 2 == 0
        self._arqueologo(0 if mira_arriba else 1, 2, (ANCHO // 2, 378))

    def _escena_rey(self, t, pagina):
        """Presenta a uno de los tres reyes."""
        nombre = pagina["rey"]
        rey = REYES[nombre]
        base = pygame.Surface((ANCHO, ALTO))
        original, self.mundo = self.mundo, base
        self._fondo_oscuro(170)
        self._ojos(t, activos=(nombre,), tenues=tuple(n for n in POSICION_JEFES if n != nombre))
        cx = POSICION_JEFES[nombre][0] + 22
        cy = POSICION_JEFES[nombre][1] + 35
        self._halo((cx, cy), 120, rey["color"], 0.7 + 0.3 * math.sin(t / 8))
        self.mundo = original

        if nombre == "naranja":                       # el mundo gira
            imagen = pygame.transform.rotozoom(base, 7 * math.sin(t / 30), 1.2)
            self.mundo.blit(imagen, imagen.get_rect(center=(ANCHO // 2, ALTO // 2)))
        elif nombre == "rojo":                        # el mundo se refleja
            self.mundo.blit(pygame.transform.flip(base, True, False) if (t // 50) % 2 else base, (0, 0))
        else:                                         # el mundo se hunde en azul
            self.mundo.blit(base, (0, 0))
            velo = pygame.Surface((ANCHO, ALTO))
            velo.fill((20, 50, 120))
            velo.set_alpha(int(40 + 25 * math.sin(t / 30)))
            self.mundo.blit(velo, (0, 0))

        self._texto(rey["nombre"], self.f_rey, rey["color"], centro=(ANCHO // 2, 70))
        self._texto(rey["titulo"], self.f_menu, BLANCO, centro=(ANCHO // 2, 125))

    def _escena_reglas(self, t, pagina):
        """Llaves, bandera y enemigos."""
        self._fondo_oscuro(170)
        flota = int(5 * math.sin(t / 12))
        self._texto("Reúne las llaves...", self.f_normal, BLANCO, centro=(ANCHO // 2, 60))
        for k in range(3):
            self.mundo.blit(self.icono_llave, (ANCHO // 2 - 230 + k * 60, 90 + int(5 * math.sin(t / 12 + k))))
        self.mundo.blit(self.icono_bandera_bloq if (t // 60) % 2 == 0 else self.icono_bandera,
                        (ANCHO // 2 + 100, 90))
        self._texto("...y abre la bandera", self.f_normal, BLANCO, centro=(ANCHO // 2 + 125, 160))
        self._texto("Cuidado con los guardianes, murciélagos y sombras", self.f_normal, BLANCO,
                    centro=(ANCHO // 2, 215))
        for k, imagen in enumerate(self.enemigos):
            self.mundo.blit(imagen, (ANCHO // 2 - 140 + k * 110, 245 + (flota if k == 1 else 0)))

    def _escena_luz(self, t, pagina):
        """La luz lejana de la salida."""
        self._fondo_oscuro(140)
        brillo = 0.75 + 0.25 * math.sin(t / 25)
        rayo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.polygon(rayo, (220, 255, 190, int(60 * brillo)), [(330, 0), (480, 0), (640, 380), (170, 380)])
        self.mundo.blit(rayo, (0, 0))
        self._halo((400, 25), 230, (200, 255, 160), brillo)
        pygame.draw.rect(self.mundo, (14, 16, 14), (0, 378, ANCHO, 12))
        self._arqueologo(8 if (t // 40) % 2 else 0, 3, (ANCHO // 2, 378))

    # ------------------------------------------------------ escenas: final
    def _escena_temblor(self, t, pagina):
        """El templo tiembla y los tres reyes rugen."""
        fuerza = min(8, 1 + t / 25)
        base = pygame.Surface((ANCHO, ALTO))
        original, self.mundo = self.mundo, base
        self._fondo_oscuro(90)
        self._ojos(t, activos=("naranja", "rojo", "azul"))
        for nombre, pos in POSICION_JEFES.items():
            self._halo((pos[0] + 22, pos[1] + 35), 100, REYES[nombre]["color"], 0.6 + 0.4 * math.sin(t / 5))
        for p in self.polvo:                                              # piedras que caen
            p[1] += p[2] * 3
            if p[1] > ALTO:
                p[1] = 0
            pygame.draw.rect(base, (90, 95, 85), (int(p[0]), int(p[1]), 4, 6))
        self.mundo = original
        dx = random.uniform(-fuerza, fuerza)
        dy = random.uniform(-fuerza, fuerza)
        self.mundo.fill((0, 0, 0))
        self.mundo.blit(base, (dx, dy))
        if t > 150:                                                       # destello blanco final
            velo = pygame.Surface((ANCHO, ALTO))
            velo.fill((255, 255, 255))
            velo.set_alpha(min(160, (t - 150) * 3))
            self.mundo.blit(velo, (0, 0))

    def _escena_pasadizo(self, t, pagina):
        """Un tunel con luz al fondo, el arqueologo corre hacia ella."""
        self.mundo.fill((5, 6, 6))
        fase = (t * 0.05) % 1
        crecimiento = min(t * 0.12, 70)
        centro = (ANCHO // 2, 190)
        for k in range(15, -1, -1):
            d = k + fase
            mitad = 14 * 1.34 ** d
            brillo = max(0.0, 1 - d / 15)
            color = mezclar((10, 14, 10), (120, 150, 100), brillo ** 1.5)
            rect = pygame.Rect(0, 0, mitad * 2, mitad * 1.5)
            rect.center = centro
            pygame.draw.rect(self.mundo, color, rect, 0)
            pygame.draw.rect(self.mundo, mezclar(color, (0, 0, 0), 0.5), rect, 2)
        luz = pygame.Rect(0, 0, 30 + crecimiento * 2, 24 + crecimiento * 1.5)
        luz.center = centro
        pygame.draw.rect(self.mundo, (255, 255, 225), luz)
        self._halo(centro, 160, (255, 255, 200), 0.5 + crecimiento / 140)
        self._arqueologo(2 + (t // 4) % 6, 2, (ANCHO // 2, 372))

    def _escena_amanecer(self, t, pagina):
        self._dia(t, min(1.0, t / 240))
        self._arqueologo(0 if (t // 50) % 2 == 0 else 1, 3, (300, 395))
        self._entrada_suave(t, 80, (255, 255, 255))

    def _escena_ruinas(self, t, pagina):
        self._dia(t, 1.0)
        # La entrada del templo y su puerta de piedra cerrandose
        pygame.draw.rect(self.mundo, (104, 100, 90), (540, 200, 200, 145))
        pygame.draw.circle(self.mundo, (104, 100, 90), (640, 200), 100)
        pygame.draw.rect(self.mundo, (8, 8, 10), (600, 245, 80, 100))
        pygame.draw.circle(self.mundo, (8, 8, 10), (640, 247), 40)
        apagado = max(0.0, 1 - t / 260)
        for color, (x, y) in zip(("naranja", "rojo", "azul"), ((616, 285), (640, 300), (664, 285))):
            if apagado > 0 and (t // 12) % 6 != 0:
                tono = mezclar((0, 0, 0), REYES[color]["color"], apagado)
                pygame.draw.circle(self.mundo, tono, (x - 5, y), 3)
                pygame.draw.circle(self.mundo, tono, (x + 5, y), 3)
        cierre = min(1.0, t / 300)
        pygame.draw.rect(self.mundo, (92, 88, 80), (594, 240, 92, int(105 * cierre)))
        pygame.draw.rect(self.mundo, (70, 66, 60), (594, 240, 92, int(105 * cierre)), 3)
        self._arqueologo(0 if (t // 50) % 2 == 0 else 1, 3, (300, 395))

    def _escena_fin(self, t, pagina):
        self._dia(t, 1.0)
        self._arqueologo(0 if (t // 50) % 2 == 0 else 1, 3, (ANCHO // 2, 440))
        self._texto("FIN", self.f_titulo, (255, 255, 255), centro=(ANCHO // 2, 95))
        self._texto("¡LOGRASTE ESCAPAR!", self.f_rey, DORADO, centro=(ANCHO // 2, 190))
        self._texto("Gracias por jugar", self.f_menu, (255, 255, 255), centro=(ANCHO // 2, 250))
        if (t // 30) % 2 == 0:
            self._texto("ENTER para volver al menú", self.f_normal, (255, 255, 255), centro=(ANCHO // 2, 540))

    def _dia(self, t, sol):
        """Selva de dia. sol: 0 = recien amanece (naranja), 1 = pleno dia (celeste)."""
        self._degradado(mezclar((255, 150, 100), (100, 180, 255), sol),
                        mezclar((255, 215, 150), (200, 235, 255), sol), 0, 345)
        sol_y = 330 - 215 * sol
        self._halo((560, int(sol_y)), 150, (255, 240, 170), 0.9)
        pygame.draw.circle(self.mundo, (255, 245, 205), (560, int(sol_y)), 36)
        for x, y, r in self.copas_lejos:
            pygame.draw.circle(self.mundo, mezclar((90, 140, 100), (80, 150, 90), sol), (x, y), r)
        for x, y, r in self.copas_cerca:
            pygame.draw.circle(self.mundo, (45, 110, 55), (x, y + 10), r)
        pygame.draw.rect(self.mundo, (64, 128, 58), (0, 352, ANCHO, ALTO - 352))
        pygame.draw.rect(self.mundo, (82, 150, 68), (0, 352, ANCHO, 8))
        for k in range(3):                                               # pajaros
            x = (t * 1.4 + k * 170) % (ANCHO + 80) - 40
            y = 90 + k * 28 + 6 * math.sin(t / 10 + k)
            ala = 6 * math.sin(t / 5 + k)
            pygame.draw.lines(self.mundo, (40, 50, 60), False, [(x - 10, y - ala), (x, y), (x + 10, y - ala)], 2)
