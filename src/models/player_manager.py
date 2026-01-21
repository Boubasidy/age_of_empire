class PlayerManager:
    """
    Gestionnaire pour mapper les IDs des joueurs à leurs instances.
    """
    _players = {}  # Dictionnaire global {id: Player instance}

    @classmethod
    def register_player(cls, player_id, player_instance):
        cls._players[player_id] = player_instance

    @classmethod
    def get_player(cls, player_id):
        return cls._players.get(player_id)

    @classmethod
    def get_all_players(cls):
        return cls._players.values()