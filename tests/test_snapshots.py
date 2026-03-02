"""Tests using snapshot testing with Syrupy."""

import pytest
from syrupy.assertion import SnapshotAssertion
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.models.battle import Battle, BattleTurn


class TestPokemonSnapshots:
    """Test suite for Pokemon data using snapshots."""

    def test_pokemon_detail_response_snapshot(
        self, 
        client, 
        test_db, 
        mock_pokemon_pikachu,
        snapshot: SnapshotAssertion
    ):
        """Test that Pokemon detail API response matches snapshot.
        
        This test demonstrates snapshot testing by:
        1. Adding a Pokemon to the database
        2. Fetching it via the API endpoint
        3. Comparing the entire response to a saved snapshot
        
        On first run, this creates a snapshot file.
        On subsequent runs, it compares against the snapshot.
        If the response changes, the test will fail and show the diff.
        """
        # Add Pikachu to database
        test_db.add(mock_pokemon_pikachu)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        
        # Fetch Pokemon via API
        response = client.get("/pokemon/pikachu")
        
        # Assert response status
        assert response.status_code == 200
        
        # Get response data
        data = response.json()
        
        # Snapshot assertion - compares entire response structure
        assert data == snapshot
        
        # The snapshot will capture:
        # - Pokemon ID, name, height, weight, base_experience
        # - All stats (hp, attack, defense, special-attack, special-defense, speed)
        # - All types
        # - All abilities
        # - Sprite URL
        # - Total stats
        # - Moves (if any)


class TestBattleSnapshots:
    """Test suite for battle data using snapshots."""

    def test_battle_history_response_snapshot(
        self,
        client,
        test_db,
        mock_pokemon_pikachu,
        mock_pokemon_charmander,
        mock_move_thunderbolt,
        mock_move_ember,
        snapshot: SnapshotAssertion
    ):
        """Test that battle history API response matches snapshot.
        
        This test creates a complete battle scenario and verifies
        the entire response structure matches the snapshot.
        """
        # Add Pokemon to database
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)
        
        # Add moves
        test_db.add(mock_move_thunderbolt)
        test_db.add(mock_move_ember)
        test_db.commit()
        
        # Create a battle
        battle = Battle(
            pokemon1_id=mock_pokemon_pikachu.id,
            pokemon2_id=mock_pokemon_charmander.id,
            winner_id=mock_pokemon_pikachu.id,
            loser_id=mock_pokemon_charmander.id,  # Add loser_id
            total_turns=3,
            battle_type="turn-based"
        )
        test_db.add(battle)
        test_db.commit()
        test_db.refresh(battle)
        
        # Add battle turns
        turn1 = BattleTurn(
            battle_id=battle.id,
            turn_number=1,
            attacker_id=mock_pokemon_pikachu.id,
            defender_id=mock_pokemon_charmander.id,
            move_id=mock_move_thunderbolt.id,
            damage_dealt=45,
            is_critical=False,
            type_effectiveness=2.0,
            defender_hp_remaining=55
        )
        turn2 = BattleTurn(
            battle_id=battle.id,
            turn_number=2,
            attacker_id=mock_pokemon_charmander.id,
            defender_id=mock_pokemon_pikachu.id,
            move_id=mock_move_ember.id,
            damage_dealt=20,
            is_critical=False,
            type_effectiveness=1.0,
            defender_hp_remaining=80
        )
        turn3 = BattleTurn(
            battle_id=battle.id,
            turn_number=3,
            attacker_id=mock_pokemon_pikachu.id,
            defender_id=mock_pokemon_charmander.id,
            move_id=mock_move_thunderbolt.id,
            damage_dealt=55,
            is_critical=True,
            type_effectiveness=2.0,
            defender_hp_remaining=0
        )
        test_db.add_all([turn1, turn2, turn3])
        test_db.commit()
        
        # Fetch battle history via API
        response = client.get("/battles/pikachu")

        # Assert response status
        assert response.status_code == 200

        # Get response data
        data = response.json()

        # Remove dynamic timestamp fields before snapshot comparison
        # The battle_date will be different every time the test runs
        if "battles" in data:
            for battle in data["battles"]:
                if "battle_date" in battle:
                    del battle["battle_date"]

        # Snapshot assertion - compares entire battle history structure (excluding timestamps)
        assert data == snapshot
        
        # The snapshot will capture:
        # - Pokemon details (id, name, sprite_url)
        # - Battle statistics (total_battles, wins, losses, win_rate)
        # - All battles with complete turn-by-turn data
        # - Move information for each turn
        # - Damage calculations and effectiveness


class TestModelSnapshots:
    """Test suite for database models using snapshots."""

    def test_pokemon_model_serialization_snapshot(
        self,
        test_db,
        mock_pokemon_pikachu,
        snapshot: SnapshotAssertion
    ):
        """Test that Pokemon model serialization matches snapshot.
        
        This test verifies the structure of a Pokemon object
        when converted to a dictionary format.
        """
        # Add Pokemon to database
        test_db.add(mock_pokemon_pikachu)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)

        # Create a dictionary representation of the Pokemon
        pokemon_dict = {
            "id": mock_pokemon_pikachu.id,
            "name": mock_pokemon_pikachu.name,
            "height": mock_pokemon_pikachu.height,
            "weight": mock_pokemon_pikachu.weight,
            "base_experience": mock_pokemon_pikachu.base_experience,
            "stats": [
                {
                    "stat_name": stat.stat_name,
                    "base_stat": stat.base_stat,
                    "effort": stat.effort
                }
                for stat in sorted(mock_pokemon_pikachu.stats, key=lambda s: s.stat_name)
            ],
            "types": [
                {
                    "type_name": ptype.type_name,
                    "slot": ptype.slot
                }
                for ptype in sorted(mock_pokemon_pikachu.types, key=lambda t: t.slot)
            ],
            "abilities": [
                {
                    "ability_name": ability.ability_name,
                    "is_hidden": ability.is_hidden,
                    "slot": ability.slot
                }
                for ability in sorted(mock_pokemon_pikachu.abilities, key=lambda a: a.slot)
            ]
        }

        # Snapshot assertion - compares Pokemon structure
        assert pokemon_dict == snapshot

        # The snapshot will capture the complete Pokemon model structure
        # including all relationships (stats, types, abilities)

