"""Todos los textos de la historia. Edita aqui lo que quieras cambiar.

Cada pagina es un diccionario:
    "titulo"  texto dorado de arriba del cuadro (puede ir vacio)
    "texto"   lo que se va escribiendo letra por letra (\\n = salto de linea)
    "escena"  que dibujo va de fondo (ver pantallas.py): entrada, caida, templo,
              rey, reglas, luz, temblor, pasadizo, amanecer, ruinas, fin
    "rey"     solo para escena "rey": naranja, rojo o azul
"""

# Los tres reyes del templo (los ojos de las ventanas del fondo)
REYES = {
    "naranja": {"nombre": "ZAHAR", "titulo": "Rey del Vértigo", "color": (255, 170, 60)},
    "rojo":    {"nombre": "KORVATH", "titulo": "Rey del Espejo", "color": (255, 80, 70)},
    "azul":    {"nombre": "NIREL", "titulo": "Rey del Letargo", "color": (90, 170, 255)},
}

INTRO = [
    {
        "escena": "entrada",
        "titulo": "Años de búsqueda",
        "texto": "Durante años, un arqueólogo siguió el rastro de una civilización que el mundo "
                 "había olvidado. Mapas rotos, leyendas susurradas... y por fin, entre las raíces "
                 "de la selva, encontró lo que nadie había visto en mil años: la entrada de un templo.",
    },
    {
        "escena": "caida",
        "titulo": "Un paso en falso",
        "texto": "El suelo antiguo cedió bajo sus botas. Cayó, y cayó, por un pozo sin fondo "
                 "hasta el corazón del templo. Cuando abrió los ojos, la luz del día era solo "
                 "un puntito verde, muy, muy arriba.",
    },
    {
        "escena": "templo",
        "titulo": "No está vacío",
        "texto": "Las paredes respiraban. Desde las ventanas de piedra, algo lo observaba. "
                 "Aquel templo no era una ruina: era un reino, y tenía tres dueños que "
                 "llevaban siglos esperando una visita.",
    },
    {
        "escena": "rey", "rey": "naranja",
        "titulo": "ZAHAR, Rey del Vértigo",
        "texto": "Sus ojos naranjas hacen girar el mundo entero. Cuando te mira, el suelo "
                 "se convierte en techo y ya no sabes dónde está arriba.",
    },
    {
        "escena": "rey", "rey": "rojo",
        "titulo": "KORVATH, Rey del Espejo",
        "texto": "Sus ojos rojos te roban el camino. Lo que era izquierda pasa a ser derecha, "
                 "y tus propios pies empiezan a desobedecerte.",
    },
    {
        "escena": "rey", "rey": "azul",
        "titulo": "NIREL, Rey del Letargo",
        "texto": "Sus ojos azules te hunden en un sueño pesado. Cada paso cuesta el doble, "
                 "y el templo se aprovecha de cada segundo que pierdes.",
    },
    {
        "escena": "reglas",
        "titulo": "Las salas del templo",
        "texto": "Para salir hay que cruzar diez salas. En cada una hay llaves que abren la "
                 "bandera de salida. Guardianes, murciélagos y sombras vigilan el camino, y "
                 "pinchos y lava esperan a los distraídos.",
    },
    {
        "escena": "luz",
        "titulo": "Una sola salida",
        "texto": "Diez salas. Tres reyes. Una oportunidad.\n"
                 "Hacia arriba, hacia esa luz lejana, está la única salida.\n"
                 "El arqueólogo respiró hondo y empezó a trepar.",
    },
]

FINAL = [
    {
        "escena": "temblor",
        "titulo": "La última bandera",
        "texto": "La bandera de la Cámara Final brilló, y todo el templo tembló. Las piedras "
                 "se abrieron. Los tres reyes rugieron a la vez, furiosos, pero sus ojos "
                 "ya no podían detenerlo.",
    },
    {
        "escena": "pasadizo",
        "titulo": "Corre",
        "texto": "Un pasadizo se abrió ante él, y al fondo, por primera vez en días, "
                 "brillaba algo que no era fuego ni ojos: luz del día de verdad. "
                 "El arqueólogo corrió sin mirar atrás.",
    },
    {
        "escena": "amanecer",
        "titulo": "La luz del día",
        "texto": "Salió tropezando entre las raíces y la selva lo recibió con el sol de la mañana. "
                 "Respiró aire limpio. Escuchó pájaros. Estaba vivo. Había escapado.",
    },
    {
        "escena": "ruinas",
        "titulo": "Lo que quedó atrás",
        "texto": "Detrás de él, la entrada del templo se cerró para siempre y tres pares de "
                 "ojos se apagaron en la oscuridad. Quizás algún día alguien vuelva a buscarlos... "
                 "pero ese día no será hoy.",
    },
    {
        "escena": "fin",
        "titulo": "",
        "texto": "",
    },
]

# Pantalla de "como jugar"
CONTROLES = [
    ("IZQUIERDA / DERECHA  o  A / D", "Caminar"),
    ("ARRIBA  o  W  o  ESPACIO", "Saltar"),
    ("R", "Reiniciar la sala"),
    ("M", "Silenciar o activar la música"),
    ("F4", "Pantalla completa"),
    ("ESC", "Volver al menú"),
]

OBJETIVO = ("Recoge todas las llaves de cada sala para abrir la bandera y llegar a ella. "
            "Cuidado con los ojos de las ventanas: cada rey cambia las reglas.")
