import pygame
import sys, csv
from palas import Pala
from pelotas import Pelota
from funciones import *

# Inicializar Pygame
pygame.init()

# Definir Colores (RGB)
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)

#  configuracion de pantalla
ANCHO = 800
ALTO = 600
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Ping Pong")

# Estados de Juego
ESTADO_MENU = 0
ESTADO_JUGANDO = 1
ESTADO_RANKING = 2

# Estado inicial del juego
estado_juego = ESTADO_MENU

# Fuente para el menú
FUENTE_MENU = pygame.font.Font(None, 60)

#Límite de Goles
PUNTUACION_MAXIMA = 10 # El partido termina cuando un jugador llega a 10

# Variables de Puntuación
puntuacion_a = 0
puntuacion_b = 0

# Configurar Fuente para texto
FUENTE = pygame.font.Font(None, 74) 

NOMBRE_ARCHIVO_RANKING = 'ranking.csv' # Nombre del archivo
MAX_RANKING = 5
RANKING = []

# 4. Control de Velocidad/FPS
RELOJ = pygame.time.Clock()
FPS = 60

#Velocidad Inicial de Referencia
VELOCIDAD_INICIAL_X = 3 
VELOCIDAD_INICIAL_Y = 3

def cargar_ranking():
    #Lee los datos del ranking desde el archivo CSV
    RANKING = [] 
    
    try:
        with open("highscores.csv", "r", newline='') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) == 2:
                    RANKING.append([row[0], int(row[1])])      # Lamba me permite ordenar la lista de acuerdo al indice indicado
                                                                # reverse = True me permite invertir el ordenamiento
        
    except FileNotFoundError: 
        # Si el archivo no existe, no hacemos nada. 
        pass 

    return RANKING

