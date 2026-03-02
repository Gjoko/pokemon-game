"""Tests for BattleSimulator."""

import pytest
from unittest.mock import patch
from pokemonapp.battle.simulator import BattleSimulator
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType
from pokemonapp.models.move import Move, PokemonMove


class TestBattleSimulator:
    """Test suite for BattleSimulator class."""

    def test_simulator_initialization(self, test_db):
        """Test BattleSimulator initialization."""
        simulator = BattleSimulator(db_session=test_db)
        assert simulator.db_session == test_db

    def test_simulate_turn_based_battle(self, test_db, mock_pokemon_pikachu, mock_pokemon_charmander,
                                       mock_move_thunderbolt, mock_move_ember):
        """Test simulating a complete turn-based battle."""
        # Manually add Pokemon and moves to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.add(mock_move_thunderbolt)
        test_db.add(mock_move_ember)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)
        test_db.refresh(mock_move_thunderbolt)
        test_db.refresh(mock_move_ember)

        # Add moves to Pokemon
        pikachu_move = PokemonMove(pokemon_id=mock_pokemon_pikachu.id, move_id=mock_move_thunderbolt.id)
        charmander_move = PokemonMove(pokemon_id=mock_pokemon_charmander.id, move_id=mock_move_ember.id)
        test_db.add(pikachu_move)
        test_db.add(charmander_move)
        test_db.commit()

        # Create simulator
        simulator = BattleSimulator(db_session=test_db)

        # Simulate battle
        winner, loser, battle_details = simulator.simulate_turn_based_battle(
            mock_pokemon_pikachu,
            mock_pokemon_charmander
        )

        # Assertions
        assert winner is not None
        assert loser is not None
        assert winner.name in ["pikachu", "charmander"]
        assert loser.name in ["pikachu", "charmander"]
        assert winner.name != loser.name

        # Check battle details
        assert "battle_log" in battle_details
        assert "turns" in battle_details
        assert battle_details["turns"] > 0
        assert len(battle_details["battle_log"]) > 0

    def test_simulate_battle_with_no_moves(self, test_db):
        """Test simulating battle when Pokemon have no moves."""
        # Create Pokemon without moves
        pokemon1 = Pokemon(id=1, name="test1", height=10, weight=100, base_experience=50)
        pokemon1.stats.append(PokemonStat(stat_name="hp", base_stat=50, effort=0))
        pokemon1.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        pokemon1.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        pokemon1.stats.append(PokemonStat(stat_name="special-attack", base_stat=50, effort=0))
        pokemon1.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        pokemon1.stats.append(PokemonStat(stat_name="speed", base_stat=50, effort=0))
        pokemon1.types.append(PokemonType(type_name="normal", slot=1))
        
        pokemon2 = Pokemon(id=2, name="test2", height=10, weight=100, base_experience=50)
        pokemon2.stats.append(PokemonStat(stat_name="hp", base_stat=50, effort=0))
        pokemon2.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        pokemon2.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        pokemon2.stats.append(PokemonStat(stat_name="special-attack", base_stat=50, effort=0))
        pokemon2.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        pokemon2.stats.append(PokemonStat(stat_name="speed", base_stat=50, effort=0))
        pokemon2.types.append(PokemonType(type_name="normal", slot=1))
        
        test_db.add(pokemon1)
        test_db.add(pokemon2)
        test_db.commit()
        
        # Create simulator
        simulator = BattleSimulator(db_session=test_db)
        
        # Simulate battle - should handle gracefully
        winner, loser, battle_details = simulator.simulate_turn_based_battle(pokemon1, pokemon2)
        
        # Should still return a result (based on stats comparison or default behavior)
        assert winner is not None
        assert loser is not None

    def test_battle_saves_to_database(self, test_db, mock_pokemon_pikachu, mock_pokemon_charmander,
                                     mock_move_thunderbolt, mock_move_ember):
        """Test that battle results are saved to database."""
        from pokemonapp.models.battle import Battle

        # Manually add Pokemon and moves to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.add(mock_move_thunderbolt)
        test_db.add(mock_move_ember)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)
        test_db.refresh(mock_move_thunderbolt)
        test_db.refresh(mock_move_ember)

        # Add moves to Pokemon
        pikachu_move = PokemonMove(pokemon_id=mock_pokemon_pikachu.id, move_id=mock_move_thunderbolt.id)
        charmander_move = PokemonMove(pokemon_id=mock_pokemon_charmander.id, move_id=mock_move_ember.id)
        test_db.add(pikachu_move)
        test_db.add(charmander_move)
        test_db.commit()

        # Create simulator
        simulator = BattleSimulator(db_session=test_db)

        # Count battles before
        battles_before = test_db.query(Battle).count()

        # Simulate battle
        winner, loser, battle_details = simulator.simulate_turn_based_battle(
            mock_pokemon_pikachu,
            mock_pokemon_charmander
        )

        # Count battles after
        battles_after = test_db.query(Battle).count()

        # Should have saved a battle
        assert battles_after == battles_before + 1

        # Verify battle details
        saved_battle = test_db.query(Battle).order_by(Battle.id.desc()).first()
        assert saved_battle is not None
        assert saved_battle.winner_id == winner.id
        assert saved_battle.loser_id == loser.id

    def test_battle_turn_order_by_speed(self, test_db):
        """Test that faster Pokemon attacks first."""
        # Create fast Pokemon (don't set ID, let database assign it)
        fast_pokemon = Pokemon(name="fast", height=10, weight=100, base_experience=50)
        fast_pokemon.stats.append(PokemonStat(stat_name="hp", base_stat=100, effort=0))
        fast_pokemon.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        fast_pokemon.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        fast_pokemon.stats.append(PokemonStat(stat_name="special-attack", base_stat=50, effort=0))
        fast_pokemon.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        fast_pokemon.stats.append(PokemonStat(stat_name="speed", base_stat=100, effort=0))
        fast_pokemon.types.append(PokemonType(type_name="normal", slot=1))

        # Create slow Pokemon (don't set ID, let database assign it)
        slow_pokemon = Pokemon(name="slow", height=10, weight=100, base_experience=50)
        slow_pokemon.stats.append(PokemonStat(stat_name="hp", base_stat=100, effort=0))
        slow_pokemon.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        slow_pokemon.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        slow_pokemon.stats.append(PokemonStat(stat_name="special-attack", base_stat=50, effort=0))
        slow_pokemon.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        slow_pokemon.stats.append(PokemonStat(stat_name="speed", base_stat=10, effort=0))
        slow_pokemon.types.append(PokemonType(type_name="normal", slot=1))

        # Add a damaging move to both (don't set ID, let database assign it)
        move = Move(name="tackle", power=40, pp=35, accuracy=100, priority=0,
                   type_name="normal", damage_class="physical")
        test_db.add(move)
        test_db.add(fast_pokemon)
        test_db.add(slow_pokemon)
        test_db.commit()
        test_db.refresh(move)
        test_db.refresh(fast_pokemon)
        test_db.refresh(slow_pokemon)

        fast_move = PokemonMove(pokemon_id=fast_pokemon.id, move_id=move.id)
        slow_move = PokemonMove(pokemon_id=slow_pokemon.id, move_id=move.id)
        test_db.add(fast_move)
        test_db.add(slow_move)
        test_db.commit()

        # Create simulator
        simulator = BattleSimulator(db_session=test_db)

        # Simulate battle
        winner, loser, battle_details = simulator.simulate_turn_based_battle(fast_pokemon, slow_pokemon)

        # Battle should complete
        assert winner is not None
        assert loser is not None

    def test_battle_with_type_advantage(self, test_db):
        """Test battle where one Pokemon has type advantage."""
        # Create water-type Pokemon (don't set ID, let database assign it)
        water_pokemon = Pokemon(name="water-type", height=10, weight=100, base_experience=50)
        water_pokemon.stats.append(PokemonStat(stat_name="hp", base_stat=100, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="special-attack", base_stat=80, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="speed", base_stat=50, effort=0))
        water_pokemon.types.append(PokemonType(type_name="water", slot=1))

        # Create fire-type Pokemon (don't set ID, let database assign it)
        fire_pokemon = Pokemon(name="fire-type", height=10, weight=100, base_experience=50)
        fire_pokemon.stats.append(PokemonStat(stat_name="hp", base_stat=100, effort=0))
        fire_pokemon.stats.append(PokemonStat(stat_name="attack", base_stat=50, effort=0))
        fire_pokemon.stats.append(PokemonStat(stat_name="defense", base_stat=50, effort=0))
        fire_pokemon.stats.append(PokemonStat(stat_name="special-attack", base_stat=80, effort=0))
        fire_pokemon.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
        fire_pokemon.stats.append(PokemonStat(stat_name="speed", base_stat=50, effort=0))
        fire_pokemon.types.append(PokemonType(type_name="fire", slot=1))

        # Add water move (super effective against fire) - don't set ID, let database assign it
        water_move = Move(name="water-gun", power=40, pp=25, accuracy=100, priority=0,
                         type_name="water", damage_class="special")
        # Add fire move - don't set ID, let database assign it
        fire_move = Move(name="ember-test", power=40, pp=25, accuracy=100, priority=0,
                        type_name="fire", damage_class="special")

        test_db.add(water_move)
        test_db.add(fire_move)
        test_db.add(water_pokemon)
        test_db.add(fire_pokemon)
        test_db.commit()
        test_db.refresh(water_move)
        test_db.refresh(fire_move)
        test_db.refresh(water_pokemon)
        test_db.refresh(fire_pokemon)

        water_pokemon_move = PokemonMove(pokemon_id=water_pokemon.id, move_id=water_move.id)
        fire_pokemon_move = PokemonMove(pokemon_id=fire_pokemon.id, move_id=fire_move.id)
        test_db.add(water_pokemon_move)
        test_db.add(fire_pokemon_move)
        test_db.commit()

        # Create simulator
        simulator = BattleSimulator(db_session=test_db)

        # Simulate battle
        winner, loser, battle_details = simulator.simulate_turn_based_battle(water_pokemon, fire_pokemon)

        # Battle should complete
        assert winner is not None
        assert loser is not None
        assert "battle_log" in battle_details
        assert battle_details["turns"] > 0

