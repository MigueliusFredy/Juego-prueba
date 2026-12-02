"""
Genera TODO el arte del juego (se ejecuta desde la carpeta del proyecto):

    python herramientas/generar_graficos.py

Crea (o sobreescribe!) estos archivos en recursos/imagenes:

  Escenario y criaturas (tematica de templo antiguo en la selva):
    fondo.png                  interior del templo tomado por la selva (800 x 600)
    plataforma_fina.png        losa delgada (32 x 12)
    enemigo_guardian.png       idolo de piedra (E)
    enemigo_murcielago1.png    murcielago con alas arriba (M)
    enemigo_murcielago2.png    murcielago con alas abajo (M)
    enemigo_sombra.png         sombra acechadora (e)

  Arqueologo y objetos:
    jugador_hoja.png      hoja de sprites: 11 cuadros de 32x32 en fila
                            0-1 quieto, 2-7 caminar, 8 salto subiendo, 9 salto cayendo, 10 herido
    llave.png             llave dorada de templo (32x32)
    corazon_extra.png     corazon dorado con brillo (32x32)
    bandera_bloqueada.png bandera encadenada con candado (24x32)

OJO: si ya reemplazaste alguno de estos PNG con arte hecho a mano, este script lo pisara.
Para generar solo algunos, pasa sus nombres:  python herramientas/generar_graficos.py fondo llave
"""
import math
import os
import random
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")   # no abre ventana
import pygame

pygame.init()
pygame.display.set_mode((1, 1))   # hace falta para convert_alpha (sigue sin abrir ventana)
random.seed(7)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "recursos", "imagenes")
os.makedirs(CARPETA, exist_ok=True)


def guardar(sup, nombre):
    pygame.image.save(sup, os.path.join(CARPETA, nombre))
    print("creado:", nombre)


# ======================================================================= ESCENARIO Y CRIATURAS
NEGRO = (22, 18, 26)
def ruido(sup, fuerza):
    """Varia el tono pixel por pixel para dar textura de piedra."""
    ancho, alto = sup.get_size()
    for x in range(ancho):
        for y in range(alto):
            r, g, b, a = sup.get_at((x, y))
            if a == 0:
                continue
            d = random.randint(-fuerza, fuerza)
            sup.set_at((x, y), (max(0, min(255, r + d)),
                                max(0, min(255, g + d)),
                                max(0, min(255, b + d)), a))


def musgo(sup, x0, x1, y, profundidad):
    """Pone musgo colgando desde el borde de arriba."""
    for x in range(x0, x1):
        largo = random.randint(0, profundidad)
        for dy in range(largo):
            verde = (62 + random.randint(-8, 8), 100 + random.randint(-10, 14), 52)
            if sup.get_at((x, y + dy))[3] != 0:
                sup.set_at((x, y + dy), verde)


def plataforma_fina():
    s = pygame.Surface((32, 12), pygame.SRCALPHA)
    pygame.draw.rect(s, (86, 78, 76), (0, 0, 32, 12))
    pygame.draw.line(s, (128, 118, 106), (0, 0), (31, 0))
    pygame.draw.line(s, (112, 103, 94), (0, 1), (31, 1))
    pygame.draw.rect(s, (46, 40, 44), (0, 9, 32, 3))
    pygame.draw.line(s, (26, 22, 30), (0, 0), (0, 11))          # junta de la losa
    for x in (9, 20):                                             # muescas talladas
        pygame.draw.rect(s, (52, 46, 50), (x, 4, 3, 3))
    ruido(s, 6)
    musgo(s, 0, 32, 0, 6)
    return s


