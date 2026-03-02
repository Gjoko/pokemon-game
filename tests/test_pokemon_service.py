"""Tests for PokemonService."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pokemonapp.services.pokemon_service import PokemonService
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.api.pokeapi_client import MoveDTO, MoveTypeInfo, MoveDamageClassInfo


class TestPokemonService:
    """Test suite for PokemonService class."""

    def test_get_or_fetch_pokemon_from_database(self, test_db, mock_pokemon_pikachu):
        """Test getting Pokemon from database when it already exists."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)

        # Create service with mocked API client
        mock_api_client = Mock()
        service = PokemonService(test_db, mock_api_client)

        # Get Pokemon
        pokemon = service.get_or_fetch_pokemon("pikachu")

        # Assertions
        assert pokemon is not None
        assert pokemon.name == "pikachu"
        assert pokemon.id == 25
        # API should not be called since Pokemon is in database
        mock_api_client.get_pokemon.assert_not_called()

    def test_get_or_fetch_pokemon_from_api(self, test_db):
        """Test fetching Pokemon from API when not in database."""
        # Mock API client
        mock_api_client = Mock()
        mock_api_client.get_pokemon.return_value = {
            "id": 25,
            "name": "pikachu",
            "height": 4,
            "weight": 60,
            "base_experience": 112,
            "stats": [
                {"base_stat": 35, "effort": 0, "stat": {"name": "hp"}},
                {"base_stat": 55, "effort": 0, "stat": {"name": "attack"}},
            ],
            "types": [
                {"slot": 1, "type": {"name": "electric"}}
            ],
            "abilities": [
                {"ability": {"name": "static"}, "is_hidden": False, "slot": 1}
            ],
            "moves": []
        }
        
        service = PokemonService(test_db, mock_api_client)
        
        # Get Pokemon (should fetch from API)
        pokemon = service.get_or_fetch_pokemon("pikachu")
        
        # Assertions
        assert pokemon is not None
        assert pokemon.name == "pikachu"
        assert pokemon.id == 25
        assert len(pokemon.stats) == 2
        assert len(pokemon.types) == 1
        assert len(pokemon.abilities) == 1
        mock_api_client.get_pokemon.assert_called_once_with("pikachu")

    def test_fetch_and_save_pokemon_not_found(self, test_db):
        """Test fetching Pokemon that doesn't exist."""
        # Mock API client to return None
        mock_api_client = Mock()
        mock_api_client.get_pokemon.return_value = None
        
        service = PokemonService(test_db, mock_api_client)
        
        # Try to fetch non-existent Pokemon
        pokemon = service.fetch_and_save_pokemon("nonexistent")
        
        # Should return None
        assert pokemon is None
        mock_api_client.get_pokemon.assert_called_once_with("nonexistent")

    def test_fetch_and_save_pokemon_with_moves(self, test_db):
        """Test fetching Pokemon with moves from API."""
        # Mock API client
        mock_api_client = Mock()
        mock_api_client.get_pokemon.return_value = {
            "id": 25,
            "name": "pikachu",
            "height": 4,
            "weight": 60,
            "base_experience": 112,
            "stats": [
                {"base_stat": 35, "effort": 0, "stat": {"name": "hp"}},
            ],
            "types": [
                {"slot": 1, "type": {"name": "electric"}}
            ],
            "abilities": [
                {"ability": {"name": "static"}, "is_hidden": False, "slot": 1}
            ],
            "moves": [
                {"move": {"name": "thunderbolt"}},
                {"move": {"name": "quick-attack"}},
                {"move": {"name": "thunder-wave"}},  # Status move
                {"move": {"name": "iron-tail"}},
                {"move": {"name": "electro-ball"}},
            ]
        }
        
        # Mock move responses
        mock_api_client.get_move.side_effect = [
            MoveDTO(id=85, name="thunderbolt", power=90, pp=15, accuracy=100, priority=0,
                   type=MoveTypeInfo(name="electric"), damage_class=MoveDamageClassInfo(name="special")),
            MoveDTO(id=98, name="quick-attack", power=40, pp=30, accuracy=100, priority=1,
                   type=MoveTypeInfo(name="normal"), damage_class=MoveDamageClassInfo(name="physical")),
            MoveDTO(id=86, name="thunder-wave", power=None, pp=20, accuracy=90, priority=0,
                   type=MoveTypeInfo(name="electric"), damage_class=MoveDamageClassInfo(name="status")),
            MoveDTO(id=231, name="iron-tail", power=100, pp=15, accuracy=75, priority=0,
                   type=MoveTypeInfo(name="steel"), damage_class=MoveDamageClassInfo(name="physical")),
            MoveDTO(id=486, name="electro-ball", power=None, pp=10, accuracy=100, priority=0,
                   type=MoveTypeInfo(name="electric"), damage_class=MoveDamageClassInfo(name="special")),
        ]
        
        service = PokemonService(test_db, mock_api_client)
        
        # Fetch Pokemon
        with patch('pokemonapp.services.pokemon_service.random.sample', side_effect=lambda x, k: x[:k]):
            pokemon = service.fetch_and_save_pokemon("pikachu")
        
        # Assertions
        assert pokemon is not None
        assert pokemon.name == "pikachu"
        # Should have damaging moves only (thunderbolt, quick-attack, iron-tail)
        # thunder-wave and electro-ball are excluded (status and no power)
        assert len(pokemon.pokemon_moves) <= 4
        assert len(pokemon.pokemon_moves) >= 1

    def test_get_or_create_move_from_database(self, test_db, mock_move_thunderbolt):
        """Test getting move from database when it already exists."""
        # Manually add move to database (not via API)
        test_db.add(mock_move_thunderbolt)
        test_db.commit()
        test_db.refresh(mock_move_thunderbolt)

        # Create service
        mock_api_client = Mock()
        service = PokemonService(test_db, mock_api_client)

        # Get move
        move = service._get_or_create_move("thunderbolt")

        # Assertions
        assert move is not None
        assert move.name == "thunderbolt"
        assert move.id == 85
        # API should not be called
        mock_api_client.get_move.assert_not_called()

    def test_get_or_create_move_from_api(self, test_db):
        """Test fetching move from API when not in database."""
        # Mock API client
        mock_api_client = Mock()
        mock_api_client.get_move.return_value = MoveDTO(
            id=85,
            name="thunderbolt",
            power=90,
            pp=15,
            accuracy=100,
            priority=0,
            type=MoveTypeInfo(name="electric"),
            damage_class=MoveDamageClassInfo(name="special")
        )

        service = PokemonService(test_db, mock_api_client)

        # Get move (should fetch from API)
        move = service._get_or_create_move("thunderbolt")

        # Assertions
        assert move is not None
        assert move.name == "thunderbolt"
        assert move.id == 85
        assert move.power == 90
        assert move.type_name == "electric"
        assert move.damage_class == "special"
        mock_api_client.get_move.assert_called_once_with("thunderbolt")

    def test_get_or_create_move_not_found(self, test_db):
        """Test fetching move that doesn't exist."""
        # Mock API client to return None
        mock_api_client = Mock()
        mock_api_client.get_move.return_value = None

        service = PokemonService(test_db, mock_api_client)

        # Try to get non-existent move
        move = service._get_or_create_move("nonexistent-move")

        # Should return None
        assert move is None
        mock_api_client.get_move.assert_called_once_with("nonexistent-move")

    def test_fetch_and_save_pokemon_complete_data(self, test_db):
        """Test fetching Pokemon with complete data including all fields."""
        # Mock API client with complete data
        mock_api_client = Mock()
        mock_api_client.get_pokemon.return_value = {
            "id": 4,
            "name": "charmander",
            "height": 6,
            "weight": 85,
            "base_experience": 62,
            "stats": [
                {"base_stat": 39, "effort": 0, "stat": {"name": "hp"}},
                {"base_stat": 52, "effort": 0, "stat": {"name": "attack"}},
                {"base_stat": 43, "effort": 0, "stat": {"name": "defense"}},
                {"base_stat": 60, "effort": 0, "stat": {"name": "special-attack"}},
                {"base_stat": 50, "effort": 0, "stat": {"name": "special-defense"}},
                {"base_stat": 65, "effort": 0, "stat": {"name": "speed"}},
            ],
            "types": [
                {"slot": 1, "type": {"name": "fire"}}
            ],
            "abilities": [
                {"ability": {"name": "blaze"}, "is_hidden": False, "slot": 1},
                {"ability": {"name": "solar-power"}, "is_hidden": True, "slot": 3}
            ],
            "moves": []
        }

        service = PokemonService(test_db, mock_api_client)

        # Fetch Pokemon
        pokemon = service.fetch_and_save_pokemon("charmander")

        # Assertions
        assert pokemon is not None
        assert pokemon.name == "charmander"
        assert pokemon.id == 4
        assert pokemon.height == 6
        assert pokemon.weight == 85
        assert pokemon.base_experience == 62
        assert len(pokemon.stats) == 6
        assert len(pokemon.types) == 1
        assert len(pokemon.abilities) == 2

        # Check that Pokemon was saved to database
        db_pokemon = test_db.query(Pokemon).filter(Pokemon.name == "charmander").first()
        assert db_pokemon is not None
        assert db_pokemon.id == 4

