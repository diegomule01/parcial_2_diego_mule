import pygame
#aca defino el comportamiento y cualidades de las palas

class Pala:
    def __init__(self, color, ancho, alto, x, y, alto_pantalla):
        # inicializacion de las palas
        self.color = color
        self.ancho = ancho
        self.alto = alto
        self.x = x
        self.y = y
        self.alto_pantalla = alto_pantalla # Guardamos el alto de la pantalla
        self.velocidad = 15

    def mover_arriba(self):
        if self.y > 0:
            self.y -= self.velocidad

    def mover_abajo(self):
        # Usa self.alto_pantalla para el límite
        if self.y < self.alto_pantalla - self.alto: 
            self.y += self.velocidad

    def dibujar(self, superficie):
        pygame.draw.rect(superficie, self.color, (self.x, self.y, self.ancho, self.alto))