# ---------------------------------------------------------------------- fondo
def hoja(sup, x, y, ang, largo, color, claro=None):
    """Una hoja alargada que sale del punto (x, y) en la direccion 'ang' (grados)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    ancho = largo * 0.26
    mx, my = x + dx * largo * 0.5, y + dy * largo * 0.5
    punta = (x + dx * largo, y + dy * largo)
    pygame.draw.polygon(sup, color, [(x, y), (mx + nx * ancho, my + ny * ancho), punta, (mx - nx * ancho, my - ny * ancho)])
    if claro:
        pygame.draw.line(sup, claro, (x, y), punta, 1)


def mata(sup, x, y, n, largo, base_ang, abanico, color, claro):
    """Un grupo de hojas (palma / helecho) que nacen del mismo punto."""
    for i in range(n):
        ang = base_ang + (i / max(1, n - 1) - 0.5) * abanico + random.randint(-6, 6)
        hoja(sup, x, y, ang, largo * random.uniform(0.7, 1.15), color, claro)


def raiz(sup, x, largo, grosor):
    """Raiz gruesa que cuelga del techo y se va afinando."""
    px, py = x, 0
    for i in range(largo):
        px = x + math.sin(i * 0.045 + x) * 9 + math.sin(i * 0.11) * 3
        py = i
        g = max(1, int(grosor * (1 - i / largo * 0.8)))
        pygame.draw.circle(sup, (52, 36, 26), (int(px), py), g)
        pygame.draw.circle(sup, (84, 60, 40), (int(px) - g // 3, py), max(1, g // 3))


def liana(sup, x, largo):
    px = x
    for i in range(largo):
        px = x + math.sin(i * 0.06 + x * 0.3) * 5
        sup.set_at((int(px), i), (34, 78, 40))
        sup.set_at((int(px) + 1, i), (24, 56, 32))
        if i % 14 == 7:
            hoja(sup, px, i, random.choice((20, 160)) + random.randint(-15, 15), 7, (46, 110, 52))


def fondo():
    ancho, alto = 800, 600
    s = pygame.Surface((ancho, alto))
    for y in range(alto):                                      # degradado verde muy oscuro
        t = y / alto
        pygame.draw.line(s, (int(12 + 10 * t), int(22 + 14 * t), int(18 + 8 * t)), (0, y), (ancho, y))

    # ---- muro de bloques de piedra grandes, cubiertos de musgo
    for fila, y in enumerate(range(0, alto, 44)):
        x = -random.randint(0, 50)
        while x < ancho:
            w = random.randint(64, 116)
            tono = random.randint(-7, 7)
            base = (40 + tono, 50 + tono, 42 + tono)
            pygame.draw.rect(s, base, (x + 1, y + 1, w - 2, 42))
            pygame.draw.line(s, (58 + tono, 70 + tono, 58 + tono), (x + 2, y + 2), (x + w - 3, y + 2))   # luz arriba
            pygame.draw.rect(s, (14, 20, 17), (x, y, w, 44), 1)                                         # juntas
            for _ in range(random.randint(0, 2)):                                                       # manchas de musgo
                mx, my = x + random.randint(4, w - 10), y + random.randint(2, 30)
                pygame.draw.ellipse(s, (36 + random.randint(0, 10), 78 + random.randint(0, 18), 40), (mx, my, random.randint(8, 22), random.randint(5, 12)))
            x += w

    capa = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    # musgo que gotea desde las juntas
    for _ in range(150):
        x, y = random.randint(0, ancho), random.randrange(0, alto, 44)
        pygame.draw.line(capa, (60, 130, 60, 150), (x, y), (x, y + random.randint(4, 22)), 2)
    s.blit(capa, (0, 0))

    # ---- friso tallado (greca escalonada, estilo templo antiguo)
    pygame.draw.rect(s, (24, 32, 28), (0, 132, ancho, 34))
    pygame.draw.line(s, (62, 76, 62), (0, 132), (ancho, 132), 2)
    pygame.draw.line(s, (10, 14, 12), (0, 166), (ancho, 166), 2)
    for x in range(0, ancho, 34):
        paso = [(x + 3, 160), (x + 3, 146), (x + 13, 146), (x + 13, 152), (x + 21, 152), (x + 21, 140), (x + 31, 140)]
        pygame.draw.lines(s, (8, 12, 10), False, [(px + 1, py + 1) for px, py in paso], 2)       # sombra (tallado)
        pygame.draw.lines(s, (78, 98, 76), False, paso, 2)                                       # luz

    # ---- nichos oscuros con ojos que te miran
    pilares = [70, 290, 510, 730]
    nichos = []
    for cx in pilares[:-1]:
        nx = cx + 110
        pygame.draw.rect(s, (6, 9, 8), (nx - 20, 250, 40, 66))
        pygame.draw.rect(s, (60, 74, 60), (nx - 22, 248, 44, 70), 2)
        nichos.append(nx)

    # ---- hueco en el techo: asoma la selva y entra la luz
    hueco = [(285, 0), (535, 0), (518, 38), (478, 60), (410, 70), (338, 58), (300, 28)]
    for y in range(0, 72):
        t = y / 72
        pygame.draw.line(s, (int(200 - 70 * t), int(235 - 60 * t), int(140 - 50 * t)), (270, y), (550, y))
    marco = pygame.Surface((ancho, 90), pygame.SRCALPHA)         # borde de piedra rota alrededor del hueco
    marco.fill((0, 0, 0, 0))
    pygame.draw.rect(marco, (14, 20, 17, 255), (0, 0, ancho, 62))
    pygame.draw.polygon(marco, (0, 0, 0, 0), hueco)
    s.blit(marco, (0, 0))
    pygame.draw.lines(s, (70, 86, 66), True, hueco, 2)
    for _ in range(26):                                          # hojas que asoman por el borde
        px, py = random.choice(hueco)
        mata(s, px + random.randint(-12, 12), py, 3, random.randint(22, 42), random.randint(40, 140), 70, (20, 62, 30), (60, 130, 60))
    for _ in range(9):                                           # hojas iluminadas
        mata(s, random.randint(320, 500), random.randint(0, 20), 3, random.randint(20, 30), 90, 90, (96, 170, 70), (170, 220, 110))

    # ---- rayos de luz dorada/verde
    luz = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for x0, x1, a in ((300, 520, 20), (340, 470, 16), (390, 430, 14)):
        pygame.draw.polygon(luz, (230, 240, 150, a), [(x0, 40), (x1, 40), (x1 + 120, alto), (x0 - 60, alto)])
    s.blit(luz, (0, 0))

    # ---- pilares cuadrados tallados, abrazados por la vegetacion
    for cx in pilares:
        pygame.draw.rect(s, (28, 36, 31), (cx - 32, 62, 64, alto))
        pygame.draw.rect(s, (46, 58, 48), (cx - 32, 62, 8, alto))                     # lado con luz
        pygame.draw.rect(s, (10, 14, 12), (cx + 20, 62, 12, alto))                    # lado en sombra
        pygame.draw.rect(s, (8, 12, 10), (cx - 32, 62, 64, alto), 2)
        for y in range(190, alto - 60, 120):                                          # motivo escalonado
            for k in range(4):
                pygame.draw.rect(s, (66 - k * 6, 82 - k * 7, 66 - k * 6), (cx - 18 + k * 6, y + k * 6, 36 - k * 12, 36 - k * 12), 2)
        pygame.draw.rect(s, (40, 52, 44), (cx - 42, 62, 84, 20))                       # capitel
        pygame.draw.rect(s, (8, 12, 10), (cx - 42, 62, 84, 20), 2)
        pygame.draw.rect(s, (40, 52, 44), (cx - 42, alto - 36, 84, 22))                # base
        pygame.draw.rect(s, (8, 12, 10), (cx - 42, alto - 36, 84, 22), 2)
        for _ in range(26):                                                            # musgo en el pilar
            mx, my = cx + random.randint(-30, 22), random.randint(80, alto - 40)
            pygame.draw.ellipse(s, (38, 86, 44), (mx, my, random.randint(6, 16), random.randint(4, 10)))
        for yy in (70, 74):                                                            # musgo goteando del capitel
            for xx in range(cx - 40, cx + 40, 3):
                if random.random() < 0.6:
                    pygame.draw.line(s, (44, 104, 50), (xx, yy + 10), (xx, yy + 10 + random.randint(3, 18)))

    # ---- raices, lianas y helechos
    for x in (40, 150, 250, 340, 430, 560, 640, 770):
        raiz(s, x + random.randint(-20, 20), random.randint(120, 280), random.randint(4, 8))
    for x in range(20, ancho, 22):
        if random.random() < 0.7:
            liana(s, x + random.randint(-6, 6), random.randint(60, 200))
    for x in (30, 200, 380, 600, 770):
        mata(s, x, alto + 4, 7, random.randint(60, 90), -90, 150, (18, 52, 28), (50, 120, 56))
    for x in (110, 480, 690):
        mata(s, x, alto + 4, 5, random.randint(40, 60), -90, 110, (30, 82, 40), (80, 160, 80))

    # ---- niebla verde
    niebla = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for _ in range(14):
        x, y = random.randint(-100, ancho), random.randint(340, alto)
        pygame.draw.ellipse(niebla, (130, 190, 140, 14), (x, y, random.randint(200, 420), random.randint(40, 90)))
    s.blit(niebla, (0, 0))

    # ---- ojos en los nichos
    for nx in nichos:
        sep = random.randint(9, 13)
        color = random.choice(((255, 170, 30), (235, 50, 40)))
        glow = pygame.Surface((50, 30), pygame.SRCALPHA)
        for dx in (-sep // 2, sep // 2):
            pygame.draw.circle(glow, color + (55,), (25 + dx, 15), 9)
        s.blit(glow, (nx - 25, 283 - 15))
        for dx in (-sep // 2, sep // 2):
            pygame.draw.ellipse(s, color, (nx + dx - 2, 281, 5, 3))

    # ---- luciernagas
    for _ in range(16):
        x, y = random.randint(20, ancho - 20), random.randint(180, 520)
        g = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(g, (210, 245, 110, 45), (10, 10), 9)
        s.blit(g, (x - 10, y - 10))
        pygame.draw.circle(s, (235, 255, 150), (x, y), 1)

    # ---- vineta
    vin = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for i in range(70):
        a = int(160 * (1 - i / 70) ** 2)
        pygame.draw.rect(vin, (0, 6, 2, a), (i, i, ancho - 2 * i, alto - 2 * i), 1)
    s.blit(vin, (0, 0))
    return s


# ------------------------------------------------------------------ criaturas
def brillo(sup, centro, radio, color, alpha=60):
    capa = pygame.Surface(sup.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(capa, color + (alpha,), centro, radio)
    sup.blit(capa, (0, 0))


def guardian():
    """Idolo de piedra con ojos de brasa. Patrulla (E)."""
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    P, PL, PD = (104, 95, 88), (140, 130, 118), (70, 63, 62)
    for x in (5, 19):                                           # pies
        pygame.draw.rect(s, PD, (x, 26, 9, 6))
        pygame.draw.rect(s, NEGRO, (x, 26, 9, 6), 1)
    pygame.draw.rect(s, P, (6, 14, 20, 14))                      # cuerpo
    pygame.draw.rect(s, NEGRO, (6, 14, 20, 14), 1)
    pygame.draw.rect(s, P, (3, 1, 26, 15))                       # cabeza
    pygame.draw.rect(s, NEGRO, (3, 1, 26, 15), 1)
    pygame.draw.line(s, PL, (4, 2), (27, 2))
    pygame.draw.line(s, PL, (4, 2), (4, 14))
    pygame.draw.polygon(s, PD, [(5, 4), (14, 8), (5, 8)])        # cejas enojadas
    pygame.draw.polygon(s, PD, [(26, 4), (17, 8), (26, 8)])
    brillo(s, (10, 10), 7, (255, 140, 20), 70)
    brillo(s, (22, 10), 7, (255, 140, 20), 70)
    for ex in (7, 19):                                           # ojos
        pygame.draw.rect(s, (255, 140, 20), (ex, 8, 6, 4))
        pygame.draw.rect(s, (255, 230, 120), (ex + 2, 9, 2, 2))
    pygame.draw.rect(s, NEGRO, (7, 12, 18, 3))                   # boca con dientes
    for x in range(8, 24, 4):
        pygame.draw.polygon(s, (230, 225, 200), [(x, 12), (x + 2, 12), (x + 1, 15)])
    pygame.draw.lines(s, (60, 230, 210), True, [(16, 19), (19, 22), (16, 25), (13, 22)], 1)   # runa
    pygame.draw.lines(s, NEGRO, False, [(22, 3), (20, 7), (22, 10)], 1)                       # grieta
    for _ in range(6):                                           # musgo
        s.set_at((random.randint(4, 12), random.randint(2, 4)), (78, 120, 58))
    ruido(s, 5)
    return s


def murcielago(alas_arriba):
    """Murcielago espectral. Vuela en ondas (M)."""
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    punta = 3 if alas_arriba else 12
    izq = [(12, 13), (1, punta), (5, punta + 7), (8, punta + 4), (11, punta + 10), (13, 21)]
    der = [(31 - x, y) for x, y in izq]
    for ala in (izq, der):
        pygame.draw.polygon(s, (58, 32, 74), ala)
        pygame.draw.polygon(s, (24, 14, 34), ala, 1)
        pygame.draw.line(s, (96, 64, 118), ala[0], ala[1], 1)    # hueso del ala
    pygame.draw.ellipse(s, (42, 26, 54), (10, 9, 12, 15))        # cuerpo
    pygame.draw.ellipse(s, (24, 14, 34), (10, 9, 12, 15), 1)
    pygame.draw.polygon(s, (42, 26, 54), [(11, 11), (12, 5), (15, 10)])      # orejas
    pygame.draw.polygon(s, (42, 26, 54), [(21, 11), (20, 5), (17, 10)])
    brillo(s, (13, 14), 5, (255, 40, 40), 80)
    brillo(s, (19, 14), 5, (255, 40, 40), 80)
    pygame.draw.rect(s, (255, 60, 50), (12, 13, 3, 2))
    pygame.draw.rect(s, (255, 60, 50), (17, 13, 3, 2))
    pygame.draw.polygon(s, (235, 232, 220), [(13, 19), (15, 19), (14, 22)])  # colmillos
    pygame.draw.polygon(s, (235, 232, 220), [(17, 19), (19, 19), (18, 22)])
    return s


def sombra():
    """Sombra acechadora: despierta cuando te acercas y te persigue (e)."""
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    brillo(s, (16, 15), 15, (40, 200, 170), 35)
    brillo(s, (16, 15), 12, (40, 200, 170), 45)
    cuerpo = [(4, 14), (6, 6), (12, 2), (20, 2), (26, 6), (28, 14), (28, 28), (25, 24), (22, 31),
              (18, 25), (15, 31), (11, 25), (8, 30), (5, 24), (4, 28)]
    pygame.draw.polygon(s, (10, 8, 16), cuerpo)
    pygame.draw.polygon(s, (30, 70, 70), cuerpo, 1)
    for ex in (7, 18):                                           # ojos enormes
        pygame.draw.ellipse(s, (170, 255, 240), (ex, 8, 7, 8))
        pygame.draw.rect(s, (10, 8, 16), (ex + 3, 9, 2, 6))
    pygame.draw.lines(s, (170, 255, 240), False,                  # sonrisa de dientes
                      [(8, 21), (11, 24), (13, 21), (16, 24), (19, 21), (22, 24), (24, 21)], 1)
    return s



# ======================================================================= ARQUEOLOGO Y OBJETOS
# ------------------------------------------------------------------ paleta
OUT = (28, 20, 24)            # contorno oscuro (igual de oscuro que el resto del juego)
PIEL, PIEL_S = (236, 190, 146), (190, 136, 98)
PELO = (70, 44, 30)
SOMB, SOMB_L, SOMB_D = (128, 82, 44), (164, 112, 62), (88, 54, 32)   # sombrero de fieltro
CINTA = (150, 38, 36)                                                  # cinta del sombrero
CHAL, CHAL_L, CHAL_D = (122, 76, 42), (156, 102, 58), (86, 52, 32)    # chaleco de cuero
CAM, CAM_D = (214, 192, 134), (170, 148, 98)                           # camisa caqui
PAN, PAN_D = (156, 134, 92), (116, 98, 66)                             # pantalon
BOTA, BOTA_L = (84, 52, 36), (122, 82, 54)
ORO, ORO_D = (240, 200, 76), (176, 132, 40)
PAÑUELO, PAÑUELO_D = (210, 62, 52), (150, 38, 38)
MOCH, MOCH_D = (170, 130, 76), (120, 88, 50)
CUERDA = (72, 50, 34)


def lienzo(w=32, h=32):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def caja(s, x, y, w, h, color, borde=True):
    """Rectangulo con contorno de 1 px."""
    if borde:
        pygame.draw.rect(s, OUT, (x - 1, y - 1, w + 2, h + 2))
    pygame.draw.rect(s, color, (x, y, w, h))


def trazo(s, p0, p1, color, grosor, borde=True):
    """Linea gruesa hecha de cuadritos (se ve bien en pixel art), con contorno."""
    def pasar(c, g):
        x0, y0 = p0
        x1, y1 = p1
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            pygame.draw.rect(s, c, (x - g // 2, y - g // 2, g, g))
    if borde:
        pasar(OUT, grosor + 2)
    pasar(color, grosor)


def pie(s, fx, fy, color=BOTA):
    """Bota: (fx, fy) es el punto de apoyo (suela). La punta mira a la derecha."""
    caja(s, fx - 2, fy - 3, 6, 4, color)
    pygame.draw.line(s, BOTA_L, (fx - 1, fy - 3), (fx + 2, fy - 3))      # brillo del cuero
    pygame.draw.line(s, OUT, (fx - 2, fy), (fx + 3, fy))                    # suela


def pierna(s, cadera, tobillo, oscura):
    trazo(s, cadera, tobillo, PAN_D if oscura else PAN, 3)


def brazo(s, hombro, mano, oscuro):
    trazo(s, hombro, mano, CAM_D if oscuro else CAM, 3)
    pygame.draw.rect(s, PIEL, (mano[0] - 1, mano[1] - 1, 3, 3))           # mano


# ------------------------------------------------------------------ figura
def arqueologo(bob=0, pie_a=(13, 30), pie_b=(18, 30), mano_a=(10, 22), mano_b=(21, 22),
               cola=1, ojos="abiertos", sombrero_dy=0, rodilla=0, mochila_dy=0):
    """
    Dibuja al arqueologo mirando a la derecha. Todos los numeros son pixeles.
      bob          cuanto baja/sube el torso y la cabeza (negativo = sube)
      pie_a/pie_b  donde apoya cada pie (a = pierna de atras, b = pierna de adelante)
      mano_a/b     donde queda cada mano (a = brazo de atras)
      cola         cuanto ondea la cola del panuelo (0 = quieta, 1..3)
      ojos         "abiertos", "cerrados" o "asustado"
    """
    s = lienzo()
    cx = 16
    t = bob  # desplazamiento vertical del torso

    # --- mochila con bolsa de dormir (detras del torso)
    my = 15 + t + mochila_dy
    caja(s, 6, my, 6, 8, MOCH)
    pygame.draw.line(s, MOCH_D, (7, my + 2), (10, my + 2))
    caja(s, 6, my - 3, 6, 3, (74, 130, 140))                              # bolsa de dormir
    pygame.draw.line(s, (120, 180, 186), (7, my - 2), (10, my - 2))

    # --- brazo de atras (oscuro) y pierna de atras (oscura)
    brazo(s, (13, 17 + t), mano_a, True)
    pierna(s, (14, 23 + t), (pie_a[0], pie_a[1] - 2 - rodilla), True)
    pie(s, pie_a[0], pie_a[1], BOTA)

    # --- pierna de adelante
    pierna(s, (18, 23 + t), (pie_b[0], pie_b[1] - 2), False)
    pie(s, pie_b[0], pie_b[1])

    # --- torso: chaleco de cuero sobre camisa caqui
    caja(s, 11, 14 + t, 10, 10, CHAL)
    pygame.draw.rect(s, CAM, (15, 14 + t, 4, 8))                          # camisa que asoma
    pygame.draw.line(s, CAM_D, (15, 14 + t), (15, 21 + t))
    pygame.draw.line(s, CHAL_L, (12, 15 + t), (14, 15 + t))               # brillo del cuero
    pygame.draw.line(s, CHAL_D, (12, 20 + t), (14, 20 + t))
    # cinturon con hebilla dorada
    pygame.draw.rect(s, OUT, (11, 22 + t, 10, 2))
    pygame.draw.rect(s, ORO, (17, 22 + t, 2, 2))
    # latigo enrollado en la cadera (detalle de aventurero)
    pygame.draw.ellipse(s, OUT, (8, 21 + t, 6, 6))
    pygame.draw.ellipse(s, CUERDA, (9, 22 + t, 4, 4))
    pygame.draw.rect(s, OUT, (10, 23 + t, 2, 2))
    # correa de la bolsa cruzando el pecho + bolsa en la cadera
    trazo(s, (12, 15 + t), (20, 23 + t), MOCH, 1, borde=False)
    caja(s, 17, 22 + t, 6, 5, MOCH)
    pygame.draw.line(s, ORO, (19, 23 + t), (20, 23 + t))                   # hebilla de la bolsa
    pygame.draw.line(s, MOCH_D, (18, 26 + t), (22, 26 + t))

    # --- panuelo rojo al cuello, con su colita ondeando atras
    caja(s, 13, 12 + t, 7, 3, PAÑUELO)
    pygame.draw.line(s, PAÑUELO_D, (13, 14 + t), (19, 14 + t))
    if cola:
        trazo(s, (13, 13 + t), (13 - 3 - cola, 13 + t + (cola - 1)), PAÑUELO, 2)

    # --- cabeza
    hy = 6 + t
    caja(s, 13, hy + 2, 8, 6, PIEL)                                        # cara
    pygame.draw.rect(s, PIEL, (21, hy + 4, 1, 2))                          # nariz
    pygame.draw.rect(s, OUT, (21, hy + 6, 1, 1))
    pygame.draw.rect(s, PIEL_S, (13, hy + 6, 8, 2))                        # sombra de la mandibula
    pygame.draw.rect(s, PELO, (13, hy + 3, 2, 3))                          # patilla / pelo
    pygame.draw.rect(s, PIEL_S, (15, hy + 4, 1, 2))                        # oreja
    pygame.draw.line(s, (122, 80, 58), (17, hy + 7), (20, hy + 7))         # boca / barba corta
    if ojos == "abiertos":
        pygame.draw.rect(s, (255, 255, 255), (18, hy + 4, 3, 2))
        pygame.draw.rect(s, OUT, (19, hy + 4, 2, 2))
    elif ojos == "cerrados":
        pygame.draw.line(s, OUT, (18, hy + 5), (20, hy + 5))
    else:  # asustado: ojos grandes
        pygame.draw.rect(s, (255, 255, 255), (17, hy + 3, 4, 3))
        pygame.draw.rect(s, OUT, (19, hy + 4, 2, 2))
        pygame.draw.rect(s, OUT, (19, hy + 7, 2, 1))                        # boca abierta

    # --- sombrero de aventurero (fedora) con cinta y pluma
    sy = sombrero_dy
    caja(s, 12, 2 + t + sy, 10, 4, SOMB)                                   # copa (baja, para que quepa)
    s.set_at((11, 1 + t + sy), (0, 0, 0, 0))                               # esquinas redondeadas
    s.set_at((22, 1 + t + sy), (0, 0, 0, 0))
    pygame.draw.line(s, SOMB_D, (15, 2 + t + sy), (18, 2 + t + sy))        # abolladura de arriba
    pygame.draw.line(s, SOMB_L, (13, 3 + t + sy), (14, 3 + t + sy))
    pygame.draw.rect(s, CINTA, (12, 4 + t + sy, 10, 2))                    # cinta
    pygame.draw.rect(s, ORO, (19, 4 + t + sy, 2, 2))                       # insignia
    pygame.draw.rect(s, OUT, (8, 6 + t + sy, 18, 3))                       # ala (contorno)
    pygame.draw.rect(s, SOMB_L, (9, 7 + t + sy, 16, 1))                    # ala, luz
    pygame.draw.rect(s, SOMB_D, (9, 8 + t + sy, 16, 1))                    # ala, sombra
    pygame.draw.rect(s, SOMB, (9, 7 + t + sy, 4, 1))
    # pluma verde clavada en la cinta
    trazo(s, (13, 4 + t + sy), (10, 2 + t + sy), (60, 160, 110), 1, borde=False)

    # --- brazo de adelante (por encima del torso)
    brazo(s, (17, 17 + t), mano_b, False)
    return s


# ------------------------------------------------------------------ animaciones
def cuadros_arqueologo():
    cuadros = []

    # 0-1: quieto (el segundo cuadro respira y parpadea)
    cuadros.append(arqueologo(bob=0, pie_a=(13, 30), pie_b=(19, 30), mano_a=(10, 24), mano_b=(21, 24), cola=0))
    cuadros.append(arqueologo(bob=1, pie_a=(13, 30), pie_b=(19, 30), mano_a=(10, 25), mano_b=(21, 25),
                              cola=0, ojos="cerrados", mochila_dy=0))

    # 2-7: caminar, 6 cuadros.
    for i in range(6):
        fase = i / 6 * 2 * math.pi
        paso = math.sin(fase)
        sube_a = max(0.0, math.sin(fase + math.pi))      # la pierna de atras se levanta en media vuelta
        sube_b = max(0.0, math.sin(fase))
        bob = -1 if abs(paso) < 0.5 else 0               # el cuerpo sube un poco entre pasos
        pie_a = (round(13 - 4 * paso), round(30 - 3 * sube_a))
        pie_b = (round(19 + 4 * paso), round(30 - 3 * sube_b))
        mano_a = (round(10 + 4 * paso), 23 + bob)         # los brazos se mueven al reves que las piernas
        mano_b = (round(21 - 4 * paso), 23 + bob)
        cuadros.append(arqueologo(bob=bob, pie_a=pie_a, pie_b=pie_b, mano_a=mano_a, mano_b=mano_b,
                                  cola=1 + (i % 2) + 1, rodilla=0,
                                  mochila_dy=(1 if bob == 0 else 0)))

    # 8: salto subiendo (brazo adelante arriba, rodilla al pecho, panuelo hacia abajo)
    cuadros.append(arqueologo(bob=-1, pie_a=(12, 28), pie_b=(20, 25), mano_a=(9, 20), mano_b=(24, 12),
                              cola=3, rodilla=2, mochila_dy=1, sombrero_dy=0))
    # 9: salto cayendo (piernas estiradas, brazos abiertos, panuelo hacia arriba)
    cuadros.append(arqueologo(bob=0, pie_a=(11, 30), pie_b=(21, 30), mano_a=(6, 17), mano_b=(26, 17),
                              cola=1, mochila_dy=-1, sombrero_dy=-1))
    # 10: herido (ojos asustados, sombrero volando hacia arriba, brazos al aire)
    cuadros.append(arqueologo(bob=1, pie_a=(11, 30), pie_b=(19, 30), mano_a=(7, 16), mano_b=(24, 15),
                              cola=3, ojos="asustado", sombrero_dy=-1))
    return cuadros


# ------------------------------------------------------------------ objetos
def llave():
    """Llave dorada de templo con cabeza de sol."""
    s = lienzo()
    # aro (cabeza)
    pygame.draw.circle(s, OUT, (11, 11), 8)
    pygame.draw.circle(s, ORO, (11, 11), 7)
    pygame.draw.circle(s, ORO_D, (11, 11), 7, 2)
    pygame.draw.circle(s, OUT, (11, 11), 3)
    pygame.draw.circle(s, (70, 40, 20), (11, 11), 2)
    pygame.draw.line(s, (255, 244, 170), (6, 7), (9, 5), 2)                # brillo
    # vastago
    pygame.draw.polygon(s, OUT, [(16, 14), (17, 16), (29, 28), (28, 29), (26, 29), (15, 17)])
    trazo(s, (16, 16), (27, 27), ORO, 3)
    trazo(s, (15, 15), (26, 26), (255, 232, 130), 1, borde=False)
    # dientes
    for (x0, y0, x1, y1) in ((22, 22, 26, 18), (26, 26, 30, 22)):
        trazo(s, (x0, y0), (x1, y1), ORO, 2)
    # gema
    pygame.draw.rect(s, (60, 220, 200), (10, 10, 3, 3))
    return s


def corazon_extra():
    """Corazon dorado con gema y destellos (se distingue del rojo normal)."""
    s = lienzo()
    forma = [
        "...XXXX....XXXX...",
        "..XOOOOX..XOOOOX..",
        ".XOWWOOOXXOOOOOOX.",
        ".XOWOOOOOOOOOOOOX.",
        ".XOOOOOOOOOOOOOOX.",
        ".XOOOOOOOOOOOOODX.",
        "..XOOOOOOOOOOODX..",
        "...XOOOOOOOOODX...",
        "....XOOOOOOODX....",
        ".....XOOOOODX.....",
        "......XOOODX......",
        ".......XODX.......",
        "........XX........",
    ]
    cols = {"X": OUT, "O": ORO, "W": (255, 246, 190), "D": ORO_D}
    for j, fila in enumerate(forma):
        for i, c in enumerate(fila):
            if c in cols:
                s.set_at((7 + i - 2, 9 + j - 3), cols[c])
    # gema roja en el centro
    pygame.draw.rect(s, (216, 40, 56), (14, 11, 3, 3))
    s.set_at((14, 11), (255, 150, 160))
    # destellos
    for (x, y) in ((4, 5), (27, 8), (24, 26)):
        pygame.draw.line(s, (255, 255, 220), (x - 2, y), (x + 2, y))
        pygame.draw.line(s, (255, 255, 220), (x, y - 2), (x, y + 2))
    return s


def bandera_bloqueada():
    """Bandera apagada, atada con cadenas y un candado dorado."""
    ruta = os.path.join(CARPETA, "bandera.png")
    base = pygame.image.load(ruta).convert_alpha() if os.path.exists(ruta) else lienzo(24, 32)
    base = pygame.transform.scale(base, (24, 32))
    # apagar los colores (gris azulado oscuro)
    gris = base.copy()
    for x in range(24):
        for y in range(32):
            r, g, b, a = gris.get_at((x, y))
            if a:
                m = (r * 30 + g * 59 + b * 11) // 100
                gris.set_at((x, y), (int(m * 0.55) + 8, int(m * 0.55) + 10, int(m * 0.6) + 16, a))
    s = lienzo(24, 32)
    s.blit(gris, (0, 0))
    # cadena cruzada (eslabones)
    for (p0, p1) in (((2, 10), (22, 22)), ((22, 10), (2, 22))):
        n = 10
        for k in range(n + 1):
            x = round(p0[0] + (p1[0] - p0[0]) * k / n)
            y = round(p0[1] + (p1[1] - p0[1]) * k / n)
            pygame.draw.rect(s, OUT, (x - 1, y - 1, 3, 3))
            if k % 2 == 0:
                pygame.draw.rect(s, (150, 156, 170), (x, y, 1, 1))
    # candado
    pygame.draw.arc(s, OUT, (8, 8, 8, 9), 0, math.pi, 3)
    pygame.draw.arc(s, (190, 196, 210), (9, 9, 6, 7), 0, math.pi, 1)
    caja(s, 8, 15, 8, 7, ORO)
    pygame.draw.rect(s, ORO_D, (8, 20, 8, 2))
    pygame.draw.rect(s, OUT, (11, 17, 2, 3))
    return s



def hoja_jugador():
    cuadros = cuadros_arqueologo()
    hoja = lienzo(32 * len(cuadros), 32)
    for i, c in enumerate(cuadros):
        hoja.blit(c, (i * 32, 0))
    return hoja


GENERADORES = {
    "fondo": lambda: guardar(fondo(), "fondo.png"),
    "plataforma_fina": lambda: guardar(plataforma_fina(), "plataforma_fina.png"),
    "enemigos": lambda: [guardar(guardian(), "enemigo_guardian.png"),
                         guardar(murcielago(True), "enemigo_murcielago1.png"),
                         guardar(murcielago(False), "enemigo_murcielago2.png"),
                         guardar(sombra(), "enemigo_sombra.png")],
    "jugador": lambda: guardar(hoja_jugador(), "jugador_hoja.png"),
    "llave": lambda: guardar(llave(), "llave.png"),
    "corazon_extra": lambda: guardar(corazon_extra(), "corazon_extra.png"),
    "bandera_bloqueada": lambda: guardar(bandera_bloqueada(), "bandera_bloqueada.png"),
}


if __name__ == "__main__":
    pedidos = sys.argv[1:] or list(GENERADORES)
    desconocidos = [p for p in pedidos if p not in GENERADORES]
    if desconocidos:
        sys.exit(f"No conozco: {desconocidos}. Opciones: {list(GENERADORES)}")
    for nombre in pedidos:
        GENERADORES[nombre]()
    print("\nListo.")
