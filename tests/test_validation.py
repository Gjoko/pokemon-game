"""Tests for input validation across all API endpoints."""

import pytest
from fastapi.testclient import TestClient
from pokemonapp.api.main import app
from pokemonapp.api.schemas import BattleRequest


class TestBattleRequestValidation:
    """Test suite for BattleRequest schema validation."""

    def test_battle_request_with_empty_first_pokemon(self):
        """Test that empty first_pokemon raises validation error."""
        with pytest.raises(ValueError, match="Pokemon name or ID cannot be empty or whitespace"):
            BattleRequest(first_pokemon="", second_pokemon="charizard")

    def test_battle_request_with_whitespace_first_pokemon(self):
        """Test that whitespace-only first_pokemon raises validation error."""
        with pytest.raises(ValueError, match="Pokemon name or ID cannot be empty or whitespace"):
            BattleRequest(first_pokemon="   ", second_pokemon="charizard")

    def test_battle_request_with_empty_second_pokemon(self):
        """Test that empty second_pokemon raises validation error."""
        with pytest.raises(ValueError, match="Pokemon name or ID cannot be empty or whitespace"):
            BattleRequest(first_pokemon="pikachu", second_pokemon="")

    def test_battle_request_with_whitespace_second_pokemon(self):
        """Test that whitespace-only second_pokemon raises validation error."""
        with pytest.raises(ValueError, match="Pokemon name or ID cannot be empty or whitespace"):
            BattleRequest(first_pokemon="pikachu", second_pokemon="   ")

    def test_battle_request_with_both_empty(self):
        """Test that both empty pokemon raises validation error."""
        with pytest.raises(ValueError, match="Pokemon name or ID cannot be empty or whitespace"):
            BattleRequest(first_pokemon="", second_pokemon="")

    def test_battle_request_trims_whitespace(self):
        """Test that BattleRequest trims whitespace from pokemon names."""
        request = BattleRequest(first_pokemon="  pikachu  ", second_pokemon="  charizard  ")
        assert request.first_pokemon == "pikachu"
        assert request.second_pokemon == "charizard"

    def test_battle_request_with_valid_values(self):
        """Test that valid pokemon names work correctly."""
        request = BattleRequest(first_pokemon="pikachu", second_pokemon="charizard")
        assert request.first_pokemon == "pikachu"
        assert request.second_pokemon == "charizard"

    def test_battle_request_with_numeric_ids(self):
        """Test that numeric IDs as strings work correctly."""
        request = BattleRequest(first_pokemon="25", second_pokemon="6")
        assert request.first_pokemon == "25"
        assert request.second_pokemon == "6"

    def test_battle_request_trims_numeric_ids(self):
        """Test that numeric IDs with whitespace are trimmed."""
        request = BattleRequest(first_pokemon="  25  ", second_pokemon="  6  ")
        assert request.first_pokemon == "25"
        assert request.second_pokemon == "6"


class TestPokemonEndpointValidation:
    """Test suite for Pokemon detail endpoint validation."""

    def test_get_pokemon_with_empty_string(self, client):
        """Test that empty string in path parameter returns 400."""
        # FastAPI will URL encode the empty string, but we can test with whitespace
        response = client.get("/pokemon/ ")
        assert response.status_code == 400
        data = response.json()
        assert "cannot be empty or whitespace" in data["detail"]

    def test_get_pokemon_with_whitespace_only(self, client):
        """Test that whitespace-only path parameter returns 400."""
        response = client.get("/pokemon/   ")
        assert response.status_code == 400
        data = response.json()
        assert "cannot be empty or whitespace" in data["detail"]

    def test_get_pokemon_with_valid_name(self, client):
        """Test that valid pokemon name doesn't trigger validation error."""
        # This test just ensures the endpoint doesn't reject valid input
        # The actual Pokemon fetching is tested in test_api_endpoints.py
        response = client.get("/pokemon/pikachu")
        # Should either return 200 (if Pokemon exists) or 404 (if not found)
        # But should NOT return 400 (validation error)
        assert response.status_code in [200, 404]


