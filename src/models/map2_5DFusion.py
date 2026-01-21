from random import *
from math import *
import pygame
import os
import sys
from models.building import *
from models.classTile import *


class Map:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = []
        self.tc_positions = []

    def distance(self, loc1, loc2):
        return sqrt((loc2[0] - loc1[0]) ** 2 + (loc2[1] - loc1[1]) ** 2)

    def create_empty_map(self):
        """Crée une carte vide."""
        for i in range(self.height):
            self.grid.append([])
            for j in range(self.width):
                self.grid[i].append(Tile(' ', True, Position(i, j), self,[]))

    
    def good_random_map(self, max_wood, max_gold, nb_players):
        """Génère une carte avec des ressources réparties."""
        filled_tiles = self.width * self.height
        empty_tiles = filled_tiles - max_wood - max_gold - nb_players
        resources = [' '] * empty_tiles + ['W'] * max_wood + ['GM'] * max_gold  + ['TC'] * nb_players
        shuffle(resources)

        for i in range(self.height):
            for j in range(self.width):
                resource = resources.pop(0)
                if self.grid[i][j].terrain_type == 'TC' or  self.grid[i][j].terrain_type == 'TC_P' :
                    continue
                else:
                    match resource:
                        
                        case 'W':
                            self.grid[i][j] = Wood(Position(i,j),self)
                        case 'GM':
                            self.grid[i][j] = GoldMine(Position(i,j),self)
                        case ' ':
                            self.grid[i][j] = Plain(Position(i,j),self)

    def Gold_in_the_middle (self) :
        """
        Génère une carte avec des plaines, des arbres et accumule toutes les Gold Mines
        dans une zone centrale.
        """
        gold_mine_count = 10
        # Initialiser la grille avec des plaines et des arbres aléatoires
        for y in range(self.height):
            row = []
            for x in range(self.width):
                resources_choice = choices(["  ", "W"], [99, 1]) # pour retirer le type list
                if resources_choice[0] == " ":
                    self.grid[y][x] = Tile(resources_choice[0], False, Position(y,x) ,self, [])
                    
                if resources_choice[0] == "W":
                    self.grid[y][x] = Wood(Position(y,x) ,self,150, [])
               

        # Définir la zone centrale
        center_width = max(3, self.width // 4)  # Taille minimale du carré central
        center_height = max(3, self.height // 4)
        center_x_start = (self.width - center_width) // 2
        center_y_start = (self.height - center_height) // 2

        # Ajouter des Gold Mines dans la zone centrale
        gold_added = 0
        for y in range(center_y_start, center_y_start + center_height):
            for x in range(center_x_start, center_x_start + center_width):
                if gold_added < gold_mine_count:
                    self.grid[y][x] = GoldMine( Position(y,x) ,self,150, [])
                    gold_added += 1

        print(f"Génération terminée : {gold_added} Gold Mines placées au centre.")
                  
    def generate_map(self, nb_players,game_mode):
        """Crée une carte complète."""
        self.create_empty_map()
        
        if game_mode == 1 :
            self.good_random_map( 400, 15, nb_players)
        
        if game_mode == 2 :
            self.Gold_in_the_middle()
     
      
    # def get_town_centers(self,owner_id):
    #     """Retourne la liste des tiles contenant des Town Centers."""
    #     town_centers = []
    #     owner = self.get_player_by_owner_id(owner_id)
    #     for building in owner.buildings:
    #         if isinstance(building, Town_Center):
    #             town_centers.append(building)
    #     return town_centers
    
    #def get_buildings_from_player(self, player:IAPlayer):
        # """Retourne la liste des tiles contenant des buildings du joueur en question"""
        # res = []
        # for building in self.buildings:
        #     if building.owner == player.id:
        #         res.append(building)
        # return res
    
    def get_camp(self,owner_id):
        """TEST POUR LE DEVELOPEMENT Retourne la liste des tiles contenant des camps"""
        camps = []
        owner = self.get_player_by_owner_id(owner_id)
        for building in owner.buildings:
                if isinstance(building, Camp):
                    camps.append(building)
        return camps
    
    def place_building_on_map(building, carte):
        x, y = building.position.x, building.position.y
        for dx in range(building.size[0]):  # Largeur du bâtiment
            for dy in range(building.size[1]):  # Hauteur du bâtiment
                nx, ny = x + dx, y + dy
                if 0 <= nx < carte.width and 0 <= ny < carte.height:
                    tile = carte.grid[nx][ny]
                    tile.terrain_type = building.name if (dx, dy) == (0, 0) else "B_P"  # Case principale et cases secondaires
                    tile.is_traversable = False
                    if(dx,dy) ==(0,0):
                        tile.building = building
                    else:
                        tile.belongs_to_building = building

    def place_unit_on_map(unit, carte):
        if unit != None:
            x, y = unit.position.x, unit.position.y
            if 0 <= x < carte.width and 0 <= y < carte.height:
                tile = carte.grid[x][y]
                tile.units.append(unit)


    def draw_map(self, screen, images, camera_x, camera_y, window_width, window_height):
        TILE_WIDTH = 60
        TILE_HEIGHT = TILE_WIDTH // 2

        offsets = {
            "GM": (-15, 20),
            "W": (-70, -95),
            # Ajoutez ici d'autres types si besoin
        }

        for i in range(self.height):
            for j in range(self.width):
                tile = self.grid[i][j]
                terrain_type = tile.terrain_type

                iso_x = (i - j) * TILE_WIDTH // 2 - camera_x + window_width // 2
                iso_y = (i + j) * TILE_HEIGHT // 2 - camera_y + window_height // 2

                offset_x, offset_y = offsets.get(terrain_type, (0, 0))

                # Ne pas dessiner les bâtiments des joueurs
                if terrain_type in ["B_P", "TC_P"]:
                    continue
                else:
                    screen.blit(images.get(terrain_type, images[" "]), (iso_x + offset_x, iso_y + offset_y))

                    # Debug : Affichage des coordonnées (i, j) en texte
                    #font = pygame.font.Font(None, 24)
                    #coords_text = font.render(f"{i},{j}", True, (255, 255, 255))
                    #screen.blit(coords_text, (iso_x, iso_y))

def player_grid_infos(screen, font, player, y, images): #ici
    # Couleurs et styles
    bg_color = (139, 69, 19)  # Couleur marron boisée pour les rectangles
    border_color = (218, 165, 32)  # Couleur dorée pour les bordures
    text_color = (255, 255, 240)  # Couleur blanc cassé pour le texte
    icon_size = (30,30)
    food = pygame.transform.scale(images["Food"], icon_size)
    wood = pygame.transform.scale(images["Wood"], icon_size)
    gold = pygame.transform.scale(images["GM"], icon_size)

    for i in range(6):
        x = i * 120
        pygame.draw.rect(screen, bg_color, (x, y, 120, 50))
        pygame.draw.rect(screen, border_color, (x, y, 120, 50), 3)

        if i == 3:
            screen.blit(food, (x + 10, y + 5))
            text = font.render(f"{player.resources[0]}", True, text_color)
        elif i == 4:
            screen.blit(wood, (x + 10, y + 5))
            text = font.render(f"{player.resources[1]}", True, text_color)
        elif i == 5:
            screen.blit(gold, (x + 10, y + 5))
            text = font.render(f"{player.resources[2]}", True, text_color)
        else:
            match i:
                case 0:
                    text = font.render(f"Player {player.id}", True, text_color)
                case 1:
                    text = font.render(f"{len(player.units)} unit(s)", True, text_color)
                case 2:
                    text = font.render(f"{len(player.buildings)} building(s)", True, text_color)
        
        if i in [3, 4, 5]:
            text_rect = text.get_rect(midleft=(x + 40, y + 25))
        else:
            text_rect = text.get_rect(center=(x + 60, y + 25)) 
        screen.blit(text, text_rect)