from random import *
from .classTile import *
from .vector import Vector
from .position import Position
import time
from .player_manager import PlayerManager

#   _    _           _   _
#  | |  | |         (_) | |
#  | |  | |  _ __    _  | |_
#  | |  | | | '_ \  | | | __|
#  | |__| | | | | | | | | |_
#   \____/  |_| |_| |_|  \__|

class Unit:
    """Classe de base pour toutes les unités."""

    def __init__(self,owner, cost, training_time, type, speed, hp, damage, position, range, mother_map , next_attack_time= 0, destination = None , is_busy = False):
        self.owner = owner
        self.position = position
        self.cost = cost
        self.training_time = training_time
        self.speed = speed  # vitesse en tuiles par seconde
        self.hp = hp
        self.damage = damage
        self.next_attack_time = next_attack_time
        self.range = range
        self.mother_map = mother_map  # référence à la carte
        self.destination = destination
        self.type = type
        self.is_moving = False
        self.path = []
        self.aim = Vector(0, 0)  # Objectif visé par l'unité
        self.change = Vector(0, 0)  # Vecteur de déplacement
        self.is_busy = is_busy

    def get_owner(self):
        return self.owner
    
    def is_alive(self):
        """Retourne True si l'unité est vivante (hp > 0)."""
        return self.hp > 0

    def take_damage(self, amount):
        """Inflige des dégâts à l'unité."""
        self.hp -= amount
        if self.hp <= 0:
            print(f"{self.__class__.__name__} est mort.")
        else:
            print(f"{self.__class__.__name__} a {self.hp} points de vie restants.")

    def get_x(self):
        return self.position.x

    def get_y(self):
        return self.position.y

    def set_xy(self, x, y):
        self.position.x = x
        self.position.y = y

    def get_position(self):
        return self.position

    def get_range(self):
        return self.range
    
    def get_unit_type(self):
        return self.type

    def can_move_to(self, x, y):
        """Vérifie si l'unité peut se déplacer vers la position spécifiée."""
        x = int(round(x))
        y = int(round(y))
        res = self.mother_map.grid[x][y].is_walkable
        return res

    def move_step(self):
        """
        Déplace l'unité d'une étape vers sa destination, en tenant compte de sa portée d'attaque.
        """
        if not self.destination:
            return  # Pas de destination définie

        # Calcul de la direction vers la destination
        direction_x = self.destination.x - self.position.x
        direction_y = self.destination.y - self.position.y

        # Calcul de la distance vers la destination
        distance = round((direction_x**2 + direction_y**2)**0.5)

        # Vérifier si l'unité est déjà à portée
        if distance <= self.range:
            print(f"{self.type} est à portée d'attaque ({self.position}).")
            self.destination = None  # Réinitialise la destination
            return

        # Calculer le déplacement vers la position cible
        if distance > 0:  # Éviter la division par zéro
            step_x = direction_x // distance  # Normalisation
            step_y = direction_y // distance
        else:
            step_x, step_y = 0, 0

        # Calculer la nouvelle position potentielle (proportionnelle à la vitesse)
        next_x = self.position.x + step_x
        next_y = self.position.y + step_y

        # Vérifier si la prochaine position est traversable
        if self.can_move_to(next_x, next_y):
            # Mise à jour de la carte : enlever l'unité de l'ancienne position
            self.mother_map.grid[int(self.position.y)][int(self.position.x)].remove_unit(self)

            # Mise à jour de la position
            self.position.x = next_x
            self.position.y = next_y

            # Mise à jour de la carte : ajouter l'unité à la nouvelle position
            self.mother_map.grid[int(next_y)][int(next_x)].add_unit(self)

            print(f"{self.type} se déplace vers ({next_x}, {next_y})")
        else:
            print(f"{self.type} ne peut pas se déplacer vers ({next_x}, {next_y}) car la tuile est impraticable.")

    
     # Gestion des objectifs et des déplacements
    def set_path(self, path):
        """Définit un chemin pour l'unité."""
        self.path = path
        self.is_moving = True

    def next_aim(self):
        """Déplace l'unité vers le prochain objectif du chemin."""
        if not self.path:
            self.is_moving = False
            return

       # self.aim = grid_pos_to_iso(Vector(*self.path.pop(0)))

        # Uniformiser la vitesse indépendamment de la distance
        self.change = self.speed * ((self.aim - self.position).normalized())



