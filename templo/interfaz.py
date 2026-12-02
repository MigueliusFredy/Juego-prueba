"""Todo lo que se ve fuera del nivel: la ventana, los textos, los corazones y llaves de arriba,
los carteles, la pantalla "Nivel completo" y la pantalla GAME OVER.

El nivel se dibuja en 'mundo' (800x600). Despues se gira y se pega en 'pantalla'
(un lienzo mas grande, para que al girar no se corte), se le ponen los textos encima
y por ultimo se escala a la ventana (ver 'presentar').
"""
import pygame
from .config import (
    ANCHO, ALTO, FPS, TITULO_VENTANA, LIENZO_ANCHO, LIENZO_ALTO, RESOLUCION_VENTANA,
    CORAZONES_POR_NIVEL,
)
from .recursos import cargar_imagen, apagar

FONDO = (23, 21, 29)


class Interfaz:
    def __init__(self):
        self.ventana = pygame.display.set_mode(RESOLUCION_VENTANA, pygame.RESIZABLE)
        pygame.display.set_caption(TITULO_VENTANA)
        self.pantalla_completa = False

        self.mundo = pygame.Surface((ANCHO, ALTO))                    # aqui se arma el nivel
        self.pantalla = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))   # nivel girado + textos

        self.fuente = pygame.font.SysFont("Arial", 20)
        self.fuente_grande = pygame.font.SysFont("Arial", 40, bold=True)
        self.fuente_mgs_titulo = pygame.font.SysFont("impact", 105)
        self.fuente_mgs_opciones = pygame.font.SysFont("arial", 22, bold=True)
        self.fuente_mgs_opciones.set_italic(True)

        # Capa oscura para cuando se gana el nivel
        self.velo = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO), pygame.SRCALPHA)
        self.velo.fill((0, 0, 0, 150))

        # Corazones (vida) y llaves del marcador. Los "vacios" son copias en gris.
        self.corazon = cargar_imagen("vida.png", (32, 32), (229, 72, 59))
        self.corazon_extra = cargar_imagen("corazon_extra.png", (32, 32), (240, 200, 76))
        llave = cargar_imagen("llave.png", (26, 26), (240, 200, 76))
        self.icono_llave = llave
        self.corazon_vacio = apagar(self.corazon)
        self.corazon_extra_vacio = apagar(self.corazon_extra)
        self.icono_llave_vacio = apagar(llave)

        # Cartel de abajo (muerte, llaves, avisos...)
        self.aviso_timer = 0
        self.aviso_texto = ""
        self.aviso_color = (255, 90, 70)

    # ------------------------------------------------------------- ventana
    def alternar_pantalla_completa(self):
        self.pantalla_completa = not self.pantalla_completa
        if self.pantalla_completa:
            self.ventana = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.ventana = pygame.display.set_mode(RESOLUCION_VENTANA, pygame.RESIZABLE)

    def presentar(self):
        """Escala el lienzo a la ventana (sin deformarlo) y lo muestra."""
        ancho_v, alto_v = self.ventana.get_size()
        escala = min(ancho_v / LIENZO_ANCHO, alto_v / LIENZO_ALTO)
        nuevo = (int(LIENZO_ANCHO * escala), int(LIENZO_ALTO * escala))
        imagen = pygame.transform.scale(self.pantalla, nuevo)
        self.ventana.fill((0, 0, 0))
        self.ventana.blit(imagen, ((ancho_v - nuevo[0]) // 2, (alto_v - nuevo[1]) // 2))
        pygame.display.flip()

    # -------------------------------------------------------------- avisos
    def mostrar_aviso(self, texto, color=(255, 90, 70), cuadros=60):
        """Muestra un cartel abajo en la pantalla durante unos cuadros."""
        self.aviso_texto = texto
        self.aviso_color = color
        self.aviso_timer = cuadros

    def ocultar_aviso(self):
        self.aviso_timer = 0

    def actualizar(self):
        if self.aviso_timer > 0:
            self.aviso_timer -= 1

    # -------------------------------------------------------------- dibujar
    def dibujar_marcadores(self, jugador, escenario):
        """Corazones (centro) y llaves (derecha) sobre la pantalla ya girada."""
        # Corazones: llenos hasta los que tienes; los huecos vacios se ven en gris.
        # Los que pasan de CORAZONES_POR_NIVEL son los extra y se ven dorados.
        ancho_corazon = 32
        espacio = 8
        huecos = jugador.corazones_tope
        ancho_total = huecos * ancho_corazon + (huecos - 1) * espacio
        inicio_x = (LIENZO_ANCHO - ancho_total) // 2

        for i in range(huecos):
            es_extra = i >= CORAZONES_POR_NIVEL
            if i < jugador.corazones:
                imagen = self.corazon_extra if es_extra else self.corazon
            else:
                imagen = self.corazon_extra_vacio if es_extra else self.corazon_vacio
            self.pantalla.blit(imagen, (inicio_x + i * (ancho_corazon + espacio), 15))

        # Llaves: un icono por llave; brillante si ya la tienes, gris si falta.
        necesarias = escenario.llaves_necesarias
        if necesarias > 0:
            ancho_icono = 30
            x0 = LIENZO_ANCHO - 14 - necesarias * ancho_icono
            for i in range(necesarias):
                icono = self.icono_llave if i < escenario.llaves_recogidas else self.icono_llave_vacio
                self.pantalla.blit(icono, (x0 + i * ancho_icono, 16))
            if escenario.bandera_abierta():
                texto = self.fuente.render("Bandera abierta", True, (255, 214, 90))
                self.pantalla.blit(texto, texto.get_rect(topright=(LIENZO_ANCHO - 14, 46)))

    def dibujar(self, juego):
        """Arma el cuadro completo: nivel girado + textos, y lo muestra."""
        pantalla = self.pantalla
        centro_x = LIENZO_ANCHO // 2

        girado = pygame.transform.rotate(self.mundo, juego.angulo) if juego.angulo else self.mundo
        pantalla.fill(FONDO)
        pantalla.blit(girado, girado.get_rect(center=(centro_x, LIENZO_ALTO // 2)))

        texto_controles = "INVERTIDOS" if juego.controles_invertidos else "normales"
        texto = f"Nivel {juego.nivel_actual + 1}   Controles: {texto_controles}"
        pantalla.blit(self.fuente.render(texto, True, (255, 255, 255)), (12, 10))

        self.dibujar_marcadores(juego.jugador, juego.escenario)

        texto_jefe = juego.jefes.texto_aviso()
        if texto_jefe:
            t = self.fuente.render(texto_jefe, True, (255, 255, 255))
            pantalla.blit(t, t.get_rect(center=(centro_x, 45)))

        if self.aviso_timer > 0:
            cartel = self.fuente_grande.render(self.aviso_texto, True, self.aviso_color)
            pantalla.blit(cartel, cartel.get_rect(center=(centro_x, LIENZO_ALTO - 45)))

        if juego.esperando_continuar:
            pantalla.blit(self.velo, (0, 0))
            cartel = self.fuente_grande.render("Nivel completo", True, (255, 255, 255))
            pantalla.blit(cartel, cartel.get_rect(center=(centro_x, LIENZO_ALTO // 2 - 30)))
            if (pygame.time.get_ticks() // 500) % 2 == 0:
                indicacion = self.fuente.render("Presiona ENTER para continuar", True, (255, 255, 255))
                pantalla.blit(indicacion, indicacion.get_rect(center=(centro_x, LIENZO_ALTO // 2 + 25)))

        self.presentar()

    # ------------------------------------------------------------ game over
    def pantalla_game_over(self, sonidos, reloj):
        """Pantalla estilo Metal Gear Solid con opciones CONTINUE / EXIT.
        Solo sale si USAR_GAME_OVER = True en config.py.
        Devuelve True si el jugador eligio CONTINUE, False si eligio EXIT o cerro la ventana."""
        sonidos["sideral_risa"].reproducir()

        opcion = 0                 # 0 = CONTINUE, 1 = EXIT
        elegido = None             # None, o el sonido que esta sonando antes de salir de la pantalla
        cx, cy = LIENZO_ANCHO // 2, LIENZO_ALTO // 2 - 20
        cian, cian_oscuro = (0, 225, 255), (0, 100, 120)
        pantalla = self.pantalla

        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return False
                if evento.type == pygame.KEYDOWN and elegido is None:
                    if evento.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
                        opcion = 1 - opcion
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if pygame.mixer.get_init():
                            pygame.mixer.stop()
                        elegido = sonidos["volver_intentar" if opcion == 0 else "quit"]
                        elegido.reproducir()

            # Cuando termina el sonido de la opcion elegida, se sale
            if elegido is not None and not elegido.sonando():
                return opcion == 0

            pantalla.fill((0, 0, 0))
            titulo = self.fuente_mgs_titulo.render("GAME  OVER", True, cian)
            rect = titulo.get_rect(center=(cx, cy))
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    if dx or dy:
                        pantalla.blit(titulo, (rect.x + dx, rect.y + dy))
            pantalla.blit(self.fuente_mgs_titulo.render("GAME  OVER", True, (0, 0, 0)), rect)

            barra = pygame.Rect(cx - 255, cy + 52, 510, 28)
            pygame.draw.rect(pantalla, cian_oscuro, barra, width=2)

            parpadea = (pygame.time.get_ticks() // 120) % 2 == 0
            colores = [cian if opcion == i else cian_oscuro for i in (0, 1)]
            if elegido is not None and parpadea:
                colores[opcion] = (0, 0, 0)

            continuar = self.fuente_mgs_opciones.render("CONTINUE", True, colores[0])
            salir = self.fuente_mgs_opciones.render("E   X   I   T", True, colores[1])
            pantalla.blit(continuar, continuar.get_rect(center=(cx - 125, barra.centery)))
            pantalla.blit(salir, salir.get_rect(center=(cx + 135, barra.centery)))

            self.presentar()
            reloj.tick(FPS)
