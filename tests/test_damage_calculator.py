"""Tests for DamageCalculator and type effectiveness."""

import pytest
from unittest.mock import patch
from pokemonapp.battle.damage_calculator import DamageCalculator
from pokemonapp.battle.type_effectiveness import get_type_effectiveness, get_effectiveness_message


class TestDamageCalculator:
    """Test suite for DamageCalculator class."""

    def test_calculate_damage_physical_move(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_ember):
        """Test damage calculation for physical move."""
        # Ember is a special move, let's use it as physical for testing
        mock_move_ember.damage_class = "physical"
        
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=100):
            damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_charmander,
                defender=mock_pokemon_pikachu,
                move=mock_move_ember,
                is_critical=False,
                level=50
            )
        
        # Should deal some damage
        assert damage > 0
        assert isinstance(damage, int)

    def test_calculate_damage_special_move(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_thunderbolt):
        """Test damage calculation for special move."""
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=100):
            damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=mock_move_thunderbolt,
                is_critical=False,
                level=50
            )
        
        # Should deal some damage
        assert damage > 0
        assert isinstance(damage, int)

    def test_calculate_damage_with_critical_hit(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_thunderbolt):
        """Test damage calculation with critical hit."""
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=100):
            normal_damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=mock_move_thunderbolt,
                is_critical=False,
                level=50
            )
            
            critical_damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=mock_move_thunderbolt,
                is_critical=True,
                level=50
            )
        
        # Critical hit should deal more damage (1.5x)
        assert critical_damage > normal_damage

    def test_calculate_damage_status_move(self, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test that status moves deal no damage."""
        from pokemonapp.models.move import Move
        
        # Create a status move
        status_move = Move(
            id=999,
            name="thunder-wave",
            power=None,
            pp=20,
            accuracy=90,
            priority=0,
            type_name="electric",
            damage_class="status"
        )
        
        damage = DamageCalculator.calculate_damage(
            attacker=mock_pokemon_pikachu,
            defender=mock_pokemon_charmander,
            move=status_move,
            is_critical=False,
            level=50
        )
        
        # Status moves should deal 0 damage
        assert damage == 0

    def test_calculate_damage_zero_power_move(self, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test that moves with 0 power deal no damage."""
        from pokemonapp.models.move import Move
        
        # Create a move with 0 power
        zero_power_move = Move(
            id=999,
            name="splash",
            power=0,
            pp=40,
            accuracy=100,
            priority=0,
            type_name="normal",
            damage_class="status"
        )
        
        damage = DamageCalculator.calculate_damage(
            attacker=mock_pokemon_pikachu,
            defender=mock_pokemon_charmander,
            move=zero_power_move,
            is_critical=False,
            level=50
        )
        
        # Should deal 0 damage
        assert damage == 0

    def test_calculate_damage_with_stab(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_thunderbolt):
        """Test damage calculation with STAB (Same Type Attack Bonus)."""
        # Pikachu is electric type, thunderbolt is electric type
        # Should get STAB bonus
        assert DamageCalculator._has_stab(mock_pokemon_pikachu, mock_move_thunderbolt) is True
        
        # Charmander is fire type, thunderbolt is electric type
        # Should not get STAB bonus
        assert DamageCalculator._has_stab(mock_pokemon_charmander, mock_move_thunderbolt) is False

    def test_calculate_damage_with_type_effectiveness(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_thunderbolt):
        """Test damage calculation considers type effectiveness."""
        from pokemonapp.models.pokemon import Pokemon, PokemonType
        
        # Create a water-type Pokemon (weak to electric)
        water_pokemon = Pokemon(
            id=7,
            name="squirtle",
            height=5,
            weight=90,
            base_experience=63
        )
        water_pokemon.types.append(PokemonType(type_name="water", slot=1))
        
        # Mock stats for water pokemon
        from pokemonapp.models.pokemon import PokemonStat
        water_pokemon.stats.append(PokemonStat(stat_name="hp", base_stat=44, effort=0))
        water_pokemon.stats.append(PokemonStat(stat_name="special-defense", base_stat=64, effort=0))
        
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=100):
            # Damage against water type (super effective)
            damage_vs_water = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=water_pokemon,
                move=mock_move_thunderbolt,
                is_critical=False,
                level=50
            )
            
            # Damage against fire type (normal effectiveness)
            damage_vs_fire = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=mock_move_thunderbolt,
                is_critical=False,
                level=50
            )
        
        # Super effective should deal more damage
        assert damage_vs_water > damage_vs_fire

    def test_calculate_critical_hit_chance(self):
        """Test critical hit chance calculation."""
        # Test that it returns a boolean
        result = DamageCalculator.calculate_critical_hit_chance()
        assert isinstance(result, bool)
        
        # Test with mocked random to ensure it works correctly
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=1):
            assert DamageCalculator.calculate_critical_hit_chance() is True
        
        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=2):
            assert DamageCalculator.calculate_critical_hit_chance() is False

    def test_calculate_damage_minimum_damage(self, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test that minimum damage is 1 when type effectiveness > 0."""
        from pokemonapp.models.move import Move

        # Create a very weak move
        weak_move = Move(
            id=999,
            name="weak-move",
            power=1,
            pp=40,
            accuracy=100,
            priority=0,
            type_name="normal",
            damage_class="physical"
        )

        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=85):
            damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=weak_move,
                is_critical=False,
                level=50
            )

        # Should deal at least 1 damage
        assert damage >= 1

    def test_calculate_damage_zero_defense(self, mock_pokemon_pikachu, mock_pokemon_charmander, mock_move_thunderbolt):
        """Test damage calculation when defender has 0 defense (edge case)."""
        # Temporarily set defense to 0
        for stat in mock_pokemon_charmander.stats:
            if stat.stat_name == "special-defense":
                original_value = stat.base_stat
                stat.base_stat = 0
                break

        with patch('pokemonapp.battle.damage_calculator.random.randint', return_value=100):
            damage = DamageCalculator.calculate_damage(
                attacker=mock_pokemon_pikachu,
                defender=mock_pokemon_charmander,
                move=mock_move_thunderbolt,
                is_critical=False,
                level=50
            )

        # Should still calculate damage (defense is set to 1 to prevent division by zero)
        assert damage > 0

        # Restore original value
        for stat in mock_pokemon_charmander.stats:
            if stat.stat_name == "special-defense":
                stat.base_stat = original_value
                break


class TestTypeEffectiveness:
    """Test suite for type effectiveness calculations."""

    def test_super_effective_single_type(self):
        """Test super effective attack against single type."""
        # Electric vs Water (2x)
        multiplier = get_type_effectiveness("electric", ["water"])
        assert multiplier == 2.0

    def test_not_very_effective_single_type(self):
        """Test not very effective attack against single type."""
        # Electric vs Grass (0.5x)
        multiplier = get_type_effectiveness("electric", ["grass"])
        assert multiplier == 0.5

    def test_no_effect_single_type(self):
        """Test no effect attack against single type."""
        # Electric vs Ground (0x)
        multiplier = get_type_effectiveness("electric", ["ground"])
        assert multiplier == 0.0

    def test_normal_effectiveness(self):
        """Test normal effectiveness (1x)."""
        # Electric vs Fire (1x)
        multiplier = get_type_effectiveness("electric", ["fire"])
        assert multiplier == 1.0

    def test_dual_type_super_effective(self):
        """Test super effective against dual type (4x)."""
        # Ice vs Dragon/Flying (2x * 2x = 4x)
        multiplier = get_type_effectiveness("ice", ["dragon", "flying"])
        assert multiplier == 4.0

    def test_dual_type_not_very_effective(self):
        """Test not very effective against dual type (0.25x)."""
        # Grass vs Fire/Flying (0.5x * 0.5x = 0.25x)
        multiplier = get_type_effectiveness("grass", ["fire", "flying"])
        assert multiplier == 0.25

    def test_dual_type_mixed_effectiveness(self):
        """Test mixed effectiveness against dual type."""
        # Fire vs Grass/Water (2x * 0.5x = 1x)
        multiplier = get_type_effectiveness("fire", ["grass", "water"])
        assert multiplier == 1.0

    def test_case_insensitive(self):
        """Test that type effectiveness is case insensitive."""
        multiplier_lower = get_type_effectiveness("electric", ["water"])
        multiplier_upper = get_type_effectiveness("ELECTRIC", ["WATER"])
        multiplier_mixed = get_type_effectiveness("Electric", ["Water"])

        assert multiplier_lower == multiplier_upper == multiplier_mixed == 2.0

    def test_unknown_move_type(self):
        """Test effectiveness with unknown move type."""
        # Unknown move type should return 1.0 (neutral)
        multiplier = get_type_effectiveness("unknown-type", ["water"])
        assert multiplier == 1.0

    def test_unknown_defender_type(self):
        """Test effectiveness with unknown defender type."""
        # Unknown defender type should return 1.0 (neutral)
        multiplier = get_type_effectiveness("electric", ["unknown-type"])
        assert multiplier == 1.0

    def test_effectiveness_message_no_effect(self):
        """Test effectiveness message for no effect."""
        message = get_effectiveness_message(0)
        assert message == "It doesn't affect the foe..."

    def test_effectiveness_message_barely_effective(self):
        """Test effectiveness message for barely effective (< 0.5)."""
        message = get_effectiveness_message(0.25)
        assert message == "It's not very effective at all..."

    def test_effectiveness_message_not_very_effective(self):
        """Test effectiveness message for not very effective."""
        message = get_effectiveness_message(0.5)
        assert message == "It's not very effective..."

    def test_effectiveness_message_normal(self):
        """Test effectiveness message for normal effectiveness."""
        message = get_effectiveness_message(1.0)
        assert message == ""

    def test_effectiveness_message_super_effective(self):
        """Test effectiveness message for super effective."""
        message = get_effectiveness_message(2.0)
        assert message == "It's super effective!"

    def test_effectiveness_message_extremely_effective(self):
        """Test effectiveness message for extremely effective."""
        message = get_effectiveness_message(4.0)
        assert message == "It's EXTREMELY effective!"

    def test_effectiveness_message_edge_case(self):
        """Test effectiveness message for edge case values."""
        # Test value between 0.5 and 1
        message = get_effectiveness_message(0.75)
        assert message == "It's not very effective..."

        # Test value > 2
        message = get_effectiveness_message(3.0)
        assert message == "It's EXTREMELY effective!"

