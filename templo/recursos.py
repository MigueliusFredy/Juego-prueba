"""Todo lo que se carga desde la carpeta 'recursos': imagenes y sonidos.

    imagen = cargar_imagen("llave.png", (30, 30), (240, 200, 76))
    sonido = Sonido("muerte")          # busca recursos/sonidos/muerte.mp3, .ogg o .wav
    sonido.reproducir()

Si un archivo no existe, el juego no falla: usa un cuadro de color / no suena nada.
"""
import os
import pygame

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_IMAGENES = os.path.join(RAIZ, "recursos", "imagenes")
CARPETA_SONIDOS = os.path.join(RAIZ, "recursos", "sonidos")
EXTENSIONES_SONIDO = (".mp3", ".ogg", ".wav")


# ------------------------------------------------------------------ imagenes
def cargar_imagen(nombre, tamano, color, respaldo=None):
    """Carga una imagen de recursos/imagenes y la ajusta a 'tamano'.
    tamano=None la deja con su tamano original (entonces 'respaldo' es el tamano
    del cuadro de color que se usa si el archivo no existe)."""
    ruta = os.path.join(CARPETA_IMAGENES, nombre)
    if os.path.exists(ruta):
        imagen = pygame.image.load(ruta).convert_alpha()
        return imagen if tamano is None else pygame.transform.scale(imagen, tamano)
    imagen = pygame.Surface(tamano or respaldo, pygame.SRCALPHA)
    imagen.fill(color)
    return imagen


def apagar(imagen, factor=0.35):
    """Copia de la imagen en grises oscuros (corazon vacio, llave que aun no tienes)."""
    copia = imagen.copy()
    ancho, alto = copia.get_size()
    for x in range(ancho):
        for y in range(alto):
            r, g, b, a = copia.get_at((x, y))
            if a:
                gris = int((r * 30 + g * 59 + b * 11) // 100 * factor) + 20
                copia.set_at((x, y), (gris, gris, gris + 6, a))
    return copia


def tenir(imagen, color):
    """Copia de la imagen con un tinte de color sumado (para distinguir plataformas)."""
    copia = imagen.copy()
    copia.fill(color, special_flags=pygame.BLEND_RGB_ADD)
    return copia


def imagen_larga(base, cuadros, tile, grosor):
    """Une varios cuadros de una plataforma delgada en una sola imagen."""
    imagen = pygame.Surface((cuadros * tile, grosor), pygame.SRCALPHA)
    for i in range(cuadros):
        imagen.blit(base, (i * tile, 0))
    return imagen


# ------------------------------------------------------------------- sonidos
def buscar_sonido(nombre):
    """Devuelve la ruta del archivo de sonido (.mp3, .ogg o .wav) o None si no existe."""
    for extension in EXTENSIONES_SONIDO:
        ruta = os.path.join(CARPETA_SONIDOS, nombre + extension)
        if os.path.exists(ruta):
            return ruta
    return None


class Sonido:
    """Un sonido del juego. Si el archivo no existe o el equipo no tiene audio,
    no hace nada (el juego no falla)."""

    def __init__(self, nombre):
        self.sonido = None   # se usa pygame.mixer.Sound cuando se puede
        self.ruta = None     # respaldo: pygame.mixer.music si Sound no abre el archivo
        self.canal = None

        if not pygame.mixer.get_init():
            print("AVISO: no se pudo iniciar el audio.")
            return

        ruta = buscar_sonido(nombre)
        if ruta is None:
            print(f"AVISO: no se encontro el sonido '{nombre}' en recursos/sonidos.")
            return

        try:
            self.sonido = pygame.mixer.Sound(ruta)
        except pygame.error:
            self.ruta = ruta

    def reproducir(self):
        try:
            if self.sonido:
                self.canal = self.sonido.play()
            elif self.ruta:
                pygame.mixer.music.load(self.ruta)
                pygame.mixer.music.play()
        except pygame.error as error:
            print("AVISO: no se pudo reproducir el sonido:", error)

    def sonando(self):
        """True mientras el sonido sigue sonando."""
        if self.sonido:
            return self.canal is not None and self.canal.get_busy()
        if self.ruta:
            return pygame.mixer.music.get_busy()
        return False


NOMBRES_SONIDOS = (
    "muerte", "ganaste", "sideral_risa", "volver_intentar", "quit",
    "llave", "corazon", "dano", "desbloqueo",
    "naranja_efecto", "rojo_efecto", "azul_efecto",
)


def cargar_sonidos():
    """Devuelve un diccionario {nombre: Sonido} con todos los sonidos del juego."""
    sonidos = {}
    for nombre in NOMBRES_SONIDOS:
        sonidos[nombre] = Sonido(nombre)
    return sonidos