def guardar_ranking(ranking_actual):
    #Guarda los datos del ranking en el archivo CSV
    with open(NOMBRE_ARCHIVO_RANKING, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerows(ranking_actual)

def actualizar_ranking(ganador, puntos_ganador):
    
    # 1. Cargar el ranking existente
    ranking_actual = cargar_ranking()
    
    # 2. Preguntar por el nombre del ganador (en la consola del sistema)
    nombre = input(f"¡{ganador} ganó con {puntos_ganador} puntos! Ingresa tu nombre: ")
    if not nombre:
        nombre = ganador

    # 3. Añadir la nueva entrada
    ranking_actual.append((nombre, puntos_ganador))
    
    # 4. Ordenar por puntuación (descendente)
    ranking_actual.sort(key=lambda x: x[1], reverse=True)# Lamba me permite ordenar la lista de acuerdo al indice indicado
                                                         # # reverse = True me permite invertir el ordenamiento
    # 5. Limitar el ranking al Top 5
    ranking_actual[:] = ranking_actual[:MAX_RANKING]
    
    # 6. Guardar la nueva lista
    guardar_ranking(ranking_actual)
    
    return ranking_actual # Devuelve la lista actualizada para dibujarla

# Crear las palas y la pelota
ANCHO_PALA = 10
ALTO_PALA = 100
RADIO_PELOTA = 10

pala_a = Pala(BLANCO, ANCHO_PALA, ALTO_PALA, 50, ALTO // 2 - ALTO_PALA // 2, ALTO)
pala_b = Pala(BLANCO, ANCHO_PALA, ALTO_PALA, ANCHO - 60, ALTO // 2 - ALTO_PALA // 2, ALTO)
pelota = Pelota(BLANCO, RADIO_PELOTA, ANCHO, ALTO)

#Función de Reinicio de Partido
def reiniciar_partido(pelota, pala_a, pala_b):
    # 1. Resetear el marcador 
    puntuacion_a = 0
    puntuacion_b = 0
    
    # 2. Resetear la pelota 
    pelota.x = ANCHO // 2
    pelota.y = ALTO // 2
    pelota.vel_x = VELOCIDAD_INICIAL_X * -1 
    pelota.vel_y = VELOCIDAD_INICIAL_Y
    
    # 3. Centrar palas (Modificando los atributos del objeto)
    pala_a.y = ALTO // 2 - ALTO_PALA // 2
    pala_b.y = ALTO // 2 - ALTO_PALA // 2

    # Devolvemos los nuevos valores de las puntuaciones
    return puntuacion_a, puntuacion_b

puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)

opciones_menu = [
    ("COMENZAR JUEGO", ESTADO_JUGANDO),
    ("RANKING TOP 5", ESTADO_RANKING),
    ("SALIR", -1) 
]

def dibujar_menu(superficie, opciones_menu):
    titulo = FUENTE.render("PONG PYTHON", 1, BLANCO)
    superficie.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 80))
    Y_INICIO = 250               # Posición Y del primer botón
    ESPACIO_ENTRE_BOTONES = 100  # Espacio vertical entre botones

    rectangulos = []

    for indice, (texto, estado_destino) in enumerate(opciones_menu):
        
        y_pos = Y_INICIO + (indice * ESPACIO_ENTRE_BOTONES)
        
        # Renderizar, obtener Rect y dibujar
        render = FUENTE_MENU.render(texto, 1, BLANCO)
        rect = render.get_rect(center=(ANCHO // 2, y_pos))
        superficie.blit(render, rect)
        
        # Guardar el rectángulo y su estado de destino
        rectangulos.append((rect, estado_destino))
        
    return rectangulos

rectangulos_menu = []
# Bucle principal
estado_juego = ESTADO_MENU
jugando = True
while jugando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            jugando = False

        if estado_juego == ESTADO_MENU and evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1: # Clic izquierdo
                mouse_pos = evento.pos
                
                for rect, estado_destino in rectangulos_menu:
                    if rect.collidepoint(mouse_pos):
                        if estado_destino == -1:
                            jugando = False # Opción SALIR
                        else:
                            estado_juego = estado_destino
                            if estado_juego == ESTADO_JUGANDO:
                                # Reiniciar el juego si se comienza
                                puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)
                            if estado_juego == ESTADO_RANKING:
                                # Recargar el ranking para mostrar los últimos datos
                                ranking_ganadores = cargar_ranking()
                        break 
        
        # Lógica de las palas con teclas
        teclas = pygame.key.get_pressed()
        # Pala A (izquierda)
        if teclas[pygame.K_w]:
            pala_a.mover_arriba()
        if teclas[pygame.K_s]:
            pala_a.mover_abajo()
        # Pala B (derecha)
        if teclas[pygame.K_UP]:
            pala_b.mover_arriba()
        if teclas[pygame.K_DOWN]:
            pala_b.mover_abajo()

    # Actualiza la posición de la pelota
    pelota.update()
    
# Colisión con las palas
    if verificar_colision(pelota, pala_a):
        # La pelota viene de la derecha (vel_x < 0) y choca con la pala A (izquierda)
        if pelota.vel_x < 0:
            pelota.vel_x *= -1.05
            pelota.vel_y *= 1.05 
            # Ajusta la posición X para evitar que se pegue
            pelota.x = pala_a.x + pala_a.ancho + pelota.radio
        
    elif verificar_colision(pelota, pala_b):
        # La pelota viene de la izquierda (vel_x > 0) y choca con la pala B (derecha)
        if pelota.vel_x > 0:
            pelota.vel_x *= -1.05
            pelota.vel_y *= 1.05 
            # Ajusta la posición X para evitar que se pegue
            pelota.x = pala_b.x - pelota.radio
    
    # Punto anotado (la pelota sale por el lado izquierdo/derecho)
    if pelota.x + pelota.radio < 0:
        puntuacion_b += 1 # Suma el punto
        pelota.x = ANCHO // 2
        pelota.y = ALTO // 2
        pelota.vel_y = VELOCIDAD_INICIAL_Y
        pelota.vel_x = VELOCIDAD_INICIAL_X * -1

        # comprobacion del maximo
        if puntuacion_b >= PUNTUACION_MAXIMA:
            ranking_ganadores = actualizar_ranking("Jugador B", puntuacion_b)
            puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)

    elif pelota.x - pelota.radio > ANCHO:
        puntuacion_a += 1 # Suma el punto
        pelota.x = ANCHO // 2
        pelota.y = ALTO // 2
        pelota.vel_y = VELOCIDAD_INICIAL_Y
        pelota.vel_x = VELOCIDAD_INICIAL_X * -1

        # comprobacion del maximo
        if puntuacion_a >= PUNTUACION_MAXIMA:
            ranking_ganadores = actualizar_ranking("Jugador A", puntuacion_a)
            puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)

    
    # --- Dibujar en Pantalla ---
    PANTALLA.fill(NEGRO) # Rellena la pantalla de negro
    
    # Dibujar objetos manualmente
    pala_a.dibujar(PANTALLA)
    pala_b.dibujar(PANTALLA)
    pelota.dibujar(PANTALLA)

    texto_a = FUENTE.render(str(puntuacion_a), 1, BLANCO)
    PANTALLA.blit(texto_a, (ANCHO // 4, 10))

    texto_b = FUENTE.render(str(puntuacion_b), 1, BLANCO)
    PANTALLA.blit(texto_b, (ANCHO * 3 // 4, 10)) 

    # Actualizar la pantalla
    pygame.display.flip()
    
    # Controlar FPS
    RELOJ.tick(FPS)

# 5. Salir del juego
pygame.quit()
sys.exit()