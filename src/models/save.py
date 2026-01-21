import pickle
from datetime import datetime
import webbrowser #ici
import os
import subprocess

def save_game(map, players, filename="src/data/"+f'{datetime.now():%Y-%m-%d_%H-%M-%S%z}'+"_state_file.pkl"):
    game_state = {
        "map": map,
        "players": players
    }
    with open(filename, "wb") as f:
        pickle.dump(game_state, f)
    print(f"L'état du jeu a été sauvegardé dans {filename}.")

def load_game(state_file):
    with open(state_file, 'rb') as f:
        game = pickle.load(f)
    return game

def inventory(players):
    # Récupérer les informations pour chaque joueur
    player_data = []
    for player in players:
        num_units = len(player.units)
        num_buildings = len(player.buildings)
        food, wood, gold = player.resources  # Supposons que resources est une liste [food, wood, gold]

        # Compter les unités par type
        unit_counts = {}
        for unit in player.units:
            unit_type = unit.get_unit_type()  # Assurez-vous que cette méthode existe
            unit_counts[unit_type] = unit_counts.get(unit_type, 0) + 1

        # Compter les bâtiments par type
        building_counts = {}
        for building in player.buildings:
            building_type = building.name  # Assurez-vous que cette propriété existe
            building_counts[building_type] = building_counts.get(building_type, 0) + 1

        player_data.append({
            "name": player.name,
            "num_units": num_units,
            "unit_counts": unit_counts,
            "num_buildings": num_buildings,
            "building_counts": building_counts,
            "food": food,
            "wood": wood,
            "gold": gold
        })

    # Génération du contenu HTML
    html_template = f"""<!DOCTYPE html>
    <html>
    <head>
        <title>Inventory</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: center; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h2>Inventory</h2>
        <table>
            <tr>
                <th>Player</th>
                <th>Number of Units</th>
                <th>Units</th>
                <th>Number of Buildings</th>
                <th>Buildings</th>
                <th>Food</th>
                <th>Wood</th>
                <th>Gold</th>
            </tr>"""

    # Ajouter les données des joueurs au tableau
    for data in player_data:
        unit_details = ", ".join(f"{unit} : {count}" for unit, count in data['unit_counts'].items())
        building_details = ", ".join(f"{building} : {count}" for building, count in data['building_counts'].items())
        
        html_template += f"""
            <tr>
                <td>{data['name']}</td>
                <td>{data['num_units']}</td>
                <td>{unit_details}</td>
                <td>{data['num_buildings']}</td>
                <td>{building_details}</td>
                <td>{data['food']}</td>
                <td>{data['wood']}</td>
                <td>{data['gold']}</td>
            </tr>"""

    html_template += """
        </table>
    </body>
    </html>
    """

    parent_folder = os.path.abspath(os.path.join(os.getcwd(), "."))
    file_path = os.path.join(parent_folder, "inventory.html")

    # Écriture dans un fichier HTML
    with open('inventory.html', 'w') as f:
        f.write(html_template)
    
    # Ouverture de la page HTML dans le navigateur
    try:
        # Commande pour ouvrir avec Firefox
        # Remplacez le chemin par celui de votre système
        subprocess.run(["C:/Program Files/Mozilla Firefox/firefox.exe", f"file:///{file_path}"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de l'ouverture de Firefox : {e}")