#  __      ___ _ _
#  \ \    / (_) | |
#   \ \  / / _| | | __ _  __ _  ___ _ __
#    \ \/ / | | | |/ _` |/ _` |/ _ \ '__|
#     \  /  | | | | (_| | (_| |  __/ |
#      \/   |_|_|_|\__,_|\__, |\___|_|
#                         __/ |
#  







class Villager(Unit):   
    def __init__ (self, mother_map,owner,position, type='Villager', cost=[50,0,0] , training_time = 25, speed = 0.8, hp=25 , damage = 2 ,stack =20 , gathering_speed =25, range=1,ressources_collected=0):
        super().__init__ (owner,type, cost, training_time, speed, hp, damage,position, range,mother_map)
                    
        self.gathering_speed = gathering_speed  # Vitesse de collecte
        self.stack = stack  # Capacité maximale de ressources
        self.cost = cost
        self.type = type
        self.resources_collected = 0  # Ressources actuellement collectées
        self.training_time = training_time
        self.speed = speed        
        self.damage = damage
        self.goal = 'Food' #ressource à collecter : Food, Gold, Wood, ...
        self.collecting = True  # État du villageois : collecte
        self.delivering = False  # État du villageois : dépôt
        self.current_target = None  # Cible actuelle (Food ou stockage)

    def get_pos(self):
        return self.position
    
    def get_x(self):
        return self.position.x
    def get_y(self):
        return self.position.y
    
    def set_pos(self, x, y):
        self.position.x =x
        self.position.y =y
    
    def get_unit_type(self):
        return self.type

    def find_closest_resource_not_empty(self):
        """
        Trouve la tuile contenant la ressource (Food, Gold, Wood, ...) la plus proche qui n'est pas vide.
        """
        closest_resource = None
        closest_distance = float('inf')

        for i in range(self.mother_map.height):
            for j in range(self.mother_map.width):
                tile = self.mother_map.grid[i][j]
                if tile.building == None:
                    pass
                # Vérifie le type de ressource en fonction du goal
                elif self.goal == "Food" and isinstance(tile, Tile) and tile.building.name == "F" and tile.building.contains[0] > 0:
                    # Tuile contenant un bâtiment "Farm" pour la nourriture
                    distance = self.position.dist(Position(i, j))
                    if distance < closest_distance:
                        closest_resource = tile
                        closest_distance = distance
                
                if self.goal == "Gold" and isinstance(tile, GoldMine) and tile.quantity > 0:
                    # Tuile contenant une mine d'or
                    distance = self.position.dist(Position(i, j))
                    if distance < closest_distance:
                        closest_resource = tile
                        closest_distance = distance
                
                if self.goal == "Wood" and tile.terrain_type == 'W' and tile.quantity > 0:
                    # Tuile contenant une forêt
                    distance = self.position.dist(Position(i, j))
                    if distance < closest_distance:
                        closest_resource = tile
                        closest_distance = distance

        return closest_resource
    
    def find_closest_storage(self):
        """
        Trouve le bâtiment de stockage le plus proche (Town Center ou Camp).
        """
        closest_storage = None
        closest_distance = None
        list_depot = []
        player = PlayerManager.get_player(self.owner)
        list_tc = player.get_town_centers()
        list_c = player.get_camps()
        list_depot += list_tc +list_c
        for elem in list_depot:
            distance = self.position.dist(elem.position)
            if closest_distance == None or (distance < closest_distance):
                closest_storage = elem
                closest_distance = distance

        return closest_storage
    

    def gather_resource(self):
        """
        Récolte la ressource sur la tuile actuelle (Food, Gold, Wood, etc.).
        """
        current_tile = self.mother_map.grid[self.current_target.x][self.current_target.y]
        player = PlayerManager.get_player(self.owner)

        if current_tile.building != None:
            # Vérifie le type de tuile et ressource
            if self.goal == "Food" and isinstance(current_tile, Tile) and current_tile.building.name == "F" and current_tile.building.contains[0] > 0:

                # Récolte de la nourriture
                resource_collected = min(self.gathering_speed, self.stack - self.resources_collected, current_tile.building.contains[0])
                self.resources_collected += resource_collected
                current_tile.building.contains[0] -= resource_collected
                print(f"{self.type} a collecté {resource_collected} unités de nourriture. Charge actuelle : {self.resources_collected}/{self.stack}")
                
        elif self.goal == "Gold" and isinstance(current_tile, GoldMine) and current_tile.quantity > 0:
            # Récolte de l'or
            resource_collected = min(self.gathering_speed, self.stack - self.resources_collected, current_tile.quantity)
            self.resources_collected += resource_collected
            current_tile.quantity -= resource_collected
            print(f"{self.type} a collecté {resource_collected} unités d'or. Charge actuelle : {self.resources_collected}/{self.stack}")
            
        elif self.goal == "Wood" and isinstance(current_tile, Wood) and current_tile.quantity > 0:
            # Récolte du bois
            resource_collected = min(self.gathering_speed, self.stack - self.resources_collected, current_tile.quantity)
            self.resources_collected += resource_collected
            current_tile.quantity -= resource_collected
            print(f"{self.type} a collecté {resource_collected} unités de bois. Charge actuelle : {self.resources_collected}/{self.stack}")

        else:
            print(f"{self.type} n'est pas sur une case contenant {self.goal} ou elle est épuisée.")

        if current_tile.building == None:
            if isinstance(current_tile,Wood) or isinstance(current_tile,GoldMine):
                if self.resources_collected >= self.stack or current_tile.quantity <=0 :
                    self.collecting = False
                    self.delivering = True
                    self.current_target = None

                if current_tile.quantity <=0:
                    
                    self.mother_map.grid[current_tile.position.x][current_tile.position.y] = Tile(' ',True,current_tile.position,current_tile.mother_map,current_tile.units,current_tile.building,current_tile.belongs_to_building)
                    self.collecting = False
                    self.delivering = True
                    self.current_target = None
                    
        # Si le stack est plein ou la tuile est vide, changer d'état
        elif self.resources_collected >= self.stack or (current_tile.building.name == "F" and current_tile.building.contains[0] <= 0):
            self.collecting = False
            self.delivering = True
            self.current_target = None  
        
        
        elif current_tile.building.name == "F" and current_tile.building.contains[0] <= 0:
            building = current_tile.building
            player.buildings.remove(current_tile.building)

            x, y = building.position.x, building.position.y
            for dx in range(building.size[0]):  # Largeur du bâtiment
                for dy in range(building.size[1]):  # Hauteur du bâtiment
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.mother_map.width and 0 <= ny < self.mother_map.height:
                        tile = self.mother_map.grid[nx][ny]
                        tile.terrain_type = ' ' if (dx, dy) == (0, 0) else " "  # Case principale et cases secondaires
                        tile.is_traversable = True
                        if(dx,dy) ==(0,0):
                            tile.building = None
                        else:
                            tile.belongs_to_building = None
            self.collecting = False
            self.delivering = True
            self.current_target = None

        
                
        
        else:
            self.collecting = False
            self.delivering = True
            self.current_target = None
    
    def get_owner(self):
        """
        Récupère l'instance du propriétaire via le PlayerManager.
        """
        return PlayerManager.get_player(self.owner)
    
    def deliver_resource(self):
        """
        Dépose les ressources dans le bâtiment de stockage le plus proche.
        """
        current_tile = self.mother_map.grid[self.current_target.x][self.current_target.y]
        if current_tile.building.name =="TC" or current_tile.building.name == "C":
            
            if self.goal == "Food":
                # Ajout des ressources au stockage du bâtiment
                self.get_owner().resources[0] += self.resources_collected
                print(f"{self.type} a déposé {self.resources_collected} unités de nourriture.")

            if self.goal == "Wood":
                # Ajout des ressources au stockage du bâtiment
                self.get_owner().resources[1] += self.resources_collected
                print(f"{self.type} a déposé {self.resources_collected} unités de Wood.")

            if self.goal == "Gold":
                # Ajout des ressources au stockage du bâtiment
                self.get_owner().resources[2] += self.resources_collected
                print(f"{self.type} a déposé {self.resources_collected} unités de Gold.")

            self.resources_collected = 0
            self.delivering = False
            self.collecting = True  # Reprendre la collecte
            self.current_target = None
            
    def perform_task(self):
        """
        Gère les tâches du villageois (collecte, dépôt, etc.) en fonction de la ressource à collecter (Food, Gold, Wood, etc.).
        """
        if self.collecting:
            if not self.current_target:
                resource_tile = self.find_closest_resource_not_empty()
                if resource_tile:
                    self.current_target = Position(resource_tile.position.x, resource_tile.position.y)
                    self.destination = self.current_target
                else:
                    print(f"Pas de {self.goal} disponible.")
            else:
                if (self.destination == None) and ((
                    int(round(self.position.y)) == (self.current_target.y + 1) or 
                    int(round(self.position.y)) == (self.current_target.y - 1) or 
                    int(round(self.position.y)) == (self.current_target.y)
                )or(
                    int(round(self.position.x)) == (self.current_target.x + 1) or 
                    int(round(self.position.x)) == (self.current_target.x - 1) or 
                    int(round(self.position.x)) == (self.current_target.x)
                )):
                    self.gather_resource()          

        elif self.delivering:
            if not self.current_target:
                storage_tile = self.find_closest_storage()
                if storage_tile:  # Ici on renvoie un bâtiment et pas une Tile
                    self.current_target = Position(storage_tile.position.x, storage_tile.position.y)
                    self.destination = self.current_target
                else:
                    print("Pas de stockage disponible.")
            elif (self.destination == None) and( (
                int(round(self.position.y)) == (self.current_target.y + 1) or 
                int(round(self.position.y)) == (self.current_target.y - 1) or 
                int(round(self.position.y)) == (self.current_target.y)
            )or(
                    int(round(self.position.x)) == (self.current_target.x + 1) or 
                    int(round(self.position.x)) == (self.current_target.x - 1) or 
                    int(round(self.position.x)) == (self.current_target.x)
                )):
                self.deliver_resource()

        self.move_step()




