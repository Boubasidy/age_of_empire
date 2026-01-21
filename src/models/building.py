import copy
from .unit import *
from .position import Position


class Building():
    def __init__(self , name ,owner, cost:list , construction_time:int, HP , size:tuple, position: Position, is_busy = False ):
            self.name = name
            self.owner = owner
            self.cost = cost 
            self.construction_time = construction_time
            self.HP = HP 
            self.size = size
            self.position = position
            self.is_busy = is_busy
    
    def set_name(self , name):
        self.name = name

    def set_cost(self , costs : list):
            self.cost = copy.deecopy(costs) 

    def set_position(self,position:Position):
        self.position = position
    
    def get_position(self):
        return self.position
    
    def take_damage(self, amount):
        """Inflige des dégâts à l'unité."""
        self.HP -= amount
        if self.HP <= 0:
            print(f"{self.__class__.__name__} est mort.")
        else:
            print(f"{self.__class__.__name__} a {self.HP} points de vie restants.")

    def is_alive(self):
        """Retourne True si l'unité est vivante (hp > 0)."""
        return self.HP > 0
    
class Barrack(Building):
    def __init__(self ,name,owner,position,is_busy, cost=[0,175,0] , construction_time=50 , HP=500, size=(3,3) ): 
            super().__init__(name,owner,cost , construction_time , HP , size , position,is_busy)
    
    def spawn_swordman(self, player, carte):
        # Vérifie que le joueur a assez de nourriture pour entraîner un swordman
        if player.resources[0] >= 50 and player.resources[2]>=20:  # Vérifie si le joueur a assez de nourriture A MODIFIER
            player.resources[0] -= 50  # Déduit le coût en nourriture A MODIFIER
            player.resources[2] -= 20

            # Trouve une position adjacente disponible
            x = self.position.x
            y = self.position.y

            adj_tiles = [
                (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)
            ]

            for pos in adj_tiles:
                nx, ny = pos
                if 0 <= nx < carte.width and 0 <= ny < carte.height:
                    tile = carte.grid[nx][ny]
                    if tile.terrain_type ==' ':
                        swordman = Swordman(carte,self.owner, Position(nx, ny))
                        carte.grid[nx][ny].add_unit(swordman.type)
                        print(f"Swordman spawned at ({nx}, {ny})")
                        return swordman

            print("No valid tile to spawn a swordman.")
        else:
            print("Not enough resources to spawn a swordman.")
        return None
    
class Stable(Building): 
    def __init__(self ,name,owner,position,is_busy, cost=[0,175,0] , construction_time=50 , HP=500, size=(3,3)):
        super().__init__(name,owner,cost , construction_time , HP , size, position,is_busy )
    
    def spawn_horseman(self, player, carte):
        # Vérifie que le joueur a assez de nourriture pour entraîner un horseman
        if player.resources[0] >= 50 and player.resources[2]>=20:  # Vérifie si le joueur a assez de nourriture A MODIFIER
            player.resources[0] -= 50  # Déduit le coût en nourriture A MODIFIER
            player.resources[2] -= 20

            # Trouve une position adjacente disponible
            x = self.position.x
            y = self.position.y
            adj_tiles = [
                (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)
            ]

            for pos in adj_tiles:
                nx, ny = pos
                if 0 <= nx < carte.width and 0 <= ny < carte.height:
                    tile = carte.grid[nx][ny]
                    if tile.terrain_type ==' ':
                        horseman = Horseman(carte,self.owner, Position(nx, ny))
                        carte.grid[nx][ny].add_unit(horseman.type)
                        print(f"Horseman spawned at ({nx}, {ny})")
                        return horseman

            print("No valid tile to spawn a horseman.")
        else:
            print("Not enough resources to spawn a horseman.")
        return None