class TestBattleHistoryEndpointValidation:
    """Test suite for battle history endpoint validation."""

    def test_get_battle_history_with_empty_string(self, client):
        """Test that empty string in path parameter returns 400."""
        response = client.get("/battles/ ")
        assert response.status_code == 400
        data = response.json()
        assert "cannot be empty or whitespace" in data["detail"]

    def test_get_battle_history_with_whitespace_only(self, client):
        """Test that whitespace-only path parameter returns 400."""
        response = client.get("/battles/   ")
        assert response.status_code == 400
        data = response.json()
        assert "cannot be empty or whitespace" in data["detail"]

    def test_get_battle_history_with_valid_name(self, client):
        """Test that valid pokemon name doesn't trigger validation error."""
        # This test just ensures the endpoint doesn't reject valid input
        # The actual battle history fetching is tested in test_api_endpoints.py
        response = client.get("/battles/pikachu")
        # Should either return 200 (if Pokemon exists) or 404 (if not found)
        # But should NOT return 400 (validation error)
        assert response.status_code in [200, 404]


class TestBattleEndpointValidation:
    """Test suite for battle creation endpoint validation."""

    def test_create_battle_with_empty_first_pokemon(self, client):
        """Test that empty first_pokemon in request body returns 422."""
        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "", "second_pokemon": "charizard"}
        )
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    def test_create_battle_with_whitespace_first_pokemon(self, client):
        """Test that whitespace-only first_pokemon returns 422."""
        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "   ", "second_pokemon": "charizard"}
        )
        assert response.status_code == 422

    def test_create_battle_with_empty_second_pokemon(self, client):
        """Test that empty second_pokemon returns 422."""
        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "pikachu", "second_pokemon": ""}
        )
        assert response.status_code == 422

    def test_create_battle_with_whitespace_second_pokemon(self, client):
        """Test that whitespace-only second_pokemon returns 422."""
        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "pikachu", "second_pokemon": "   "}
        )
        assert response.status_code == 422

    def test_create_battle_with_both_empty(self, client):
        """Test that both empty pokemon returns 422."""
        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "", "second_pokemon": ""}
        )
        assert response.status_code == 422

    def test_create_battle_trims_whitespace(self, client, mocker):
        """Test that battle request trims whitespace from pokemon names."""
        # Mock the PokeAPIClient and PokemonService to avoid actual API calls
        mock_api_client = mocker.patch('pokemonapp.api.main.PokeAPIClient')
        mock_pokemon_service = mocker.patch('pokemonapp.api.main.PokemonService')

        # Mock the get_or_fetch_pokemon method to return None (will trigger 404)
        mock_service_instance = mock_pokemon_service.return_value
        mock_service_instance.get_or_fetch_pokemon.return_value = None

        response = client.post(
            "/battles/battle",
            json={"first_pokemon": "  pikachu  ", "second_pokemon": "  charizard  "}
        )

        # Should get 404 because mocked service returns None
        # But the important thing is validation passed (no 422)
        assert response.status_code == 404

        # Verify that the trimmed values were used
        calls = mock_service_instance.get_or_fetch_pokemon.call_args_list
        # The first call should have "pikachu" (trimmed and lowercased)
        assert calls[0][0][0] == "pikachu"


class TestValidationHelperFunction:
    """Test suite for the validate_and_trim_param helper function."""

    def test_validate_string_param(self):
        """Test validation of string parameters."""
        from pokemonapp.api.main import validate_and_trim_param

        result = validate_and_trim_param("pikachu", "test_param")
        assert result == "pikachu"

    def test_validate_string_with_whitespace(self):
        """Test that whitespace is trimmed from string parameters."""
        from pokemonapp.api.main import validate_and_trim_param

        result = validate_and_trim_param("  pikachu  ", "test_param")
        assert result == "pikachu"

    def test_validate_empty_string_raises_error(self):
        """Test that empty string raises HTTPException."""
        from pokemonapp.api.main import validate_and_trim_param
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            validate_and_trim_param("", "test_param")

        assert exc_info.value.status_code == 400
        assert "cannot be empty or whitespace" in exc_info.value.detail

    def test_validate_whitespace_only_raises_error(self):
        """Test that whitespace-only string raises HTTPException."""
        from pokemonapp.api.main import validate_and_trim_param
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            validate_and_trim_param("   ", "test_param")

        assert exc_info.value.status_code == 400
        assert "cannot be empty or whitespace" in exc_info.value.detail

    def test_validate_integer_param(self):
        """Test that integer parameters pass through unchanged."""
        from pokemonapp.api.main import validate_and_trim_param

        result = validate_and_trim_param(25, "test_param")
        assert result == 25

    def test_validate_custom_param_name_in_error(self):
        """Test that custom parameter name appears in error message."""
        from pokemonapp.api.main import validate_and_trim_param
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            validate_and_trim_param("", "pokemon_id")

        assert "pokemon_id" in exc_info.value.detail