#     __  
#   /
#   |
#     \
#       \
#         \   SWORDMAN j'arrivais pas a le faire style
#        /
#       /                  
#                        


class Swordman(Unit):
    
    def __init__(self, mother_map,owner,position, type='Swordman', cost=[50,0,20] , training_time = 20, speed = 1, hp=40 , damage = 4 , range=1):
        super().__init__ (owner, type, cost, training_time, speed, hp, damage,position, range,mother_map)
        
        self.cost=cost
        self.type=type
        training_time = 25
        speed = 1
        damage = 4

    def get_pos(self):
        return self.position
    
    def get_x(self):
        return self.position.x
    def get_y(self):
        return self.position.y
    
    def set_pos(self, x, y):
        self.position.x =x
        self.position.y =y
    
    def get_unit_type(self):
        return self.type


#
#
#
#
#           HORSEMAN
#
#
#
#
#



class Horseman(Unit):
    
    def __init__(self, mother_map, owner,position, type='Horseman', cost=[50,0,20] , training_time = 30, speed = 1.2, hp=45 , damage = 3  , range=1):
        super().__init__ (owner,type, cost, training_time, speed, hp, damage,position, range,mother_map)
        
        self.cost=cost
        self.type=type
        training_time = 25
        speed = 3
        damage = 3

    def get_pos(self):
        return self.position
    
    def get_x(self):
        return self.position.x
    def get_y(self):
        return self.position.y
    
    def set_pos(self, x, y):
        self.position.x =x
        self.position.y =y
    
    def get_unit_type(self):
        return self.type




#
#
#
#
#           ARCHER
#
#
#
#
#



class Archer(Unit):
    
    def __init__(self, mother_map, owner,position, type='Archer', cost=[0,25,45] , training_time = 35, speed = 1, hp=30 , damage = 4  , range=4):
        super().__init__ (owner,type, cost, training_time, speed, hp, damage,position, range,mother_map)
        
        self.cost=cost
        self.type=type

    def get_pos(self):
        return self.position
    
    def get_x(self):
        return self.position.x
    def get_y(self):
        return self.position.y
    
    def set_pos(self, x, y):
        self.position.x =x
        self.position.y =y
    
    def get_unit_type(self):
        return self.type
            


def attaquer(self, cible, distance):
    """Attaque une unité cible si elle est dans la portée."""
    if distance <= self.range:
        print(f"{self.__class__.__name__} attaque {cible.__class__.__name__} à distance.")
        cible.prendre_degats(self.damage)
    else:
       print(f"{cible.__class__.__name__} est hors de portée.")


            