from .player_manager import * 
from .unit import *
from .building import *
from .map2_5DFusion import *
import pygame
from models.game_clock import GameClock
import random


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
    
class EventManager:
    def __init__(self):
        self.global_events = []

    def add_event(self, event):
        """Ajoute un événement à la liste globale."""
        self.global_events.append(event)

    def handle_global_events(self):
        for event in list(self.global_events):  # Iterate over a copy
            if event.is_complete():
                self.process_event(event)
                self.global_events.remove(event)

    
    def create_unit(self,event):
        """Crée une unité pour un joueur."""
        player = PlayerManager.get_player(event.player_id)
        carte = event.data.get("map")  # Récupérer la carte depuis les données de l'événement
        unit_type = event.data.get("unit_type")
        print(f"Creating unit {unit_type} for player {player.id}")
        match unit_type:
            case "Villager":
                for building in player.buildings:
                    if isinstance(building,Town_Center):
                        if building.is_busy == False:
                            building.is_busy = True
                            new_unit = building.spawn_villager(player,carte)
                            if new_unit != None:
                                player.units.append(new_unit)
                                print(f"Villager created for player {player.id}")
                                
                            building.is_busy = False
            case "Swordman":
                for building in player.buildings:
                    if isinstance(building, Barrack):
                        if building.is_busy == False:
                            building.is_busy = True
                            new_unit = building.spawn_swordman(player , carte)
                            if new_unit != None:
                                player.units.append(new_unit)
                                print(f"Swordman created for player {player.id}")
                            building.is_busy = False
            case "Horseman":
                for building in player.buildings:
                    if isinstance(building, Stable):
                        if building.is_busy == False:
                            building.is_busy = True
                            new_unit = building.spawn_horseman(player , carte)
                            if new_unit != None:
                                player.units.append(new_unit)
                                print(f"Horseman created for player {player.id}")
                            building.is_busy = False
            case "Archer":
                for building in player.buildings:
                    if isinstance(building, Archery_range):
                        if building.is_busy == False:
                            building.is_busy = True
                            new_unit = building.spawn_archer(player, carte)
                            if new_unit != None:
                                player.units.append(new_unit)
                                print(f"An Archer created for player {player.id}")
                            building.is_busy = False
            case _:
                print(f"please choose a valid unit_type during create evenement")
        for event in player.events:
            if event == unit_type:
                player.events.remove(unit_type)
        Map.place_unit_on_map(new_unit, carte)



        
    def build_building(self, position: Position, event: Event):
        """
        Permet à un villageois de construire un bâtiment à une position donnée.
        
        :param position: Position où construire le bâtiment.
        :param event: Informations concernant l'événement (ex. type de bâtiment).
        """
        player = PlayerManager.get_player(event.player_id)
        carte = event.data.get("map")
        structure_type = event.data.get("Building_type")
        
        # Trouver un villageois proche de la position donnée
        villager = random.choice(player.search_unit_near(position, unit_type="Villager"))
        
        if villager:
            villager.is_busy = True
            print(f"Villager {villager} is building {structure_type} at {position.x}, {position.y}.")
            
            match structure_type:
                case "B":
                    new_building = Barrack("B", player, position, False)
                case "S":
                    new_building = Stable("S", player, position,False)
                case "TC":
                    new_building = Town_Center("TC", player, position,False)
                case "H":
                    new_building = House("H", player, position,False)
                case "C":
                    new_building = Camp("C", player, position,False)
                case "F":
                    new_building = Farm("F", player, position,False,contains=[300,0,0])
                case "K":
                    new_building = Keep("K", player, position,False)
                case "Ar":
                    new_building = Archery_range("Ar", player, position,False)
                case _:
                    print(f"Unknown building type: {structure_type}")
                    return
            
            # Ajouter le bâtiment au joueur et à la carte
            player.buildings.append(new_building)
            for event in player.events:
                if event == structure_type:
                    player.events.remove(structure_type)
            Map.place_building_on_map(new_building, carte)
            
            villager.is_busy = False
            print(f"{structure_type} built successfully at {position.x}, {position.y} for player {player.id}")
        else:
            print(f"No villager found near position {position} for building.")
        

                
    def process_event(self, event):
        """
        Traite un événement personnalisé ou Pygame.
        """
        if isinstance(event, Event):  # Si c'est un événement personnalisé
            if event.event_type == "CREATE_UNIT":
                self.create_unit(event)
            elif event.event_type == "BUILD_BUILDING":
                self.build_building(event.data.get("position"), event)
        elif isinstance(event, pygame.event.Event):  # Si c'est un événement Pygame
            if event.type == pygame.USEREVENT:
                event_type = event.dict.get("event_type")
                if event_type == "CREATE_UNIT":
                    self.create_unit(event)
                elif event_type == "BUILD_BUILDING":
                    self.build_building(event.dict.get("position"), event)
        else:
            print(f"[ERROR] Unknown event type: {type(event)}")

    @staticmethod
    # Fonction pour planifier un événement
    def schedule_event(self, event):
        """
        Planifie un événement à déclencher après un certain délai (en secondes).
        """
        if not hasattr(event, 'event_type'):
            raise TypeError("Invalid event object passed to schedule_event.")

        # Generate a custom pygame event
        custom_event = pygame.event.Event(pygame.USEREVENT, {
            "player_id": event.player_id,
            "event_type": event.event_type,
            "data": event.data
        })

        # Use pygame.time.set_timer to schedule the event
        self.global_events.append(event)
        pygame.time.set_timer(pygame.USEREVENT, int(event.duration * 100))  # duration is in milliseconds
        pygame.fastevent.post(custom_event)
