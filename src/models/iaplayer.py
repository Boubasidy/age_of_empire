from typing import List, Optional
from .unit import *
from .building import *
from .position import *
from models.map2_5DFusion import * 

from .event_manager import *

class IAPlayer:
    """
    Représente un joueur contrôlé par l'Intelligence Artificielle (IA).
    """
    def __init__(self, name: str,id,event_manager ,mother_map : Map,strategy: str = "default", resources: List = [100,0,0], population=10):

        """
        Initialise un joueur IA.

        :param name: Nom du joueur IA.
        :param strategy: Stratégie employée par l'IA ("default", "aggressive", "defensive").
        :param resources: Ressources initiales du joueur (par défaut vide).
        """
        self.name = name
        self.id = id
        self.strategy = strategy
        self.resources = resources if resources else [0,0,0]
        self.population = population
        self.population_limit = 200
        self.units = []  # Liste des unités contrôlées par l'IA.
        self.buildings = []  # Liste des bâtiments contrôlés par l'IA.
        self.mother_map = mother_map
        self.events = []  # Liste des événements en attente
        self.event_manager = event_manager
        self.last_unit_nbr = 0
        self.futur_resources = [50,200,50]

    def generate_event(self, event_type, duration, data=None):
        """Génère un événement et l'ajoute au gestionnaire global."""
        new_event = Event(self.id, event_type, duration, data)
        self.events.append(new_event)
        self.event_manager.add_event(new_event)  # Utilisation du gestionnaire global

    def add_event(self, event):
        """Ajoute un événement à la liste des événements du joueur."""
        self.events.append(event)

    def remove_completed_events(self):
        """Supprime les événements terminés de la liste."""
        self.events = [event for event in self.events if not event.is_complete()]

    def add_unit(self, unit):
        """
        Ajoute une unité à la liste des unités contrôlées par l'IA.

        :param unit: Une instance de classe représentant une unité.
        """
        self.units.append(unit)

    def add_building(self, building):
        """
        Ajoute un bâtiment à la liste des bâtiments contrôlés par l'IA.

        :param building: Une instance de classe représentant un bâtiment.
        """
        self.buildings.append(building)

    def collect_resources(self):
        """
        Collecte des ressources automatiquement en fonction des bâtiments et unités.
        """
        for building in self.buildings:
            if hasattr(building, "produce_resources"):
                resources = building.produce_resources()
                for resource, amount in resources.items():
                    self.resources[resource] = self.resources.get(resource, 0) + amount

    def get_town_centers(self,):
        town_centers = []
        for elem in self.buildings:
            if isinstance(elem, Town_Center):
                town_centers.append(elem)
        return town_centers

    def get_camps(self,):
        camps = []
        for elem in self.buildings:
            if isinstance(elem, Camp):
                camps.append(elem)
        return camps


    def make_decision(self, game_state):
        """
        Prend une décision en fonction de la stratégie et de l'état du jeu.

        :param game_state: L'état actuel du jeu (une structure ou un objet représentant la carte et les ennemis).
        """
        if self.strategy == "default":
            self._default_strategy(game_state)
        elif self.strategy == "aggressive":
            self._aggressive_strategy(game_state)
        elif self.strategy == "defensive":
            self._defensive_strategy(game_state)
        else:
            raise ValueError(f"Stratégie inconnue : {self.strategy}")

    def _default_strategy(self, game_state):
        """
        Stratégie par défaut : équilibre entre attaque et défense.

        :param game_state: L'état actuel du jeu.
        """
        print(f"{self.name} exécute la stratégie par défaut.")
        self.collect_resources()
        self.create_unit_event()

    def _aggressive_strategy(self, game_state):
        """
        Stratégie agressive : focus sur l'entraînement d'unités pour attaquer.

        :param game_state: L'état actuel du jeu.
        """
        print(f"{self.name} exécute une stratégie agressive.")
        self.collect_resources()
        self.create_unit_event()
        self._attack(game_state)

    def _defensive_strategy(self, game_state):
        """
        Stratégie défensive : focus sur la protection des bâtiments et l'économie.

        :param game_state: L'état actuel du jeu.
        """
        print(f"{self.name} exécute une stratégie défensive.")
        self.collect_resources()
        self._build_defenses()

    def _train_units(self, unit_type: str, count: int = 1):

        """
        Entraîne un ou plusieurs types d'unités en fonction des ressources disponibles et des besoins.

        :param unit_type: Le type d'unité à entraîner ("Soldier", "Archer", "Villager", etc.).
        :param count: Le nombre d'unités à entraîner (par défaut 1).
        """
        # Coûts des unités (Food, Wood, Gold)
        unit_costs = {
            "Swordman": [60, 0, 20],
            "Archer": [50, 0, 30],
            "Villager": [50, 0, 0]
        }

        # Vérification de l'existence de l'unité dans les coûts
        if unit_type not in unit_costs:
            print(f"[ERREUR] Type d'unité inconnu : {unit_type}")
            return False

        cost = unit_costs[unit_type]
        units_to_train = min(count, self.population_limit - self.population)  # Calculer les unités possibles
        if units_to_train <= 0:
            print(f"[INFO] Limite de population atteinte, impossible de former des {unit_type}.")
            return False

        # Vérifier si les ressources sont suffisantes
        total_cost = [cost[i] * units_to_train for i in range(3)]
        if any(self.resources[i] < total_cost[i] for i in range(3)):
            
            return False

        # Former les unités
        for _ in range(units_to_train):
            # Vérifier à chaque formation si les ressources sont encore suffisantes
            if all(self.resources[i] >= cost[i] for i in range(3)):
                # Déduire les coûts
                for i in range(3):
                    self.resources[i] -= cost[i]

                # Ajouter l'unité
                if unit_type == "Swordman":
                    self.add_unit(Swordman(self.mother_map,self.id, Position(0, 0 )))
                elif unit_type == "Archer":
                    self.add_unit(Archer(self.mother_map,self.id, Position(0, 0)))
                elif unit_type == "Villager":
                    self.add_unit(Villager(self.mother_map,self.id, Position(0, 0)))

                self.population += 1
                print(f"[INFO] {unit_type} formé avec succès. Population actuelle : {self.population}/{self.population_limit}")
            else:
                print("[INFO] Ressources insuffisantes pour continuer la formation.")
                break

        return True
    
    def has_essential_buildings(self):
        """
        Vérifie si l'IA a tous les bâtiments essentiels dans un ordre prioritaire.
        Retourne True si tous les bâtiments essentiels sont construits.
        Sinon, lance la construction du prochain bâtiment manquant.
        """
        # Liste des bâtiments essentiels dans l'ordre de priorité
        essential_buildings = [
            ("Barrack", Barrack),
            ("Stable", Stable),
            ("Archery_range", Archery_range),
            ("House", House),
            ("Keep", Keep)
        ]

        # Identifier les bâtiments déjà construits
        built_buildings = {type(building).__name__: building for building in self.buildings}

        # Parcourir la liste des bâtiments essentiels dans l'ordre
        for building_name, building_class in essential_buildings:
            if building_name not in built_buildings:
                # Vérifie si une construction est déjà en cours pour ce type de bâtiment
                if building_name not in self.events:
                    print(f"[INFO] Construction de {building_name} en cours.")
                    self.build_essential_building(building_class)  # Lance la construction
                return False  # Si un bâtiment est manquant, retourne False

        # Si tous les bâtiments sont construits
        return True

    def _has_enough_farms(self, optimal_farms: int) -> bool:
        """
        Vérifie si le joueur a un nombre suffisant de fermes en fonction du nombre optimal donné.

        :param optimal_farms: Nombre optimal de fermes souhaitées.
        :return: True si le nombre de fermes est suffisant, False sinon.
        """
        # Obtenir la liste des fermes contrôlées par l'IA
        farms = [building for building in self.buildings if isinstance(building, Farm)]

        # Vérifier si le nombre de fermes est suffisant
        if len(farms) >= optimal_farms:
            print(f"[INFO] Nombre suffisant de fermes : {len(farms)} (Optimal : {optimal_farms})")
            return True
        else:
            print(f"[INFO] Nombre insuffisant de fermes : {len(farms)} (Optimal : {optimal_farms})")
            return False

    def _has_enough_camps(self) -> bool:
        """
        Vérifie si le joueur a un nombre suffisant de camps pour supporter les besoins en collecte.

        :return: True si le joueur a assez de camps, False sinon.
        """
        # Obtenir la liste des camps
        camps = [building for building in self.buildings if isinstance(building, Camp)]

        # Définir une règle pour le nombre minimal de camps en fonction des villageois
        villagers = len([unit for unit in self.units if isinstance(unit, Villager)])
        required_camps = max(1, villagers // 10)  # 1 camp pour 10 villageois, minimum 1 camp

        if len(camps) >= required_camps:
            print(f"[INFO] Nombre suffisant de camps : {len(camps)} (Requis : {required_camps})")
            return True
        else:
            print(f"[INFO] Pas assez de camps : {len(camps)} (Requis : {required_camps})")
            return False

    def _find_enemy_villagers(self) -> List[Unit]:
        """
        Trouve les villageois ennemis proches des unités de l'IA.

        :return: Liste des villageois ennemis triés par proximité.
        """
        enemy_villagers = []

        # Parcourir tous les joueurs sur la carte
        for player in self.mother_map:
            if player.id != self.id:  # Ignorer le joueur IA lui-même
                for unit in player.units:
                    if isinstance(unit, Villager) and unit.is_alive():
                        enemy_villagers.append(unit)

        # Trier les villageois ennemis par distance à partir du Town Center de l'IA
        if self.buildings:
            town_center = next((b for b in self.buildings if isinstance(b, Town_Center)), None)
            if town_center:
                enemy_villagers.sort(key=lambda villager: villager.position.dist(town_center.position))

        return enemy_villagers


    ########################@#search_unit_near################################
    def search_unit_near(self, position: Position, unit_type: str, nb=1):
        liste_units = []
        distance_min = float('inf') 
        for unit in self.units:
            if unit.type == unit_type:
                distance = position.dist(unit.position)
                if distance < distance_min:
                    distance_min = distance
                    liste_units.append(unit)
            if len(liste_units) >= nb:
                break
        return liste_units
    

    def _build_defenses(self):
        """
        Construire des défenses autour des bâtiments.
        """
        print(f"{self.name} construit des défenses.")


    
    """
    def _attack(self, game_state):
    
        Lance une attaque contre les villageois ennemis les plus proches.

        :param game_state: L'état actuel du jeu.
        
        enemy_unit = self._find_enemy_unit()
        if not enemy_unit:
            print("[INFO] Aucune unité ennemie à attaquer.")
            return

    #     soldiers = [unit for unit in self.units if isinstance(unit, Soldier)]
    #     for soldier in soldiers:
    #         target = enemy_unit.pop(0)  # Cible la 1ère unité ennemi
    #         soldier.destination = target.position
    #         print(f"[INFO] {soldier.type} attaque un villageois ennemi à {target.position}.")
    # """

    def __repr__(self):
        """
        Représentation textuelle de l'objet IAPlayer.
        """
        return f"IAPlayer(name={self.name}, strategy={self.strategy}, resources={self.resources})"

    def select_units_in_area(self, x_min: int, y_min: int, x_max: int, y_max: int) -> List[Unit]:
        """
        Sélectionne les unités dans une zone définie par les coordonnées minimales et maximales.
        """
        selected_units = []
        for unit in self.units:
            pos = unit.get_position()
            if x_min <= pos.x <= x_max and y_min <= pos.y <= y_max:
                selected_units.append(unit)
        return selected_units

    def search_units_near(self, position: Position, unit_type, nb):
        """
        Sélectionne les unités d'un type donné proches d'une position donnée.
        
        Parameters:
        - position (Position): La position de référence.
        - unit_type (type): Le type d'unité à sélectionner (ex: Villager, Soldier).
        - nb (int): Le nombre d'unités à sélectionner.
        
        Returns:
        - selected_units (list): Liste des unités proches triées par distance, limitées à `nb` unités.
        """
        selected_units = []

        # Parcours de toutes les unités
        for unit in self.units:
            if isinstance(unit, unit_type):
                # Calcul de la distance à la position donnée
                distance = ((unit.position.x - position.x) ** 2 + (unit.position.y - position.y) ** 2) ** 0.5
                selected_units.append((unit, distance))

        # Trier les unités par distance (du plus proche au plus éloigné)
        selected_units.sort(key=lambda x: x[1])

        # Ne garder que les `nb` premières unités
        selected_units = selected_units[:nb]

        # Retourner uniquement les unités (sans la distance)
        return [unit for unit, _ in selected_units]


    def add_unit(self, unit):
        self.units.append(unit)

    def find_valid_position_nearby(self, reference_position, radius):
        for x_offset in range(-radius, radius + 1):
            for y_offset in range(-radius, radius + 1):
                candidate = Position(reference_position.x + x_offset, reference_position.y + y_offset)
                if self.mother_map.is_valid_position(candidate):
                    return candidate
        return None


    def move_unit_to(self, unit, target_x, target_y):
        """
        Déplace une unité vers une destination cible en fonction de sa vitesse et de la carte.
        """
        start_x, start_y = unit.get_position().x, unit.get_position().y
        path = self.find_path(start_x, start_y, target_x, target_y, unit.mother_map)
        if not path:
            print(f"Aucun chemin valide trouvé pour {unit.unit_type}.")
            return

        for step_x, step_y in path:
            unit.move(step_x, step_y)

    def find_path(self, start_x, start_y, target_x, target_y, map):
        """
        Trouve un chemin vers la destination en respectant la vitesse de l'unité.
        Pour simplifier, ce sera un déplacement horizontal/vertical de base.
        """
        path = []
        x, y = start_x, start_y
        while x != target_x or y != target_y:
            if x < target_x:
                x += 1
            elif x > target_x:
                x -= 1
            elif y < target_y:
                y += 1
            elif y > target_y:
                y -= 1
            
            # Vérifie si la tuile est traversable
            tile = map.get_tile(x, y)
           
            if tile and tile.is_traversable:
                path.append((x, y))
            else:
                print(f"Tuile impraticable à ({x}, {y}), arrêt du mouvement.")
                return []
        return path
    
    #is_possible_to_build_here 
    def is_possible_to_build_here(self, position, building):
        x, y = position.x, position.y  # Extraction des coordonnées
        width, height = building.size  # Taille du bâtiment (largeur et hauteur)
    # Vérification des limites de la carte
        if x < 0 or y < 0 or x + width > self.width or y + height > self.height:
            print(f"Impossible de construire : hors des limites ({x}, {y}).")
            return False
    # Vérification des tuiles occupées ou non constructibles
        for i in range(y, y + height):
                for j in range(x, x + width):
            # Vérification des limites pour éviter un index hors de la grille
                    if i < 0 or j < 0 or i >= self.height or j >= self.width:
                        print(f"Impossible de construire : hors des limites ({i}, {j}).")
                        return False
                    tile = self.grid[i][j]
            # Vérifier si la tuile est praticable (terrain constructible uniquement)
                    if not isinstance(tile, Plain):  # Construction uniquement sur de la terre
                        print(f"Impossible de construire : la tuile ({i}, {j}) n'est pas de type 'terre'.")
                        return False
            # Vérifier si la tuile est déjà occupée
                    if tile.have_units() or tile.terrain_type.strip() not in ["", " "]:
                        print(f"Impossible de construire : la tuile ({i}, {j}) est occupée.")
                        return False
    # Vérifier les tuiles autour du bâtiment pour garantir un périmètre de sécurité
        for i in range(y - 1, y + height + 1):
            for j in range(x - 1, x + width + 1):
            # Éviter de vérifier à l'intérieur du bâtiment (on ne veut que le périmètre extérieur)
                if x <= j < x + width and y <= i < y + height:
                    continue
            # Vérification des limites pour éviter un index hors de la grille
                if 0 <= i < self.height and 0 <= j < self.width:
                    tile = self.grid[i][j]
                # Vérifier si une autre construction est trop proche
                    if tile.terrain_type.strip() not in ["", " "]:
                        print(f"Impossible de construire : la tuile adjacente ({i}, {j}) est trop proche d'un autre bâtiment.")
                        return False
    # Si toutes les conditions sont remplies
        return True

# Méthode pour ajuster la position si la position actuelle n'est pas valide
    def is_valid_build_position(self, building: Building, position: Position):
        while not self.is_possible_to_build_here(position, building):
            position.x += 1
            position.y += 1
        # Ajout pour éviter de dépasser les limites de la carte (éviter boucle infinie)
            if position.x >= self.width or position.y >= self.height:
                raise ValueError("Aucune position valide trouvée pour construire ce bâtiment.")

        return position
#evenement creation de building
    def build(self, mother_map, batiment: str, pos: Position, nb=1):
        new_building = None
        print(batiment)
        match batiment:
            case 'S':
                #calcul du constructin_time 
                temps = int((3*50)/(nb+2))//5
                if self.resources[1] >= 175:
                    self.resources[1] -= 175
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "S",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                    

            case 'Ar':
                temps = int((3*50)/(nb+2))//5
                if self.resources[1] >= 175:
                    self.resources[1] -= 175
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "Ar",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                    
            case 'H':
                temps = int((3*25)/(nb+2))//5
                if self.resources[1] >= 25:
                    self.resources[1] -= 25
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "H",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                   
            case 'C':
                temps = int((3*25)/(nb+2))//5
                if self.resources[1] >= 100:
                    self.resources[1] -= 100
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "C",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                    

            case 'K':
                temps = int((3*80)/(nb+2))//5
                if self.resources[1] >= 35:
                    self.resources[1] -= 35
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "K",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                    

            case 'B':
                #valider et ajuster la position pour construire
                temps = int((3*50)/(nb+2))//5
                if self.resources[1] >= 175:
                    self.resources[1] -= 175
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "B",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                  

            case 'TC':
                temps = int((3*150)/(nb+2))//5
                if self.resources[1] >= 350:
                    self.resources[1] -= 350
                    new_tc = Town_Center("TC", pos)
                    self.population += new_tc.population
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "TC",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                   
            case 'F':
                temps = int((3*10)/(nb+2))//5
                if self.resources[1] >= 60:
                    self.resources[1] -= 60
                    event = Event(self.id, "BUILD_BUILDING", duration=temps, data={
                        "player_id": self.id,
                        "map": mother_map,
                        "Building_type": "F",
                        "position": pos
                    })
                    EventManager.schedule_event(self.event_manager,event)
                    
            # Si aucun cas n'est vrai
            case _:
                print("Type de bâtiment invalide.")
                return False
            
            

#evenement de creation d'unites
    def create_unit_event(self,unit_type : str , mother_map):
        event = Event(self.id , "CREATE_UNIT" ,25 , data = {
                    "player_id":self.id,
                    "unit_type":unit_type,
                    "map":mother_map
                    })
        EventManager.schedule_event(self.event_manager,event)
            


    def get_town_center(self):
        for b in self.buildings :
            if isinstance(b, Town_Center):
                return b.position
        return False
        
    # Fonction pour obtenir les positions adjacentes autour du Town Center
    def find_valid_build_position(self, town_center, building_size=Position(1, 1), max_radius=30):
        """
        Trouve une position valide pour un bâtiment autour du Town Center.

        Args:
            town_center: Position du Town Center.
            building_size: Taille du bâtiment (width, height) sous forme d'objet Position.
            max_radius: Rayon maximum de recherche.

        Returns:
            Une Position valide ou None si aucune position n'est trouvée.
        """
        width, height = building_size.x, building_size.y

        for radius in range(1, max_radius + 1):
            

            # Parcourir toutes les positions dans le rayon
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    x = town_center.x + dx
                    y = town_center.y + dy

                    # Vérifier si le point de départ est dans les limites de la carte
                    if not (0 <= x < self.mother_map.width and 0 <= y < self.mother_map.height):
                        continue  # Hors des limites, passer à la suivante

                    # Vérifier si la position est libre pour le bâtiment
                    is_valid = True
                    for i in range(height):
                        for j in range(width):
                            tile_x = x + j
                            tile_y = y + i

                            # Vérifier les limites pour chaque case du bâtiment
                            if not (0 <= tile_x < self.mother_map.width and 0 <= tile_y < self.mother_map.height):
                                is_valid = False
                                break

                            tile = self.mother_map.grid[tile_y][tile_x]
                            if (
                                isinstance(tile,Wood) or isinstance(tile,GoldMine) or
                                tile.building is not None or  # Case déjà occupée par un bâtiment
                                tile.belongs_to_building is not None  # Case liée à un autre bâtiment
                            ):
                                is_valid = False
                                break

                        if not is_valid:
                            break

                    if is_valid:
                        print(f"[DEBUG] Position valide trouvée : {x}, {y} pour un bâtiment de taille {building_size}.")
                        return Position(x, y)

        print(f"[DEBUG] Aucune position valide trouvée autour de {town_center} pour un bâtiment de taille {building_size}.")
        return None






    # Fonction pour construire un bâtiment autour du Town Center
    def build_near_town_center(self, building_type, building_size=Position(4, 4)):
        """
        Tente de construire un bâtiment à proximité du Town Center en respectant la taille et les contraintes.

        Args:
            building_type: Type de bâtiment à construire.
            building_size: Taille du bâtiment (largeur, hauteur).
        """
        town_center_position = self.get_town_center()
        if not town_center_position:
            print("[INFO] Aucun Town Center trouvé.")
            return None

        # Trouver une position valide pour le bâtiment
        build_position = self.find_valid_build_position(town_center_position, building_size)
        if build_position:
            print(f"[INFO] Construction de {building_type} à la position {build_position}.")
            self.build(self.mother_map, building_type, build_position)
            self.events.append(building_type)
        else:
            print(f"[INFO] Impossible de construire {building_type} : aucune position valide trouvée.")

    ###############################search_bat###############################
    def search_bat_near_position(self,Position:Position , type:str):
        Near_building = []
        min_distance = None
        for build in self.buildings:
            if build.name == type:
                distance = Position.dist(build.get_position())
                if (min_distance == None or distance < min_distance) and build.is_busy == False:
                    Near_building.append(build)
                    min_distance = distance
        return Near_building

 ########################@#train_unit######################################
    def train_unit(self, unit_type: str):
        building_type_map = {
            "Villager": "TC",
            "Swordman": "B",
            "Horseman": "S",
            "Archer": "Ar",
        }
        building_type = building_type_map.get(unit_type)
        if not building_type:
            print(f"[ERREUR] Type d'unité inconnu : {unit_type}")
            return

        buildings = self.search_bat_near_position(Position(2, 4), building_type)
        build_search = buildings[0] if buildings else None
        if build_search:
            match unit_type:
                case "Villager":
                    build_search.spawn_villager(self.resources, self.mother_map)
                case "Swordman":
                    build_search.spawn_swordman(self.resources , self.mother_map)
                case "Horseman":
                    build_search.spawn_horseman(self.resources, self.mother_map)
                case "Archer":
                    build_search.spawn_archer(self.resources , self.mother_map)
                case _:
                    print("please choose a valid unit type")
        

        else:
            print(f"Aucun bâtiment {building_type} trouvé pour entraîner {unit_type}.")
    


    def stack_units(self, units, destination): # a modifier parce que c'est du GPT brut
        """
        Déplace un groupe d'unités vers une destination commune et les met en attente.

        Args:
            units (list): Liste d'objets héritant de la classe Unit.
            destination (Position): Position cible sous forme d'objet Position.
        """
        print(f"Déplacement d'un groupe de {len(units)} unités vers {destination.x}, {destination.y}.")
        
        for unit in units:
            # Définit la destination pour chaque unité
            unit.destination = destination

        # Boucle de déplacement des unités
        all_arrived = False
        while not all_arrived:
            all_arrived = True  # On part du principe que toutes les unités sont arrivées
            for unit in units:
                if unit.is_alive() and unit.destination:  # Vérifie si l'unité est vivante et a une destination
                    distance = ((unit.position.x - destination.x) ** 2 + (unit.position.y - destination.y) ** 2) ** 0.5
                    if distance > 1:  # Si l'unité n'est pas encore proche de la destination
                        unit.move_step()  # Déplace l'unité d'une étape
                        all_arrived = False
                    else:
                        # Une fois arrivée, l'unité attend
                        unit.destination = None
                        print(f"{unit.type} attend à la position ({unit.position.x}, {unit.position.y}).")
        
        print("Toutes les unités sont en position et en attente.")

    # Gestion des unités
    def form_villagers(self, target_count: int):
        """
        Forme des villageois jusqu'à atteindre le nombre cible.
        """
        current_villagers = len([unit for unit in self.units if isinstance(unit, Villager)])
        to_train = target_count - current_villagers

        for _ in range(to_train):
            if not self.create_unit_event("Villager",self.mother_map):
                
                break


    def form_swordman(self, target_count: int):
        """
        Forme des soldats jusqu'à atteindre le nombre cible.
        """
        while len([unit for unit in self.units if isinstance(unit, Swordman)]) < target_count:
            if self.create_unit_event("Swordman",self.mother_map):
                break

    # Gestion des bâtiments
    def build_resource_camps(self):
        """
        Construit des camps nécessaires près du Town Center.
        """
        town_center_position = self.get_town_center()
        if not self._has_enough_camps():
             # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = Camp("C", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_instance} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
            else:
                print(f"[INFO] Impossible de construire un {building_instance} : aucune position valide trouvée.")
                 
    def build_farms(self, farm_count: int):
        """
        Construit des fermes nécessaires près du Town Center.
        """
        town_center_position = self.get_town_center()

        if not self._has_enough_farms(farm_count):
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = Farm("F", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_instance} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
            else:
                print(f"[INFO] Impossible de construire un {building_instance} : aucune position valide trouvée.")
                    
    def build_essential_building(self, building_type):
        """
        Construit les bâtiments essentiels pour les stratégies défensives ou offensives.
        """
        town_center_position = self.get_town_center()
        already_exist = False

        if not town_center_position:
            print("[INFO] Aucun Town Center trouvé. Impossible de construire des bâtiments essentiels.")
            return
        
        
        if building_type == Barrack:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("B", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("Barrack")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")
                    
        if  building_type == Archery_range:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("Ar", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("Archery_range")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")

        if  building_type == Keep:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("K", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("Keep")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")

        if  building_type == Stable:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("S", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("Stable")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")

        if  building_type == House:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("H", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("House")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")

        if  building_type == Camp:
            # Crée une instance temporaire pour obtenir la taille du bâtiment
            building_instance = building_type("C", self.id, Position(0, 0), False)
            building_size = Position(building_instance.size[0], building_instance.size[1])

            # Trouve une position valide
            build_position = self.find_valid_build_position(town_center_position, building_size)
            if build_position:
                print(f"[INFO] Construction de {building_type.__name__} à {build_position}.")
                self.build(self.mother_map, building_instance.name, build_position)
                self.events.append("Camp")
            else:
                print(f"[INFO] Impossible de construire un {building_type.__name__} : aucune position valide trouvée.")
    
    # Gestion des tâches
    def assign_villager_tasks(self, farm_mode: str):
        """
        Assigne des tâches aux villageois en fonction du mode de jeu.
        """
        villagers = [unit for unit in self.units if isinstance(unit, Villager)]
        num_villagers = len(villagers)

        if num_villagers == 1:
            for villager in villagers:
                villager.goal= "Food"

        elif farm_mode == "offensive":
            # Répartition : 50% Gold, 25% Food, 25% Wood
            gold_villagers = villagers[:num_villagers // 2]
            food_villagers = villagers[num_villagers // 2:num_villagers // 2 + num_villagers // 4]
            wood_villagers = villagers[num_villagers // 2 + num_villagers // 4:]

            for villager in gold_villagers:
                villager.goal = "Gold"
            for villager in food_villagers:
                villager.goal = "Food"
            for villager in wood_villagers:
                villager.goal = "Wood"

        elif farm_mode == "passive":
            # Répartition : 50% Food, 50% Wood
            food_villagers = villagers[:num_villagers // 2]
            wood_villagers = villagers[num_villagers // 2:]

            for villager in food_villagers:
                villager.goal = "Food"
            for villager in wood_villagers:
                villager.goal = "Wood"

    # Défense
    def build_keeps(self):
        """
        Construit des Keeps autour des bâtiments.
        """
        town_center_position = self.get_town_center()

        # Crée une instance temporaire pour obtenir la taille du bâtiment
        building_instance = Keep("K", self.id, Position(0, 0), False)
        building_size = Position(building_instance.size[0], building_instance.size[1])

        # Trouve une position valide
        build_position = self.find_valid_build_position(town_center_position, building_size)
        if build_position:
            print(f"[INFO] Construction de {building_instance} à {build_position}.")
            self.build(self.mother_map, building_instance.name, build_position)
        else:
            print(f"[INFO] Impossible de construire un {building_instance} : aucune position valide trouvée.")

    # Fonctionnalités principales
    def farm(self, farm_mode: str):
        """
        Gère la stratégie de ferme en appelant des sous-fonctions dédiées.
        """
        if farm_mode not in ["offensive", "passive"]:
            raise ValueError("Le mode doit être 'offensive' ou 'passive'.")
        
        target_villagers = 10 if farm_mode == "offensive" else 20
        self.form_villagers(target_villagers)
        self.assign_villager_tasks(farm_mode)
        
        self.build_farms(5)
        
        if farm_mode == "offensive":
            self.form_swordman(20)
            soldiers = [unit for unit in self.units if isinstance(unit, Swordman)]
            enemy_villagers = self._find_enemy_villagers()
            for soldier in soldiers:
                if enemy_villagers:
                    soldier.destination = enemy_villagers[0].position
        print(f"[INFO] Mode '{farm_mode}' exécuté avec succès.")

    def defend(self):
        """
        Gère la stratégie défensive en appelant des sous-fonctions dédiées.
        """
        print(f"{self.name} initie une stratégie défensive.")
        self.build_keeps()
        self.build_essential_buildings(['K','B','Ar'])

        # Former des unités défensives
        for building in self.buildings:
            if isinstance(building, Barrack):
                if self.resources[0] >= 50:  # Coût d'un Swordman
                    building.spawn_swordman(self.resources, self.mother_map)
            elif isinstance(building, Archery_range):
                if self.resources[0] >= 50:  # Coût d'un Archer
                    building.spawn_archer(self.resources, self.mother_map)

        print(f"{self.name} a terminé la stratégie défensive.")

    def attack(self):
        """
        Gère la stratégie d'attaque en appelant des sous-fonctions dédiées.
        """
        print(f"{self.name} prépare une attaque...")
        self.build_essential_buildings([Barrack, Stable, Archery_range])
        
        # Former des unités offensives
        enemy_units = self._find_enemy_villagers() or self._find_enemy_units()
        if enemy_units:
            if self.resources[0] >= 50:
                self.form_soldiers(len(enemy_units))

            # Former Horsemen et Archers
            stables = [b for b in self.buildings if isinstance(b, Stable)]
            archery_ranges = [b for b in self.buildings if isinstance(b, Archery_range)]
            for stable in stables:
                stable.spawn_horseman(self.resources, self.mother_map)
            for archery_range in archery_ranges:
                archery_range.spawn_archer(self.resources, self.mother_map)

            # Envoyer les unités attaquer
            for unit in self.units:
                if isinstance(unit, (Swordman, Horseman, Archer)):
                    target = self._find_nearest_enemy_unit(unit)
                    if target:
                        unit.destination = target.position
                        unit.attack(target)
        print(f"{self.name} a lancé son attaque.")

    def manage_action(self):
        """
        Gère les décisions de l'IA en fonction des ressources possédées,
        des bâtiments, des unités et du comportement de l'ennemi.
        """
    
        # Ressources actuelles
        food, wood, gold = self.resources
        total_villagers = len([unit for unit in self.units if isinstance(unit, Villager)])
        villagers_in_events = sum(1 for event in self.events if event == "Villager")
        total_farms = len([building for building in self.buildings if isinstance(building, Farm)])
        farms_in_events = sum(1 for event in self.events if event == "F")

        print(f"[INFO] Ressources: Food={food}, Wood={wood}, Gold={gold}")
        print(f"[INFO] Nombre de villageois : {total_villagers} (en création : {villagers_in_events}).")
        print(f"[INFO] Nombre de fermes : {total_farms}.")

        if len(self.buildings)<1:
            if self._check_victory_condition():
                return
            elif self._check_defeat_condition():
                return False

        # --- Phase 1 : Création initiale d'un villageois ---
        if total_villagers == 0 and food >= 50 and villagers_in_events <= 1:
            print("[INFO] Création initiale d'un villageois.")
            self.form_villagers(1)
            self.events.append("Villager")
            return
        
        while total_villagers == 0:
            return
        
        # --- Phase 2 : Préparation initiale ---
        if total_villagers == 1:
            if total_farms == 0 and wood >= 60:
                print("[INFO] Construction de la première ferme.")
                self.build_farms(1)
                self.events.append("F")
                return
            elif food <= 100:
                print("[INFO] Assignation du villageois à la collecte de nourriture.")
                self.assign_villager_tasks("passive")
                return

        # --- Phase 3 : Atteindre 6 villageois ---
        if total_villagers + villagers_in_events < 6:
            if food >= 50:
                print(f"[INFO] Création de villageois. Total actuel : {total_villagers + villagers_in_events}/6.")
                self.form_villagers(5)
                self.events.append("Villager")
            else:
                print("[INFO] Pas assez de nourriture pour créer un villageois.")
            
            # Assignation des tâches pour la collecte équilibrée
            self.assign_villager_tasks("passive")
            return
        
        # Assignation des tâches pour la collecte équilibrée
        self.assign_villager_tasks("offensive")
        if self.resources[0]>1000 and self.resources[1] > 1000 and self.resources[2] > 1000:
            if not self.has_essential_buildings():
            
                return

        # --- Phase 4 : Maintenir des fermes actives ---
        if total_farms < 3 or any(farm.contains[0] == 0 for farm in self.buildings if isinstance(farm, Farm)):
            if wood >= 60 and "F" not in self.events:
                print("[INFO] Construction d'une ferme supplémentaire.")
                self.build_farms(1)
                self.events.append("F")
                return

    
        
        # --- Phase 5 : Construction des bâtiments essentiels ---
        if not self.has_essential_buildings() and self.resources[1]> 150:
            return
        
        self.assign_villager_tasks("offensive")
        # --- Phase 6 : Collecte d'or pour préparer des unités militaires ---
        if self.has_essential_buildings() and gold < 100 and len(self.buildings)>0:
            print("[INFO] Collecte d'or pour la création d'unités militaires.")
            self.assign_villager_tasks("offensive")
            return

        # --- Phase 7 : Formation d'unités militaires ---
        if gold >= 100 and wood >= 175 and food >= 100:
            print("[INFO] Formation d'unités militaires (Swordman, Archer, Horseman).")
            self.create_unit_event("Swordman", self.mother_map)
            self.create_unit_event("Archer", self.mother_map)
            self.create_unit_event("Horseman", self.mother_map)
            # --- Phase 8 : Attaque des ennemis ---
            armed_units = [unit for unit in self.units if isinstance(unit, (Swordman, Archer,Horseman))]
            if len(armed_units) >= 10:
                print("[INFO] Attaque des ennemis avec une armée de 10 unités ou plus.")
                self.attack_enemy()
            return
    
        self.attack_enemy() 



    # Méthodes auxiliaires

    def _check_victory_condition(self):
        """
        Vérifie si les conditions de victoire sont remplies :
        un ennemi n'a plus de Town Center ni d'unités.
        """
        ennemy = self._get_all_enemies_tc()
        if len(ennemy) != 0:
            print(str(self.name)+" a gagné la partie")
            return False
        return True


    def _check_defeat_condition(self):
        """
        Vérifie si les conditions de défaite sont remplies :
        l'IA n'a plus de Town Center ni d'unités.
        """
        has_town_center = any(isinstance(building, Town_Center) for building in self.buildings)
        print(str(self.name)+" a perdu la partie")
        return not has_town_center and len(self.units) == 0


    def _scan_nearby_resources(self):
        """
        Scanne les ressources proches pour déterminer les opportunités de collecte.
        Retourne une liste contenant les types de ressources proches (e.g., ["High Food", "Medium Wood"]).
        """
        # Logique fictive pour illustrer
        return ["High Food", "Medium Wood", "Low Gold"]


    def _assess_enemy_behavior(self):
        """
        Analyse le comportement ennemi :
        - "passive": Ennemi inactif ou défensif.
        - "scouting": Ennemi effectue des reconnaissances.
        - "aggressive": Ennemi prépare une attaque ou attaque.
        """
        # Logique fictive pour illustrer
        return "passive"


    def _is_under_attack(self):
        """
        Vérifie si l'IA subit une attaque en vérifiant la proximité des unités ennemies.
        """
        for row in self.mother_map.grid:
            for tile in row:
                # Si la case contient des unités alliées (de l'IA), vérifier la distance avec les ennemis
                for unit in tile.units:
                    if unit.owner == self.id:  # Vérifie si l'unité est alliée
                        # Parcourt les ennemis et vérifie leur proximité
                        for enemy in self._get_all_enemies():
                            if Position.dist(unit.position, enemy.position) <= unit.range:
                                return True  # L'IA est sous attaque si un ennemi est dans la portée
        return False



    def _get_all_enemies(self):
        """
        Retourne une liste de tous les ennemis dans le jeu en parcourant la carte.
        """
        enemies = []
        for row in self.mother_map.grid :
            for tile in row:
                # Vérifie si la case contient des unités ennemies
                for unit in tile.units:
                    if unit.owner != self.id:  # Ennemies si le propriétaire est différent
                        enemies.append(unit)
                if tile.building != None:
                    if tile.building.owner != self.id:  # Ennemies si le propriétaire est différent
                        enemies.append(tile.building)
        return enemies
    def _get_all_enemies_tc(self):
        """
        Retourne une liste de tous les ennemis dans le jeu en parcourant la carte.
        """
        enemies = []
        for row in self.mother_map.grid :
            for tile in row:
                # Vérifie si la case contient des unités ennemies
                if tile.building != None:
                    if tile.building.owner != self.id:  # Ennemies si le propriétaire est différent
                        enemies.append(tile.building)
        return enemies
    
    def _get_all_enemies_players_tc(self):
        """
        Retourne une liste de tous les joueurs ennemis dans le jeu en parcourant la carte.
        """
        enemies = []
        for row in self.mother_map.grid :
            for tile in row:
                if tile.building != None and tile.building.owner != self.id and isinstance(tile.building,Town_Center):# Ennemies si le propriétaire est différent
                        enemies.append(tile.building)
        return enemies

    def scan_resources_near(self, position, radius):
        """
        Scanne les ressources (Wood, GoldMine) à proximité d'une position donnée.
        :param position: Position centrale (Position(x, y)).
        :param radius: Rayon de recherche autour de la position.
        :return: Liste des positions contenant des ressources.
        """
        resources_near = []
        for i in range(max(0, position.x - radius), min(self.map.height, position.x + radius + 1)):
            for j in range(max(0, position.y - radius), min(self.map.width, position.y + radius + 1)):
                tile = self.map.grid[i][j]
                if tile.terrain_type in ['W', 'GM']:  # Type de ressources : Wood ou GoldMine
                    distance = position.distance_to(tile.position)
                    if distance <= radius:
                        resources_near.append(tile.position)
        return resources_near

    def get_enemies_near(self, position, radius):
        """
        Scanne les ennemis à proximité d'une position donnée.
        :param position: Position centrale (Position(x, y)).
        :param radius: Rayon de recherche autour de la position.
        :return: Liste des positions contenant des unités ennemies.
        """
        enemies_near = []
        for i in range(max(0, position.x - radius), min(self.map.height, position.x + radius + 1)):
            for j in range(max(0, position.y - radius), min(self.map.width, position.y + radius + 1)):
                tile = self.map.grid[i][j]
                if tile.have_units():
                    for unit in tile.units:
                        if unit.owner != self.player_id:  # Vérifie si l'unité appartient à un autre joueur
                            distance = position.distance_to(tile.position)
                            if distance <= radius:
                                enemies_near.append(tile.position)
                                break  # On n'ajoute qu'une fois une tuile avec des ennemis
        return enemies_near
    

    def attack_enemy(self):
        """
        Directs all offensive units to attack nearby enemies or buildings.
        """
        for unit in self.units:
            if isinstance(unit, (Swordman, Archer, Horseman)):  # Offensive unit types
                # Find the nearest enemy unit or building
                target = self.find_closest_enemy(unit)
                if target:
                    if unit.position.dist(target.position) <= unit.range:
                        # Attack the target if in range
                        target.take_damage(unit.damage)
                        if not target.is_alive():
                            self.handle_target_destroyed(target)
                    else:
                        # Move closer to the target
                        unit.destination = target.position
                        unit.move_step()
                else:
                    print(f"No targets found for {unit.type}.")

    def find_closest_enemy(self, unit):
        """
        Finds the nearest enemy unit or building for a given unit.
        """
        closest_target = None
        closest_distance = float('inf')

        for player in PlayerManager.get_all_players():
            if player.id != self.id:  # Exclude self
                for enemy_unit in player.units:
                    distance = unit.position.dist(enemy_unit.position)
                    if distance < closest_distance:
                        closest_target = enemy_unit
                        closest_distance = distance
                for enemy_building in player.buildings:
                    distance = unit.position.dist(enemy_building.position)
                    if distance < closest_distance:
                        closest_target = enemy_building
                        closest_distance = distance

        return closest_target

    def handle_target_destroyed(self, target):
        """
        Handles cleanup after a target is destroyed.
        """
        if isinstance(target, Unit):
            if isinstance(target.owner,IAPlayer):
                target.owner.units.remove(target)
            else:
                PlayerManager.get_player(target.owner).units.remove(target)

        elif isinstance(target, Building):
            if isinstance(target.owner,IAPlayer):
                target.owner.buildings.remove(target)
            else:
                PlayerManager.get_player(target.owner).buildings.remove(target)
            
            # Update map tiles if the building is destroyed
            x, y = target.position.x, target.position.y
            for dx in range(target.size[0]):  # Building width
                for dy in range(target.size[1]):  # Building height
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.mother_map.width and 0 <= ny < self.mother_map.height:
                        tile = self.mother_map.grid[nx][ny]
                        tile.building = None
                        tile.belongs_to_building = None
                        tile.is_traversable = True
