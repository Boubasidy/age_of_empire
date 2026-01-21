import pygame
import pygame.fastevent
from models.game_clock import GameClock
from models.combat_service import Combat_Service
from models.map2_5DFusion import Map, player_grid_infos
import os
from models.iaplayer import IAPlayer
from models.building import *
from models.unit import Villager, Swordman
from models.save import save_game, load_game, inventory
from models.event_manager import EventManager, Event
from models.player_manager import * 
from models.combat_service import *
from models.position import * 
from datetime import datetime
from test_interface_menu import * 

# Définir des événements personnalisés
CHECK_COMBAT_EVENT = pygame.USEREVENT + 1  # Vérification des combats
SPAWN_VILLAGER_EVENT = pygame.USEREVENT + 2  # Génération des villageois
SPAWN_SWORDMAN_EVENT = pygame.USEREVENT + 3  # Génération des swordman
SPAWN_HORSEMAN_EVENT = pygame.USEREVENT + 4  # Génération des horseman
SPAWN_ARCHER_EVENT = pygame.USEREVENT + 5  # Génération des archer

BUILD_STABLE_EVENT = pygame.USEREVENT + 6   # Génération des écuries
BUILD_HOUSE_EVENT = pygame.USEREVENT + 7   # Génération des maisons
BUILD_KEEP_EVENT = pygame.USEREVENT + 8   # Génération des Tours
BUILD_ARCHERY_RANGE_EVENT = pygame.USEREVENT + 9   # Génération des Archery
BUILD_BARRACK_EVENT = pygame.USEREVENT + 10   # Génération des Barrack
BUILD_CAMP_EVENT = pygame.USEREVENT + 12 # Génération des Camp
BUILD_FARM_EVENT = pygame.USEREVENT + 13 # Génération des Farm

SEARCH_FOOD_EVENT = pygame.USEREVENT + 11   # Lance la recherche de Food
BUILD_BUILDING = pygame.USEREVENT + 12 # Construire un building 
GLOBAL_EVENT = pygame.USEREVENT + 13 # Construire un building 
PLAYER_MANAGE_EVENT = pygame.USEREVENT + 14 # Construire un building 

# Définir les événements personnalisés
global_events = []  # Liste des événements globaux

