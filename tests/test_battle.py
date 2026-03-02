"""Unit tests for battle endpoint with mocked API calls."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.api.pokeapi_client import MoveDTO, MoveTypeInfo, MoveDamageClassInfo


class TestBattleEndpoint:
    """Test suite for the POST /battles/battle endpoint."""

    def test_battle_endpoint_success(
        self,
        client,
        test_db,
        mock_pokemon_pikachu,
        mock_pokemon_charmander,
        mock_move_thunderbolt,
        mock_move_ember
    ):
        """Test successful battle between two Pokemon with mocked API calls."""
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

        # Mock the PokeAPIClient methods
        with patch('pokemonapp.api.main.PokeAPIClient') as MockPokeAPIClient:
            mock_api_client = MockPokeAPIClient.return_value
            mock_api_client.close = Mock()

            # Make the battle request
            response = client.post(
                "/battles/battle",
                json={
                    "first_pokemon": "pikachu",
                    "second_pokemon": "charmander"
                }
            )

            # Assertions
            assert response.status_code == 200
            data = response.json()

            # Check response structure
            assert "battle_id" in data
            assert "pokemon1" in data
            assert "pokemon2" in data
            assert "winner" in data
            assert "loser" in data
            assert "total_turns" in data
            assert "battle_type" in data
            assert "battle_date" in data
            assert "turns" in data
            assert "battle_log" in data

            # Check Pokemon data
            assert data["pokemon1"]["name"] == "pikachu"
            assert data["pokemon2"]["name"] == "charmander"

            # Check that we have a winner and loser
            assert data["winner"]["name"] in ["pikachu", "charmander"]
            assert data["loser"]["name"] in ["pikachu", "charmander"]
            assert data["winner"]["name"] != data["loser"]["name"]

            # Check battle type
            assert data["battle_type"] == "turn-based"

            # Check that turns were recorded
            assert data["total_turns"] > 0
            assert len(data["turns"]) > 0

    def test_battle_endpoint_pokemon_not_found(self, client, test_db):
        """Test battle endpoint with non-existent Pokemon."""
        with patch('pokemonapp.api.main.PokeAPIClient') as MockPokeAPIClient:
            mock_api_client = MockPokeAPIClient.return_value
            mock_api_client.close = Mock()
            
            # Mock PokemonService to return None
            with patch('pokemonapp.api.main.PokemonService') as MockPokemonService:
                mock_service = MockPokemonService.return_value
                mock_service.get_or_fetch_pokemon.return_value = None
                
                response = client.post(
                    "/battles/battle",
                    json={
                        "first_pokemon": "nonexistent",
                        "second_pokemon": "charmander"
                    }
                )
                
                assert response.status_code == 404
                assert "not found" in response.json()["detail"].lower()

    def test_battle_endpoint_with_pokemon_ids(
        self,
        client,
        test_db,
        mock_pokemon_pikachu,
        mock_pokemon_charmander,
        mock_move_thunderbolt,
        mock_move_ember
    ):
        """Test battle endpoint using Pokemon IDs instead of names."""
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

        with patch('pokemonapp.api.main.PokeAPIClient') as MockPokeAPIClient:
            mock_api_client = MockPokeAPIClient.return_value
            mock_api_client.close = Mock()

            response = client.post(
                "/battles/battle",
                json={
                    "first_pokemon": "25",  # Pikachu ID
                    "second_pokemon": "4"   # Charmander ID
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["pokemon1"]["id"] == 25
            assert data["pokemon2"]["id"] == 4

    def test_battle_endpoint_invalid_request_body(self, client):
        """Test battle endpoint with invalid request body."""
        response = client.post(
            "/battles/battle",
            json={
                "invalid_field": "pikachu"
            }
        )

        assert response.status_code == 422  # Unprocessable Entity


class TestBattleSimulatorWithMocks:
    """Test suite for battle simulator with mocked move fetching."""

    def test_battle_simulator_with_mocked_moves(
        self,
        test_db,
        mock_pokemon_pikachu,
        mock_pokemon_charmander,
        mock_move_thunderbolt,
        mock_move_ember
    ):
        """Test battle simulator with mocked move data from PokeAPI."""
        from pokemonapp.battle.simulator import BattleSimulator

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

        # Create battle simulator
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


class TestPokeAPIClientMocking:
    """Test suite for mocking PokeAPI client calls."""

    def test_get_move_returns_dto(self):
        """Test that get_move returns MoveDTO object."""
        from pokemonapp.api.pokeapi_client import PokeAPIClient

        with patch('pokemonapp.api.pokeapi_client.pb') as mock_pokebase:
            # Mock pokebase move response
            mock_move = Mock()
            mock_move.id = 85
            mock_move.name = "thunderbolt"
            mock_move.power = 90
            mock_move.pp = 15
            mock_move.accuracy = 100
            mock_move.priority = 0
            mock_move.type.name = "electric"
            mock_move.damage_class.name = "special"

            mock_pokebase.move.return_value = mock_move

            # Create client and fetch move
            client = PokeAPIClient()
            move_dto = client.get_move("thunderbolt")

            # Assertions
            assert move_dto is not None
            assert isinstance(move_dto, MoveDTO)
            assert move_dto.id == 85
            assert move_dto.name == "thunderbolt"
            assert move_dto.power == 90
            assert move_dto.pp == 15
            assert move_dto.accuracy == 100
            assert move_dto.priority == 0
            assert move_dto.type.name == "electric"
            assert move_dto.damage_class.name == "special"

    def test_get_move_not_found(self):
        """Test get_move when move is not found."""
        from pokemonapp.api.pokeapi_client import PokeAPIClient

        with patch('pokemonapp.api.pokeapi_client.pb') as mock_pokebase:
            # Mock pokebase to raise ValueError (404)
            mock_pokebase.move.side_effect = ValueError("Not found")

            # Create client and fetch move
            client = PokeAPIClient()
            move_dto = client.get_move("nonexistent-move")

            # Should return None
            assert move_dto is None

    def test_get_pokemon_with_mocked_response(self):
        """Test get_pokemon with mocked HTTP response."""
        from pokemonapp.api.pokeapi_client import PokeAPIClient

        mock_response_data = {
            "id": 25,
            "name": "pikachu",
            "height": 4,
            "weight": 60,
            "base_experience": 112,
            "stats": [
                {"base_stat": 35, "effort": 0, "stat": {"name": "hp"}},
                {"base_stat": 55, "effort": 0, "stat": {"name": "attack"}},
                {"base_stat": 40, "effort": 0, "stat": {"name": "defense"}},
                {"base_stat": 50, "effort": 0, "stat": {"name": "special-attack"}},
                {"base_stat": 50, "effort": 0, "stat": {"name": "special-defense"}},
                {"base_stat": 90, "effort": 0, "stat": {"name": "speed"}},
            ],
            "types": [
                {"slot": 1, "type": {"name": "electric"}}
            ],
            "abilities": [
                {"ability": {"name": "static"}, "is_hidden": False, "slot": 1}
            ],
            "moves": [
                {"move": {"name": "thunderbolt"}}
            ]
        }

        with patch('pokemonapp.api.pokeapi_client.requests.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_get.return_value = mock_response

            # Create client and fetch Pokemon
            client = PokeAPIClient()
            pokemon_data = client.get_pokemon("pikachu")

            # Assertions
            assert pokemon_data is not None
            assert pokemon_data["id"] == 25
            assert pokemon_data["name"] == "pikachu"
            assert len(pokemon_data["stats"]) == 6
            assert len(pokemon_data["types"]) == 1
            assert pokemon_data["types"][0]["type"]["name"] == "electric"

