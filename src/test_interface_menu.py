import pygame
import sys
from models.interface_menu import Menu
import os
from main import load_game

# Initialisation de Pygame
pygame.init()

# Couleurs
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Taille de la fenêtre

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
screen_width , screen_height = screen.get_size() 
pygame.display.set_caption("Age of Empires Menu")

# Charger les fonds d'écran pour les deux pages
background_image_home = pygame.image.load(os.path.join("src","ressources", "background_home.jpg"))
background_image_home = pygame.transform.scale(background_image_home, (screen_width, screen_height))

background_image_menu = pygame.image.load(os.path.join("src","ressources","background_menu.jpg"))
background_image_menu = pygame.transform.scale(background_image_menu, (screen_width, screen_height))

background_image_load = pygame.image.load(os.path.join("src", "ressources", "background_menu.jpg"))
background_image_load = pygame.transform.scale(background_image_load, (screen_width, screen_height))

# Charger et jouer la musique de fond
# pygame.mixer.init()  # Initialisation du mixer pour gérer le son
# music_path = os.path.join("src","ressources", "musique_fond.wav")
# pygame.mixer.music.load(music_path)
# pygame.mixer.music.play(-1)  # Jouer en boucle (-1 pour répéter indéfiniment)
# pygame.mixer.music.set_volume(0.5)  # Ajuster le volume (facultatif, entre 0.0 et 1.0)

# Police
font_title = pygame.font.SysFont(None, 100)  # Grande police pour le titre
font_normal = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 20)
font_name_game = pygame.font.SysFont(None, 130)
font_name_launch = pygame.font.SysFont(None, 50)

# Fonction pour dessiner du texte sur l'écran
def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect()
    textrect.topleft = (x, y)
    surface.blit(textobj, textrect)

def draw_text_button(text, font, color, surface, x, y):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect()
    textrect.topleft = (x, y)
    surface.blit(textobj, textrect)
    return textrect  # Retourner le rect pour la détection de clics

