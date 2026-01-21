import pygame
from models.game_clock import GameClock

class Event:
    def __init__(self, player_id, event_type, duration, data=None):
        """
        Crée un nouvel événement.
        :param player_id: ID du joueur ayant déclenché l'événement.
        :param event_type: Type d'événement (ex: "CREATE_UNIT", "BUILD_STRUCTURE").
        :param duration: Durée nécessaire pour exécuter l'événement (en secondes).
        :param data: Données supplémentaires liées à l'événement (optionnel).
        """
        self.player_id = player_id
        self.event_type = event_type
        self.duration = duration
        self.start_time = pygame.time.get_ticks()  # Horodatage du début de l'événement
        self.data = data  # Données supplémentaires (ex: type d'unité, position, etc.)
    
    def is_complete(self):
        """Vérifie si l'événement est terminé."""
        elapsed_time = (pygame.time.get_ticks() - self.start_time) / 1000  # En secondes
        return elapsed_time >= self.duration
