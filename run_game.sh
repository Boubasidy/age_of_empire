#!/bin/bash

ENV_NAME="pygame-env"

# 1. Créer l'environnement s'il n'existe pas
if [ ! -d "$ENV_NAME" ]; then
    echo "Création de l'environnement virtuel..."
    python3 -m venv $ENV_NAME
fi

# 2. Activer l'environnement
source $ENV_NAME/bin/activate

# 3. Mettre pip à jour
pip install --upgrade pip

# 4. Installer pygame
pip install pygame

# 5. Lancer le jeu
python ./src/main.py