# Fonction pour récupérer les sauvegardes
def get_save_files(directory="src/data"):
    """Récupère la liste des fichiers de sauvegarde dans un répertoire."""
    try:
        return [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
    except FileNotFoundError:
        return []
    
# Créer une instance du menu
menu = Menu()

# Variables du menu
nb_players = 2  # Valeur initiale du nombre de joueurs
map_sizes = {'Tiny': (120, 120), 'Middle': (240, 240), 'Large': (480, 480)}
selected_map_size = 'Tiny'  # Taille de la carte par défaut
starting_conditions = ['Lean', 'Mean', 'Marines']  # Conditions possibles
selected_condition = 'Lean'  # Condition par défaut
resource_generation_modes = ['Centrée', 'Aléatoire']  # Modes possibles
selected_resource_mode = 'Centrée'  # Mode par défaut


# État pour déterminer quelle page est affichée
current_page = "home"  # On commence par l'écran d'accueil

# Fonction pour afficher la liste des sauvegardes avec scrolling et sélection
def draw_save_list(screen, saves, x, y, start_index, selected_index, max_display=20):
    """Affiche une liste de sauvegardes avec une limite, un défilement et un fond pour la sélection."""
    draw_text("Sauvegardes disponibles :", font_normal, WHITE, screen, x, y)

    end_index = min(start_index + max_display, len(saves))  # Limiter les sauvegardes affichées
    for i in range(start_index, end_index):
        if i == selected_index:
            pygame.draw.rect(screen, BLUE, (x, y + (i - start_index + 1) * 25, 200, 25))  # Fond bleu pour la sauvegarde sélectionnée
        draw_text(saves[i], font_small, WHITE, screen, x + 5, y + (i - start_index + 1) * 25)

    # Flèches haut/bas pour le scrolling
    if start_index > 0:  # Flèche vers le haut
        pygame.draw.polygon(screen, WHITE, [(x + 220, y + 10), (x + 230, y), (x + 240, y + 10)])
    if end_index < len(saves):  # Flèche vers le bas
        pygame.draw.polygon(screen, WHITE, [(x + 220, y + (max_display + 1) * 25 - 10), (x + 230, y + (max_display + 1) * 25), (x + 240, y + (max_display + 1) * 25 - 10)])

    return pygame.Rect(x + 220, y, 20, 20), pygame.Rect(x + 220, y + (max_display + 1) * 25 - 20, 20, 20)

# Fonction pour dessiner le bouton de lancement de la partie



# Fonction pour la boucle du menu principal
def menu_loop():
    global nb_players, selected_map_size, selected_condition, current_page, selected_resource_mode

    running = True

    # Rectangles pour les conditions de départ
    condition_rects = {
        'Lean': pygame.Rect(40, 220, 140, 40),
        'Mean': pygame.Rect(190, 220, 140, 40),
        'Marines': pygame.Rect(340, 220, 140, 40)
    }
    
    resource_mode_rects = {
        'Centrée': pygame.Rect(40, 575, 140, 40),
        'Aléatoire': pygame.Rect(190, 575, 140, 40)
    }


    start_button_rect = pygame.Rect(200, 700, 200, 50)  # Bouton "Lancer la partie"
    home_start_button_rect = pygame.Rect(400, 500, 400, 100)  # Bouton "Démarrer le jeu" sur l'accueil
    load_button_rectan = pygame.Rect(850, 700, 600, 40)  # Bouton "Ch
    
     # Liste des sauvegardes
    saves = get_save_files()
    selected_index = None  # Index de la sauvegarde sélectionnée
    scroll_index = 0  # Indice de départ pour le défilement des sauvegardes
    load_button_clicked = False  # Indicateur pour empêcher la désélection après un clic sur le bouton

    while running:
        screen.fill(WHITE)  # Effacer l'écran avec un fond blanc
        
        # Gestion des événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Si on est sur l'écran d'accueil
            if current_page == "home":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if 400 <= event.pos[0] <= 800 and 500 <= event.pos[1] <= 600:
                        current_page = "menu"  # Passer à la page du menu
                   
            # Si on est sur l'écran de configuration du jeu
            elif current_page == "menu":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    load_button_clicked = False  # Réinitialiser l'état du bouton
                    print(event)

                    if 300 <= event.pos[0] <= 360 and 20 <= event.pos[1] <= 60:
                        if nb_players < 3 :
                            nb_players += 1  # Augmenter le nombre de joueurs
                    elif 370 <= event.pos[0] <= 430 and 20 <= event.pos[1] <= 60 and nb_players > 1:
                        nb_players -= 1  # Diminuer le nombre de joueurs
                    
                    # Sélection de la taille de la carte
                    if 40 <= event.pos[0] <= 160 and 400 <= event.pos[1] <= 440:
                        selected_map_size = 'Tiny'
                    elif 170 <= event.pos[0] <= 290 and 400 <= event.pos[1] <= 440:
                        selected_map_size = 'Middle'
                    elif 300 <= event.pos[0] <= 420 and 400 <= event.pos[1] <= 440:
                        selected_map_size = 'Large'

                    # Sélection des conditions de départ
                    for condition, rect in condition_rects.items():
                        if rect.collidepoint(event.pos):
                            selected_condition = condition

                    for mode , rect in resource_mode_rects.items():
                        if rect.collidepoint(event.pos):
                            selected_resource_mode = mode

                    # Bouton "Lancer la partie"
                    if start_button_rect.collidepoint(event.pos):
                        #print(f"La partie commence avec {nb_players} joueurs, carte {selected_map_size}, condition {selected_condition} !")
                        return (nb_players,selected_map_size,selected_condition,selected_resource_mode,'')

                    # Gestion des flèches de scrolling
                    arrow_up_rect, arrow_down_rect = draw_save_list(screen, saves, 900, 20, scroll_index, selected_index)
                    if arrow_up_rect.collidepoint(event.pos) and scroll_index > 0:
                        scroll_index -= 1
                    elif arrow_down_rect.collidepoint(event.pos) and scroll_index + 20 < len(saves):
                        scroll_index += 1

                    # Gestion de la sélection des sauvegardes
                    clicked_on_save = False
                    for i in range(scroll_index, min(scroll_index + 20, len(saves))):
                        if 900 <= event.pos[0] <= 1100 and 20 + (i - scroll_index + 1) * 25 <= event.pos[1] <= 20 + (i - scroll_index + 2) * 25:
                            if selected_index == i:
                                selected_index = None  # Désélectionner si la sauvegarde est déjà sélectionnée
                            else:
                                selected_index = i  # Sélectionner une sauvegarde
                            clicked_on_save = True
                            break

                    """if not clicked_on_save or not load_button_rectan.collidepoint(event.pos):
                        selected_index = None  # Désélectionner si l'utilisateur clique à l'extérieur
                    """
                    print(load_button_rectan.collidepoint(event.pos))

                    if selected_index is not None:
                        # Bouton "Lancer avec cette sauvegarde"
                        if load_button_rectan.collidepoint(event.pos):
                            print(f"Lancement de la partie avec la sauvegarde : {saves[selected_index]}")
                            load_button_clicked = True  # Empêcher la désélection de la sauvegarde après un clic
                            return(nb_players,selected_map_size,selected_condition,selected_resource_mode,saves[selected_index])
                        
        # Affichage de l'écran d'accueil
        if current_page == "home":
            screen.blit(background_image_home, (0, 0))  # Fond d'écran de l'accueil
            draw_text("Age of Empires", font_name_game, BLACK, screen, 275, 25)  # Titre du jeu
            draw_text("Démarrer le jeu", font_title, WHITE, screen, 350, 550)

        # Affichage de l'écran de configuration du jeu
        elif current_page == "menu":
            screen.blit(background_image_menu, (0, 0))  # Fond d'écran du menu

            # Afficher le nombre de joueurs
            draw_text(f"Nombre de joueurs : {nb_players}", font_normal, WHITE, screen, 20, 20)
            draw_text("+", font_normal, WHITE, screen, 300, 20)
            draw_text("-", font_normal, WHITE, screen, 370, 20)

            # Afficher la taille de la carte et les options
            draw_text("Taille de la carte:", font_normal, WHITE, screen, 20, 355)
            pygame.draw.rect(screen, RED if selected_map_size == 'Tiny' else BLACK, (40, 405, 120, 40))
            draw_text("Tiny", font_normal, WHITE, screen, 60, 415)
            pygame.draw.rect(screen, RED if selected_map_size == 'Middle' else BLACK, (170, 405, 120, 40))
            draw_text("Middle", font_normal, WHITE, screen, 190, 415)
            pygame.draw.rect(screen, RED if selected_map_size == 'Large' else BLACK, (300, 405, 120, 40))
            draw_text("Large", font_normal, WHITE, screen, 320, 415)

            # Afficher les conditions de départ
            draw_text("Conditions de départ:", font_normal, WHITE, screen, 20, 180)
            for condition, rect in condition_rects.items():
                color = RED if selected_condition == condition else BLACK
                pygame.draw.rect(screen, color, rect)
                draw_text(condition, font_normal, WHITE, screen, rect.x + 10, rect.y + 10)


            # Afficher l'option de génération des ressources
            draw_text("Génération des ressources:", font_normal, WHITE, screen, 20, 530)
            for mode, rect in resource_mode_rects.items():
                color = RED if selected_resource_mode == mode else BLACK
                pygame.draw.rect(screen, color, rect)
                draw_text(mode, font_normal, WHITE, screen, rect.x + 10, rect.y + 10)

                
            # Bouton "Lancer la partie"
            draw_text_button("Lancer la partie !", font_name_launch, WHITE, screen, 200, 700)

            # Afficher les sauvegardes
            arrow_up_rect, arrow_down_rect = draw_save_list(screen, saves, 900, 20, scroll_index, selected_index)

            draw_text_button("Lancer la partie avec la sauvegarde !", font_name_launch, WHITE, screen, 850, 700)
            
            
       
        # Mettre à jour l'affichage
        pygame.display.flip()
        pygame.time.Clock().tick(30)

