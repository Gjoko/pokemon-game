"""Tests for API endpoints."""

import pytest
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.models.battle import Battle, BattleTurn


class TestHealthEndpoint:
    """Test suite for health check endpoint."""

    def test_health_endpoint(self, client):
        """Test health check endpoint returns 200."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"


class TestPokemonEndpoint:
    """Test suite for Pokemon detail endpoint."""

    def test_get_pokemon_by_name(self, client, test_db):
        """Test getting Pokemon by name - endpoint will fetch from API and save to DB."""
        response = client.get("/pokemon/pikachu")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "pikachu"
        assert data["id"] == 25
        assert "stats" in data
        assert "types" in data
        assert "abilities" in data

    def test_get_pokemon_by_id(self, client, test_db):
        """Test getting Pokemon by ID - endpoint will fetch from API and save to DB."""
        response = client.get("/pokemon/25")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "pikachu"
        assert data["id"] == 25

    def test_get_pokemon_not_found(self, client):
        """Test getting Pokemon that doesn't exist."""
        response = client.get("/pokemon/nonexistent")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data


class TestBattleHistoryEndpoints:
    """Test suite for battle history endpoints."""

    def test_get_all_battles_empty(self, client, test_db):
        """Test getting all battles when database is empty."""
        response = client.get("/battles/")
        
        assert response.status_code == 200
        data = response.json()
        assert "battles" in data
        assert "total_battles" in data
        assert data["total_battles"] == 0
        assert len(data["battles"]) == 0

    def test_get_all_battles_with_data(self, client, test_db, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test getting all battles with data."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)

        # Create a battle
        battle = Battle(
            pokemon1_id=mock_pokemon_pikachu.id,
            pokemon2_id=mock_pokemon_charmander.id,
            winner_id=mock_pokemon_pikachu.id,
            loser_id=mock_pokemon_charmander.id,
            total_turns=3,
            battle_type="turn-based"
        )
        test_db.add(battle)
        test_db.commit()

        response = client.get("/battles/")

        assert response.status_code == 200
        data = response.json()
        assert data["total_battles"] == 1
        assert len(data["battles"]) == 1
        assert data["battles"][0]["winner"]["name"] == "pikachu"
        assert data["battles"][0]["loser"]["name"] == "charmander"

    def test_get_battles_with_pagination(self, client, test_db, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test getting battles with pagination."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)

        # Create multiple battles
        for i in range(5):
            battle = Battle(
                pokemon1_id=mock_pokemon_pikachu.id,
                pokemon2_id=mock_pokemon_charmander.id,
                winner_id=mock_pokemon_pikachu.id,
                loser_id=mock_pokemon_charmander.id,
                total_turns=3,
                battle_type="turn-based"
            )
            test_db.add(battle)
        test_db.commit()

        # Test with limit
        response = client.get("/battles/?limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["battles"]) == 2
        assert data["total_battles"] == 5

        # Test with offset
        response = client.get("/battles/?limit=2&offset=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["battles"]) == 2

    def test_get_battle_by_id(self, client, test_db, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test getting battles by Pokemon ID (numeric ID is interpreted as Pokemon ID, not battle ID)."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)

        # Create a battle
        battle = Battle(
            pokemon1_id=mock_pokemon_pikachu.id,
            pokemon2_id=mock_pokemon_charmander.id,
            winner_id=mock_pokemon_pikachu.id,
            loser_id=mock_pokemon_charmander.id,
            total_turns=3,
            battle_type="turn-based"
        )
        test_db.add(battle)
        test_db.commit()

        # Get battles for Pokemon ID 25 (Pikachu)
        response = client.get("/battles/25")

        assert response.status_code == 200
        data = response.json()
        assert data["pokemon"]["id"] == 25
        assert data["pokemon"]["name"] == "pikachu"
        assert data["total_battles"] == 1

    def test_get_battle_by_id_not_found(self, client):
        """Test getting battles for a Pokemon ID that doesn't exist."""
        response = client.get("/battles/99999")

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_get_battles_by_pokemon_name(self, client, test_db, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test getting battles filtered by Pokemon name."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)

        # Create battles
        battle1 = Battle(
            pokemon1_id=mock_pokemon_pikachu.id,
            pokemon2_id=mock_pokemon_charmander.id,
            winner_id=mock_pokemon_pikachu.id,
            loser_id=mock_pokemon_charmander.id,
            total_turns=3,
            battle_type="turn-based"
        )
        battle2 = Battle(
            pokemon1_id=mock_pokemon_charmander.id,
            pokemon2_id=mock_pokemon_pikachu.id,
            winner_id=mock_pokemon_charmander.id,
            loser_id=mock_pokemon_pikachu.id,
            total_turns=5,
            battle_type="turn-based"
        )
        test_db.add(battle1)
        test_db.add(battle2)
        test_db.commit()

        # Get battles for pikachu (endpoint is /battles/{pokemon_name_or_id})
        response = client.get("/battles/pikachu")

        assert response.status_code == 200
        data = response.json()
        assert data["pokemon"]["name"] == "pikachu"
        assert data["pokemon"]["id"] == 25
        assert data["total_battles"] == 2
        assert data["wins"] == 1
        assert data["losses"] == 1

    def test_get_battles_by_pokemon_id(self, client, test_db, mock_pokemon_pikachu, mock_pokemon_charmander):
        """Test getting battles filtered by Pokemon ID."""
        # Manually add Pokemon to database (not via API)
        test_db.add(mock_pokemon_pikachu)
        test_db.add(mock_pokemon_charmander)
        test_db.commit()
        test_db.refresh(mock_pokemon_pikachu)
        test_db.refresh(mock_pokemon_charmander)

        # Create a battle
        battle = Battle(
            pokemon1_id=mock_pokemon_pikachu.id,
            pokemon2_id=mock_pokemon_charmander.id,
            winner_id=mock_pokemon_pikachu.id,
            loser_id=mock_pokemon_charmander.id,
            total_turns=3,
            battle_type="turn-based"
        )
        test_db.add(battle)
        test_db.commit()

        # Get battles for pikachu by ID (endpoint is /battles/{pokemon_name_or_id})
        response = client.get("/battles/25")

        assert response.status_code == 200
        data = response.json()
        assert data["pokemon"]["id"] == 25
        assert data["pokemon"]["name"] == "pikachu"
        assert data["total_battles"] == 1

    def test_get_battles_by_pokemon_not_found(self, client):
        """Test getting battles for Pokemon that doesn't exist."""
        response = client.get("/battles/nonexistent")

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_get_battles_by_pokemon_no_battles(self, client, test_db):
        """Test getting battles for Pokemon with no battle history - endpoint will fetch from API."""
        response = client.get("/battles/pikachu")

        assert response.status_code == 200
        data = response.json()
        assert data["total_battles"] == 0
        assert data["wins"] == 0
        assert data["losses"] == 0
        assert len(data["battles"]) == 0