from math import sqrt
#fonctions pour affichage terminal 
def afficher_matrice_interactive(combined_map, terminal_x, terminal_y, largeur, hauteur):
    """Affiche la matrice dans le terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')  # Efface le terminal
    terminal_x = max(0, min(terminal_x, len(combined_map) - hauteur))
    terminal_y = max(0, min(terminal_y, len(combined_map[0]) - largeur))

    for ligne in combined_map[terminal_x:terminal_x + hauteur]:
        print(" ".join(str(cel) for cel in ligne[terminal_y:terminal_y + largeur]))
    print("\nUtilisez ZQSD pour naviguer, T pour revenir à l'affichage graphique.")

def combine(carte, units, buildings):
    combined_map = carte.grid
    for unit in units:
        x = int(unit.position.x)
        y = int(unit.position.y)
        #print(x,y)
        combined_map[x][y] = unit.type[0]

    for building in buildings:
        x = int(unit.position.x)
        y = int(unit.position.y)
        combined_map[x][y] = building.Name[0]

    return combined_map

def set_town_centers(map, nb_players, border_offset=30):
    """
    Place les Town Centers symétriquement sur les côtés de la carte, en les éloignant du centre.
    """
    town_centers = []
    map_center_x = map.height // 2
    map_center_y = map.width // 2
    half_players = nb_players // 2  # Pour gérer les symétries

    # Valider que les dimensions permettent le placement avec offset
    if map.height <= 2 * border_offset or map.width <= 2 * border_offset:
        raise ValueError("La carte est trop petite pour placer les Town Centers avec l'offset spécifié.")

    for i in range(half_players):
        while True:
            # Vérifier que la plage est valide avant d'appeler randint
            if border_offset >= map.height - border_offset or border_offset >= map.width - border_offset:
                raise ValueError("L'offset de bordure est trop grand par rapport à la taille de la carte.")

            # Génération aléatoire dans la zone supérieure gauche
            x = randint(border_offset, map.height - border_offset - 1)
            y = randint(border_offset, map_center_y - border_offset)

            if is_valid_town_center_position(x, y, town_centers):
                # Crée le TC pour le joueur actuel
                town_center_1 = place_town_center(map, x, y, PlayerManager.get_player(i+1))

                # Crée le TC symétrique pour un autre joueur dans la zone opposée
                sym_x = map.height - x - 1
                sym_y = map.width - y - 1
                town_center_2 = place_town_center(map, sym_x, sym_y, PlayerManager.get_player(half_players + i+1))
                town_centers.extend([town_center_1, town_center_2])
                if nb_players == 3 :
                    sym_x = map.height - x - 2
                    sym_y = map.width - y - 2
                    town_center_3 = place_town_center(map, sym_x, sym_y, PlayerManager.get_player(half_players + i+1))
                    town_centers.append(town_center_3)
                
                break

    return town_centers



def is_valid_town_center_position(x, y, town_centers, min_distance=10):
    """
    Vérifie si une position est valide pour placer un Town Center.
    """
    for tc in town_centers:
        distance = sqrt((x - tc.position.x) ** 2 + (y - tc.position.y) ** 2)
        if distance < min_distance:
            return False
    return True


def place_town_center(map, x, y, player):
    """
    Place un Town Center à une position donnée pour un joueur spécifique.
    """
    town_center = Town_Center(f"TC", player.id, position=Position(x, y), is_busy=False)
    player.buildings.append(town_center)


    # Marquer les cases du TC et ses extensions
    for dx in range(4):
        for dy in range(4):
            if dx == 0 and dy == 0:  # Case principale
                map.grid[x + dx][y + dy] = Tile('TC', False, Position(x + dx, y + dy), map, building=town_center)
            else:  # Cases secondaires
                map.grid[x + dx][y + dy] = Tile('TC_P', False, Position(x + dx, y + dy), map, belongs_to_building=town_center)

    return map.grid[x][y]  # Retourne la case principale du TC

MINIMAP_WIDTH = 400
MINIMAP_HEIGHT = 400
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 550
SIZE = 60  
TILE_HEIGHT = SIZE // 2
TILE_WIDTH = SIZE

def draw_minimap(screen, carte, players, camera_x, camera_y):
    # Créer une surface pour la minimap avec transparence
    minimap_surface = pygame.Surface((MINIMAP_WIDTH, MINIMAP_HEIGHT), pygame.SRCALPHA)
    minimap_rect = pygame.Rect(
        SCREEN_WIDTH - MINIMAP_WIDTH - 1, 
        SCREEN_HEIGHT - MINIMAP_HEIGHT - 6, 
        MINIMAP_WIDTH, 
        MINIMAP_HEIGHT
    )

    # Ratio pour "réduire" la map en minimap
    scale_x = MINIMAP_WIDTH / (carte.width * TILE_WIDTH)
    scale_y = MINIMAP_HEIGHT / (carte.height * TILE_HEIGHT)

    # Dessiner la carte sur la minimap
    for i in range(carte.height):
        for j in range(carte.width):
            tile = carte.grid[i][j]
            color = (20, 148, 20)  # Couleur par défaut pour les plaines (vert)

            if isinstance(tile, Wood):
                color = (91, 60, 17)  # Couleur pour le wood
            elif isinstance(tile, GoldMine):
                color = (250, 164, 1)  # Couleur pour la goldmine
            elif tile.building:  # Si la tuile est occupée par un bâtiment
                owner_id = tile.building.owner
                if owner_id == 1:
                    color = (0, 0, 255)  # Couleur pour le joueur 1 (bleu)
                elif owner_id == 2:
                    color = (255, 0, 0)  # Couleur pour le joueur 2 (rouge)
                elif owner_id == 3:
                    color = (0, 255, 0)  # Couleur pour le joueur 3 (vert clair)

            # Calcul des coordonnées isométriques pour la minimap (inversion corrigée)
            minimap_x = int((i - j) * TILE_WIDTH * scale_x / 2 + MINIMAP_WIDTH / 2)
            minimap_y = int((i + j) * TILE_HEIGHT * scale_y / 2)

            # Dessiner la tuile sur la minimap
            pygame.draw.polygon(
                minimap_surface,
                color,
                [
                    (minimap_x, minimap_y),
                    (minimap_x + TILE_WIDTH * scale_x / 2, minimap_y + TILE_HEIGHT * scale_y / 2),
                    (minimap_x, minimap_y + TILE_HEIGHT * scale_y),
                    (minimap_x - TILE_WIDTH * scale_x / 2, minimap_y + TILE_HEIGHT * scale_y / 2)
                ]
            )

    # Dessiner les unités sur la minimap
    for player in players:
        for unit in player.units:
            # Calcul des coordonnées isométriques pour les unités (inversion corrigée)
            unit_x = int((unit.position.x - unit.position.y) * TILE_WIDTH * scale_x / 2 + MINIMAP_WIDTH / 2)
            unit_y = int((unit.position.x + unit.position.y) * TILE_HEIGHT * scale_y / 2)
            # Dessiner un cercle pour représenter l'unité
            owner_id = unit.owner
            if owner_id == 1:
                color = (0, 0, 255)  # Couleur pour le joueur 1 (bleu)
            elif owner_id == 2:
                color = (255, 0, 0)  # Couleur pour le joueur 2 (rouge)
            elif owner_id == 3:
                color = (0, 255, 0)  # Couleur pour le joueur 3 (vert clair)
            pygame.draw.circle(minimap_surface, color, (unit_x, unit_y), 3)
            
    camera_minimap_x = int((camera_x * scale_x) + MINIMAP_WIDTH / 2)
    camera_minimap_y = int((camera_y * scale_y))
    camera_width = int(SCREEN_WIDTH * scale_x)
    camera_height = int(SCREEN_HEIGHT * scale_y)

    # Rectangle "caméra" dans les limites de la minimap
    camera_rect = pygame.Rect(
        camera_minimap_x - camera_width // 2, 
        camera_minimap_y - camera_height // 2, 
        camera_width, 
        camera_height
    )
    pygame.draw.rect( # Dessiner un rectangle représentant la position de la caméra
        minimap_surface, 
        (255, 255, 255),  # Couleur blanche pour le rectangle de la caméra
        camera_rect, 
        1  # Épaisseur du rectangle
    )
    
    # Dessiner la minimap sur l'écran
    screen.blit(minimap_surface, (SCREEN_WIDTH - SCREEN_WIDTH // 1, SCREEN_HEIGHT - SCREEN_HEIGHT // 6))
    

#Fonction de minimap cliquable non achevée
"""def handle_minimap_click(event, camera_x, camera_y, carte):
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clic gauche
        print("Clic sur la minimap détecté")  # Débogage : vérifie si le clic est détecté
        mouse_x, mouse_y = event.pos
        minimap_x = SCREEN_WIDTH - MINIMAP_WIDTH - 1
        minimap_y = SCREEN_HEIGHT - MINIMAP_HEIGHT - 6

        if (minimap_x < mouse_x < minimap_x + MINIMAP_WIDTH and
                minimap_y < mouse_y < minimap_y + MINIMAP_HEIGHT):
            print(f"Clic dans la zone de la minimap: ({mouse_x}, {mouse_y})")  # Vérifie la position du clic

            # Conversion des coordonnées de la minimap en coordonnées de la carte
            scale_x = carte.width / MINIMAP_WIDTH
            scale_y = carte.height / MINIMAP_HEIGHT

            map_x = (mouse_x - minimap_x) * scale_x
            map_y = (mouse_y - minimap_y) * scale_y

            # Déplacer la caméra vers la position correspondante sur la carte
            camera_x = map_x * TILE_WIDTH - (SCREEN_WIDTH // 2)
            camera_y = map_y * TILE_HEIGHT - (SCREEN_HEIGHT // 2)

    return camera_x, camera_y"""


# Main program
def main():
    pygame.init()
    # Initialiser fastevent
    pygame.fastevent.init()

 # Dimensions de la fenêtre
    fullscreen= pygame.display.set_mode((0,0),pygame.FULLSCREEN)
    SCREEN_WIDTH, SCREEN_HEIGHT = fullscreen.get_size()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("RTS Simulation - Gestion des événements")

    # Taille configurable
    SIZE = 60  
    TILE_HEIGHT = SIZE // 2
    TILE_WIDTH = SIZE

    # Chronomètre global
    game_clock = GameClock()

    # Initialisation de l'EventManager
    event_manager = EventManager()

    # Création des joueurs
    players = []

    starting_resources = menu_loop()

    print(starting_resources)

    nbr_players = starting_resources[0]
    start_size_map = starting_resources[1]
    start_selected_condition = starting_resources[2]
    start_selected_resources_mode = starting_resources[3]
    save = starting_resources[4]

    map_width = 0
    map_height  = 0
    start_resources={}

    # if save != '':
    #     carte = load_game(os.path.join("src", "data", save))
       
                        
    # else:
    match start_selected_condition:
        case 'Lean':
            start_resources['resources'] = [[50,200,50],[50,200,50],[50,200,50]]
            start_resources['TC'] = 1
            start_resources['Villager'] = 3
        case 'Mean':
            start_resources['resources'] = [[2000,2000,2000],[2000,2000,2000],[2000,2000,2000]]
            start_resources['TC'] = 1
            start_resources['Villager'] = 3
        case 'Marines':
            start_resources['resources'] = [[2000,2000,2000],[2000,2000,2000],[2000,2000,2000]]
            start_resources['TC'] = 3
            start_resources['Villager'] = 15
            start_resources['B'] = 2
            start_resources['S'] = 2
            start_resources['A'] = 2

    match start_size_map:
        case 'Tiny':
            map_width=120
            map_height=120
        case 'Middle':
            map_width=160
            map_height=160
        case 'Large':
            map_width=200
            map_height=200

    # Carte
    if save != '':
        saved_dict = load_game(os.path.join("src", "data", save))
        print(saved_dict)
        carte= saved_dict["map"]
        print(carte)
        players = saved_dict["players"]
        for player in players:
            PlayerManager.register_player(player.id,player)
            player.event_manager=event_manager
    
    else:  
        # Carte
        carte = Map(map_width, map_height)
        
        if start_selected_resources_mode == 'Centrée':
            carte.generate_map(len(players),2)
        else:
            carte.generate_map(len(players),1)

        for i in range(1,nbr_players+1):
            player = IAPlayer("Joueur"+str(i), i , event_manager, carte, "default", start_resources.get('resources')[i-1])
            PlayerManager.register_player(player.id,player)
            players.append(player)


    # Charger les images des ressources
    images = {
        #Nature
        "GM": pygame.image.load(os.path.join("src","ressources","goldmine.png")),
        "Wood": pygame.image.load(os.path.join("src","ressources","wood.png")),
        "Food": pygame.image.load(os.path.join("src","ressources","food.png")),
        " ": pygame.image.load(os.path.join("src","ressources","grass.png")),
        "W": pygame.image.load(os.path.join("src","ressources","tree.png")),
        "F": pygame.image.load(os.path.join("src","ressources","farm.png")),
        "TC_P": None,

        #Blue Team
        "TC_1":pygame.transform.scale(pygame.image.load(os.path.join("src","ressources","Blue_team","tc_blue.png")),(TILE_WIDTH * 4, TILE_HEIGHT * 4)),
        "v_1": pygame.image.load(os.path.join("src","ressources","Blue_team","villager_blue.png")), 
        "s_1": pygame.image.load(os.path.join("src","ressources","Blue_team","swordman_blue.png")), 
        "h_1": pygame.image.load(os.path.join("src","ressources","Blue_team","horseman_blue.png")), 
        "a_1": pygame.image.load(os.path.join("src","ressources","Blue_team","archer_blue.png")), 
        "S_1": pygame.image.load(os.path.join("src","ressources","Blue_team","stable_blue.png")), 
        "Ar_1": pygame.image.load(os.path.join("src","ressources","Blue_team","archery_blue.png")), 
        "B_1": pygame.image.load(os.path.join("src","ressources","Blue_team","barracks_blue.png")), 
        "H_1": pygame.image.load(os.path.join("src","ressources","Blue_team","house_blue.png")), 
        "K_1": pygame.image.load(os.path.join("src","ressources","Blue_team","keep_blue.png")), 
        "C_1": pygame.image.load(os.path.join("src","ressources","Blue_team","camp_blue.png")), 
        
        #Red Team
        "TC_2":pygame.transform.scale(pygame.image.load(os.path.join("src","ressources","Red_team","tc_red.png")),(TILE_WIDTH * 4, TILE_HEIGHT * 4)),
        "v_2": pygame.image.load(os.path.join("src","ressources","Red_team","villager_red.png")), 
        "s_2": pygame.image.load(os.path.join("src","ressources","Red_team","swordman_red.png")), 
        "h_2": pygame.image.load(os.path.join("src","ressources","Red_team","horseman_red.png")), 
        "a_2": pygame.image.load(os.path.join("src","ressources","Red_team","archer_red.png")), 
        "S_2": pygame.image.load(os.path.join("src","ressources","Red_team","stable_red.png")), 
        "Ar_2": pygame.image.load(os.path.join("src","ressources","Red_team","archery_red.png")), 
        "B_2": pygame.image.load(os.path.join("src","ressources","Red_team","barracks_red.png")), 
        "H_2": pygame.image.load(os.path.join("src","ressources","Red_team","house_red.png")), 
        "K_2": pygame.image.load(os.path.join("src","ressources","Red_team","keep_red.png")), 
        "C_2": pygame.image.load(os.path.join("src","ressources","Red_team","camp_red.png")), 
        
        #Green Team
        "TC_3":pygame.transform.scale(pygame.image.load(os.path.join("src","ressources","Green_team","tc_hd_green.png")),(TILE_WIDTH * 4, TILE_HEIGHT * 4)),
        "v_3": pygame.image.load(os.path.join("src","ressources","Green_team","villager_green.png")),
        "s_3": pygame.image.load(os.path.join("src","ressources","Green_team","swordman_green.png")),
        "h_3": pygame.image.load(os.path.join("src","ressources","Green_team","horseman_green.png")),
        "a_3": pygame.image.load(os.path.join("src","ressources","Green_team","archer_green.png")),
        "S_3": pygame.image.load(os.path.join("src","ressources","Green_team","stable_green.png")),
        "Ar_3": pygame.image.load(os.path.join("src","ressources","Green_team","archery_green.png")),
        "B_3": pygame.image.load(os.path.join("src","ressources","Green_team","barracks_green.png")),
        "H_3": pygame.image.load(os.path.join("src","ressources","Green_team","house_green.png")),
        "K_3": pygame.image.load(os.path.join("src","ressources","Green_team","keep_green.png")),
        "C_3": pygame.image.load(os.path.join("src","ressources","Green_team","camp_green.png")),
         
    }

    # Initialisation de la caméra
    camera_x, camera_y = 0, 0
    camera_speed = 60
    is_dragging = False
    drag_start_x, drag_start_y = 0, 0

    #Dimensions de l'affichage terminal ici
    terminal_largeur = 30  # Largeur de la fenêtre affichée
    terminal_hauteur = 30  # Hauteur de la fenêtre affichée
    terminal_x, terminal_y = 0, 0  # Position initiale de la fenêtre


    player1 = players[0]

    # Liste des unités générées
    units = []
    buildings = []
    town_centers_loc = []
    town_centers = []

    if save == "":
        town_centers = set_town_centers(carte,nb_players)
        for tc in town_centers:
            town_centers_loc.append(tc.position)   
    else:
        for i in range(carte.height):
            for j in range(carte.width):
                tile = carte.grid[i][j]
                if tile.building != None:
                    if tile.building.name == "TC":
                        town_centers.append(tile.building)
                        town_centers_loc.append(tile.building.position)

    # Créer un service de combat
    combat_service = Combat_Service(game_clock)
  
    # Configurer les événements
    #pygame.time.set_timer(CHECK_COMBAT_EVENT, 500)  # Vérification des combats toutes les 0.5 secondes
    # pygame.time.set_timer(SPAWN_VILLAGER_EVENT, 50000)  # Génération des villageois toutes les 5 secondes
    # pygame.time.set_timer(SPAWN_SWORDMAN_EVENT, 600000)  # Génération des swordman toutes les 6 secondes
    # pygame.time.set_timer(SPAWN_HORSEMAN_EVENT, 600000)  # Génération des horseman toutes les 6 secondes
    # pygame.time.set_timer(SPAWN_ARCHER_EVENT, 600000)  # Génération des archer toutes les 6 secondes

    # pygame.time.set_timer(BUILD_STABLE_EVENT, 1000000)  # Génération des ecuries toutes les 1 secondes
    # pygame.time.set_timer(BUILD_HOUSE_EVENT, 1000000)  # Génération des ecuries toutes les 1 secondes
    # pygame.time.set_timer(BUILD_KEEP_EVENT, 10000)  # Génération des ecuries toutes les 1 secondes
    # pygame.time.set_timer(BUILD_BARRACK_EVENT, 1000000)  # Génération des ecuries toutes les 1 secondes
    # pygame.time.set_timer(BUILD_ARCHERY_RANGE_EVENT, 1000000)  # Génération des ecuries toutes les 1 secondes

    pygame.time.set_timer(SEARCH_FOOD_EVENT, 1000)  # Les villageois recherchent de la nourriture toutes les 3 secondes
    pygame.time.set_timer(PLAYER_MANAGE_EVENT,1000)
    pygame.time.set_timer(GLOBAL_EVENT, 1000)  

    # Planification initiale d'un événement (exemple : spawn villager)
    #schedule_event(SPAWN_VILLAGER_EVENT, 10, {"player_id": player1.id, "carte": carte, "unit_type": "Villager"})

    # pygame.time.set_timer(SEARCH_FOOD_EVENT, 3000)  # Les villageois recherchent de la nourriture toutes les 3 secondes
    
    # pygame.time.set_timer(DEFEND_EVENT, 10000)  # Défense toutes les 10 secondes

    # mode d'affichage (graphique par  défaut) ici
    dynamic_terminal = False
    affichage = "graphique"
    # Boucle principale
    running = True
    while running:
        for event in pygame.fastevent.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    dynamic_terminal = not dynamic_terminal
                    affichage = "terminal" if dynamic_terminal else "graphique"
            elif event.type == pygame.VIDEORESIZE:
                SCREEN_WIDTH, SCREEN_HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Clic gauche pour déplacer la carte
                    if 0 < event.pos[0] < 720:
                        if 10 < event.pos[1] < 60 and nb_players >= 1:
                            camera_x = (town_centers_loc[0].x  - town_centers_loc[0].y) * SIZE // 2 - camera_x + SCREEN_WIDTH
                            camera_y = (town_centers_loc[0].x  + town_centers_loc[0].y) * SIZE // 2 - camera_y + SCREEN_HEIGHT
                            print("1", event.pos[0], event.pos[1], town_centers_loc[0].x, town_centers_loc[0].y, camera_x, camera_y)
                        if 61 < event.pos[1] < 111 and nb_players >= 2:
                            camera_x = 0
                            camera_y = 0
                            print("2", event.pos[0], event.pos[1])
                        if 112 < event.pos[1] < 162 and nb_players >= 3:
                            camera_x = (town_centers_loc[2].x  - town_centers_loc[2].y) * SIZE
                            camera_y = (town_centers_loc[2].y + town_centers_loc[2].x) * SIZE 
                    is_dragging = True
                    drag_start_x, drag_start_y = event.pos
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    is_dragging = False
            elif event.type == pygame.MOUSEMOTION:
                if is_dragging:
                    dx = event.pos[0] - drag_start_x
                    dy = event.pos[1] - drag_start_y
                    camera_x -= dx
                    camera_y -= dy
                    drag_start_x, drag_start_y = event.pos

            """handle_minimap_click(event, camera_x, camera_y,carte)

            camera_x, camera_y = handle_minimap_click(event, camera_x, camera_y, carte)"""

            # Gestion des déplacements caméra avec clavier
            keys = pygame.key.get_pressed()
            if keys[pygame.K_d]:
                if affichage == "graphique": #ici
                    camera_x += camera_speed
                else:
                    terminal_y += 1
            if keys[pygame.K_q]:
                if affichage == "graphique":
                    camera_x -= camera_speed
                else:
                    terminal_y -= 1
            if keys[pygame.K_z]:
                if affichage == "graphique":
                    camera_y -= camera_speed
                else:
                    terminal_x -= 1
            if keys[pygame.K_s]:
                if affichage == "graphique":
                    camera_y += camera_speed
                else:
                    terminal_x += 1
            if keys[pygame.K_m]:
                running = False


            # tests de sauvegarde 
            if keys[pygame.K_l]:  # Afficher l'état de la partie avec la touche L
                
                save_game(carte, players, filename="src/data/"+f'{datetime.now():%Y-%m-%d_%H-%M-%S%z}'+"_state_file.pkl")
                #load_game("state_file.pkl")
                #running = False
            if keys[pygame.K_i]:  # sauvegarder la partie
                inventory(players)
            if keys[pygame.K_t]:
                dynamic_terminal = not dynamic_terminal
                affichage = "terminal" if dynamic_terminal else "graphique"



            # Gestion des combats
            if event.type == CHECK_COMBAT_EVENT:
                for i in range(len(units)):
                    for j in range(i + 1, len(units)):
                        unit1 = units[i]
                        unit2 = units[j]
                        if unit1.is_alive() and unit2.is_alive():
                            # Vérifier si les unités sont à portée
                            if unit1.position.dist(unit2.position) <= unit1.range:
                                combat_service.attack(unit1, unit2)
                            else:
                                # Déplacer l' unité si elle n'est pas à portée
                                unit1.destination = unit2.position

                            if (unit2.position.dist(unit1.position) <= unit2.range) and unit2.is_alive():
                                combat_service.attack(unit2, unit1)
                            else:
                                # Déplacer l' unité si elle n'est pas à portée
                                unit2.destination = unit1.position
            
            if event.type == SEARCH_FOOD_EVENT:
                # Déplacer toutes les unités
                for player in players:
                    for unit in player.units:
                        if unit.type == "Villager" and unit.destination == None:
                            unit.perform_task()  # Le villageois effectue sa tâche (collecte, dépôt)
                        else:
                            # Autres comportements pour d'autres unités
                            unit.move_step()

            if event.type == PLAYER_MANAGE_EVENT:
                for player in players :
                        res = player.manage_action()
                        if res == False:
                            running = False
                        player.attack_enemy()  

            if event.type == GLOBAL_EVENT:
                # try:
                    event_manager.handle_global_events()
                # except Exception as e:
                #     print(f"[ERROR] Exception handling GLOBAL_EVENT: {e}")

        
        if dynamic_terminal: #ici

            combined_map = combine(carte, units, buildings)
            afficher_matrice_interactive(combined_map, terminal_x, terminal_y, terminal_largeur, terminal_hauteur)
            #pygame.time.delay(100)
        
        else:
            # Dessiner l'écran
            screen.fill((0, 0, 0))

        # Dessiner la carte
            carte.draw_map(screen, images, camera_x, camera_y, SCREEN_WIDTH, SCREEN_HEIGHT)

            draw_minimap(screen, carte, players, camera_x, camera_y)
        
            # Afficher les villageois sur la carte
            # Dessiner les unités de chaque joueur
            for player in players:
                for unit in player.units:
                    iso_x = (unit.position.x - unit.position.y) * TILE_WIDTH // 2 - camera_x + SCREEN_WIDTH // 2
                    iso_y = (unit.position.x + unit.position.y) * TILE_HEIGHT // 2 - camera_y + SCREEN_HEIGHT // 2

                    if isinstance(unit.owner,IAPlayer):
                        sprite_key = f"{unit.type[0].lower()}_{unit.owner.id}"
                    else:
                        sprite_key = f"{unit.type[0].lower()}_{unit.owner}"  # Exemple : 'v_1' pour villager du joueur 1
                    
                    sprite = images.get(sprite_key)
                    if sprite:
                        screen.blit(sprite, (iso_x, iso_y))
            
                offsets = {
                    "GM": (-15, 20),
                    "W": (-70, -100),
                    "TC": (-100,25),  # Ajustez en fonction de la nouvelle taille
                    "B": (-400,20),
                    "S": (-200,150),
                    "Ar": (-250,25),
                    "C": (-200,75),
                    "K": (150,25),
                    "H": (150,150),
                    # Ajoutez ici d'autres types si besoin
                }

                #Afficher building
                for building in player.buildings:
                    iso_x = (building.position.x - building.position.y) * TILE_WIDTH // 2 - camera_x + SCREEN_WIDTH // 2
                    iso_y = (building.position.x + building.position.y) * TILE_HEIGHT // 2 - camera_y + SCREEN_HEIGHT // 2

                    # Determine the player ID and select the appropriate image
                    if building.name == 'F':
                        sprite_key = f"{building.name}"
                    else:       
                        sprite_key = f"{building.name}_{player.id}"  # Generate the key, e.g., "TC_1" for player 1
                    image = images[sprite_key]

                    # Ajuster l'image selon la taille du bâtiment
                    building_width = building.size[0] * TILE_WIDTH
                    building_height = building.size[1] * TILE_HEIGHT
                    scaled_image = pygame.transform.scale(image, (building_width, building_height))

                    if isinstance(building,Town_Center):
                        offset_x, offset_y = offsets.get("TC", (0, 0))
                    elif isinstance(building,Stable):
                        offset_x, offset_y = offsets.get("S", (0, 0))
                    elif isinstance(building,Barrack):
                        offset_x, offset_y = offsets.get("B", (0, 0))
                    elif isinstance(building,Archery_range):
                        offset_x, offset_y = offsets.get("Ar", (0, 0))
                    elif isinstance(building,House):
                        offset_x, offset_y = offsets.get("H", (0, 0))
                    elif isinstance(building,Camp):
                        offset_x, offset_y = offsets.get("C", (0, 0))
                    elif isinstance(building,Keep):
                        offset_x, offset_y = offsets.get("K", (0, 0))
                    else:
                        # Centrer l'image
                        offset_x = (building.size[0] - 1) * TILE_WIDTH // 2.5
                        offset_y = (building.size[1] - 1) * TILE_HEIGHT // 2.5

                    screen.blit(scaled_image, (iso_x + offset_x, iso_y + offset_y))
            font = pygame.font.Font(None, 25) #ici
            y_offset = 10
            for i, player in enumerate(players):
                player_grid_infos(screen, font, player, y_offset, images)
                y_offset += 50  # Décalage vertical entre les lignes

            pygame.display.flip()
            pygame.time.Clock().tick(120)


    pygame.quit()

    
if __name__ == "__main__":
    main()

