import time
import pygame
# Classe GameClock pour gérer le chronomètre global
class GameClock:
    def __init__(self):
        self.start_time = pygame.time.get_ticks()
        self.last_update = 0

    def get_time(self):
        """
        Retourne le temps écoulé en secondes depuis le début du jeu.
        """
        current_time = pygame.time.get_ticks()
        return (current_time - self.start_time) // 1000  # Convertir millisecondes en secondes

    def time_since_last_update(self):
        """
        Retourne le temps écoulé depuis la dernière mise à jour.
        """
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.last_update
        self.last_update = current_time
        return elapsed
    