class Town_Center(Building):
    def __init__(self ,name,owner, position,is_busy,cost=[0,350,0] , construction_time=150 , HP=1000 , size=(4,4), population=5 ): #
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)
        self.population = population

    def spawn_villager(self, player, carte):
        """
        Génère un villageois autour de la case principale du Town Center en cherchant une case libre la plus proche.

        Args:
            resources (list): Les ressources du joueur.
            carte (Map): La carte du jeu.

        Returns:
            Villager: L'objet villageois créé ou None si aucune case libre n'est trouvée.
        """
        if player.resources[0] < 50:  # Vérifie les ressources nécessaires
            print("Not enough resources to spawn villager.")
            for elem in player.events:
                if elem == ("Villager"):
                    player.events.remove("Villager")
                    break
            return None
        

        player.resources[0] -= 50  # Déduit le coût du villageois
        for elem in player.buildings:
            if elem == "Villager":
                player.events.remove("Villager")
                break

        # Position principale du Town Center
        x, y = self.position.x, self.position.y

        # Recherche en spirale autour du bâtiment
        max_distance = max(carte.width, carte.height)  # Limite pour éviter les boucles infinies
        for distance in range(1, max_distance):
            for dx in range(-distance, distance + 1):
                for dy in range(-distance, distance + 1):
                    nx, ny = x + dx, y + dy

                    # Vérifie si la position est dans les limites de la carte
                    if 0 <= nx < carte.width and 0 <= ny < carte.height:
                        tile = carte.grid[nx][ny]

                        # Vérifie si la case est libre pour spawner
                        if tile.is_walkable and tile.belongs_to_building is None and not tile.have_units():
                            villager = Villager(carte, self.owner, Position(nx, ny))
                            
                            print(f"Villager spawned at ({nx}, {ny})")
                            return villager

            print(f"[DEBUG] No valid tile found within distance {distance}.")

        print("No valid tile to spawn villager after full search.")
        return None


    
    
    
    def add_population_ressources(self ,population_increase = 5):
        self.population += population_increase

    def add_player_ressources(self , player_resources ,resources : list):
        player_resources[0] += resources[0]
        player_resources[1] += resources[1]
        player_resources[2] += resources[2]

    def drop_point_ressources(self):
        pass

class House(Building):
    def __init__(self ,name,owner, position,is_busy ,cost=[0,25,0] , construction_time=25 , HP=200 , size=(2,2),population = 5):
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)
        self.population = population
    
    def store_villager(self , population_increase = 5):
        self.population += population_increase

class Camp(Building):
    def __init__(self ,name,owner,position, is_busy, cost=[0,100,0] , construction_time=25 , HP=200 , size=(2,2)):
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)
    
    def add_player_ressources(self , player_resources , resources : list):
        player_resources[0] += resources[0]
        player_resources[1] += resources[1]
        player_resources[2] += resources[2]

    def drop_point_ressources(self,List = []):
        pass
        #a definir


class Farm(Building):
    def __init__(self ,name,owner,position,is_busy  ,cost=[0,60,0] , construction_time=10 , HP=100 , size=(2,2) , contains=[300,0,0]):
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)
        self.contains = contains
    
    def set_contains(self, L:list):
        self.contains = copy.deepcopy(L)

    def get_contains(self):
        return self.contains
    
    def recup_food(self ,quantity:int):
        if self.contains[0] >= quantity:
            self.contains[0] -= quantity
            return quantity
        else:
            food = self.contains[0]
            self.contains[0] = 0
            return food
        
    def delete_food (self, quantity: int):
        # Logic to collect food
        self.contains[0] - quantity

class Archery_range(Building):
    def __init__(self ,name,owner,position,is_busy, cost= [0,175,0], construction_time= 50, HP=500 , size=(3,3)):
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)

    def spawn_archer(self, player, carte):
        # Vérifie que le joueur a assez de nourriture pour entraîner un archer
        if player.resources[1] >= 25 and player.resources[2]>=45:  # Vérifie si le joueur a assez de nourriture A MODIFIER
            player.resources[1] -= 25  # Déduit le coût en nourriture A MODIFIER
            player.resources[2] -= 45 # Déduit le coût en nourriture A MODIFIER

            # Trouve une position adjacente disponible
            x = self.position.x
            y = self.position.y
            adj_tiles = [
                (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)
            ]

            for pos in adj_tiles:
                nx, ny = pos
                if 0 <= nx < carte.width and 0 <= ny < carte.height:
                    tile = carte.grid[nx][ny]
                    if tile.terrain_type ==' ':
                        archer = Archer(carte,self.owner, Position(nx, ny))
                        carte.grid[nx][ny].add_unit(archer.type)
                        print(f"Archer spawned at ({nx}, {ny})")
                        return archer

            print("No valid tile to spawn a archer.")
        else:
            print("Not enough resources to spawn a archer.")
        return None
    

class Keep(Building):
    def __init__(self ,name,owner,position,is_busy, cost= [0,35,125], construction_time= 80, HP=800 , size=(1,1), damage=5, range=8):
        super().__init__(name,owner, cost , construction_time , HP , size,position,is_busy)
        self.damage = damage
        self.range = range
    
    def attack(self,ennemy):
        return ennemy.hp

#completer apres 
