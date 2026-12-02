"""Musica de fondo. Usa los archivos de recursos/sonidos:

    musica_menu     menu e introduccion
    musica_juego    durante los niveles
    musica_final    pantalla del final

Para poner TU musica: copia tu archivo (.mp3, .ogg o .wav) a recursos/sonidos con el
mismo nombre (por ejemplo musica_juego.mp3). Si hay un .mp3 y un .wav con el mismo
nombre, gana el .mp3, asi que no hace falta borrar nada.
Si falta un archivo, simplemente no suena nada (el juego no falla).
"""
import pygame
from .recursos import buscar_sonido

VOLUMEN = 0.45          # volumen normal de la musica (0.0 a 1.0)
VOLUMEN_BAJO = 0.15     # volumen mientras suena un cartel o efecto importante


class Musica:
    def __init__(self):
        self.activa = pygame.mixer.get_init() is not None
        self.silenciada = False
        self.actual = None

    def poner(self, nombre):
        """Empieza a sonar en bucle 'musica_<nombre>' (si ya esta sonando, no la reinicia)."""
        if not self.activa or self.actual == nombre:
            return
        ruta = buscar_sonido("musica_" + nombre)
        if ruta is None:
            print(f"AVISO: no se encontro musica_{nombre} en recursos/sonidos.")
            self.detener()
            return
        try:
            pygame.mixer.music.load(ruta)
            pygame.mixer.music.set_volume(0 if self.silenciada else VOLUMEN)
            pygame.mixer.music.play(-1)      # -1 = se repite sin parar
            self.actual = nombre
        except pygame.error as error:
            print("AVISO: no se pudo reproducir la musica:", error)

    def detener(self, desvanecer_ms=0):
        if not self.activa:
            return
        if desvanecer_ms:
            pygame.mixer.music.fadeout(desvanecer_ms)
        else:
            pygame.mixer.music.stop()
        self.actual = None

    def bajar(self):
        """Baja el volumen un rato (por ejemplo en el cartel 'Nivel completo')."""
        if self.activa and not self.silenciada:
            pygame.mixer.music.set_volume(VOLUMEN_BAJO)

    def subir(self):
        if self.activa and not self.silenciada:
            pygame.mixer.music.set_volume(VOLUMEN)

    def alternar_silencio(self):
        """Tecla M: silencia o activa la musica."""
        self.silenciada = not self.silenciada
        if self.activa:
            pygame.mixer.music.set_volume(0 if self.silenciada else VOLUMEN)
