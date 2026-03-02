"""Tests for external API calls using VCR to record/replay HTTP interactions."""

import pytest
import vcr
from pokemonapp.api.pokeapi_client import PokeAPIClient
from pokemonapp.services.pokemon_service import PokemonService


# Configure VCR instance for these tests
my_vcr = vcr.VCR(
    cassette_library_dir='tests/cassettes',
    record_mode='once',  # Record once, then replay
    match_on=['method', 'scheme', 'host', 'port', 'path', 'query'],
    filter_headers=['authorization'],
    decode_compressed_response=True,
)


class TestPokeAPIClientWithVCR:
    """Test suite for PokeAPIClient using VCR to record/replay API calls."""

    @my_vcr.use_cassette('pokeapi_get_pokemon_pikachu.yaml')
    def test_get_pokemon_pikachu(self):
        """Test fetching Pikachu from PokeAPI - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            pokemon_data = client.get_pokemon("pikachu")
            
            # Assertions
            assert pokemon_data is not None
            assert pokemon_data["id"] == 25
            assert pokemon_data["name"] == "pikachu"
            assert "stats" in pokemon_data
            assert "types" in pokemon_data
            assert "abilities" in pokemon_data
            assert len(pokemon_data["stats"]) == 6
            assert len(pokemon_data["types"]) >= 1
        finally:
            client.close()

    @my_vcr.use_cassette('pokeapi_get_pokemon_charizard.yaml')
    def test_get_pokemon_charizard(self):
        """Test fetching Charizard from PokeAPI - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            pokemon_data = client.get_pokemon("charizard")
            
            # Assertions
            assert pokemon_data is not None
            assert pokemon_data["id"] == 6
            assert pokemon_data["name"] == "charizard"
            assert "stats" in pokemon_data
            assert "types" in pokemon_data
            assert len(pokemon_data["types"]) == 2  # Fire/Flying
        finally:
            client.close()

    @my_vcr.use_cassette('pokeapi_get_pokemon_by_id.yaml')
    def test_get_pokemon_by_id(self):
        """Test fetching Pokemon by ID from PokeAPI - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            pokemon_data = client.get_pokemon(25)  # Pikachu's ID
            
            # Assertions
            assert pokemon_data is not None
            assert pokemon_data["id"] == 25
            assert pokemon_data["name"] == "pikachu"
        finally:
            client.close()

    @my_vcr.use_cassette('pokeapi_get_move_thunderbolt.yaml')
    def test_get_move_thunderbolt(self):
        """Test fetching Thunderbolt move from PokeAPI - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            move_dto = client.get_move("thunderbolt")
            
            # Assertions
            assert move_dto is not None
            assert move_dto.id == 85
            assert move_dto.name == "thunderbolt"
            assert move_dto.power == 90
            assert move_dto.type.name == "electric"
            assert move_dto.damage_class.name == "special"
        finally:
            client.close()

    @my_vcr.use_cassette('pokeapi_get_move_ember.yaml')
    def test_get_move_ember(self):
        """Test fetching Ember move from PokeAPI - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            move_dto = client.get_move("ember")
            
            # Assertions
            assert move_dto is not None
            assert move_dto.id == 52
            assert move_dto.name == "ember"
            assert move_dto.power == 40
            assert move_dto.type.name == "fire"
            assert move_dto.damage_class.name == "special"
        finally:
            client.close()


class TestPokemonServiceWithVCR:
    """Test suite for PokemonService using VCR to record/replay API calls."""

    @my_vcr.use_cassette('pokemon_service_fetch_pikachu.yaml')
    def test_fetch_and_save_pokemon_pikachu(self, test_db):
        """Test fetching and saving Pikachu - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            service = PokemonService(test_db, client)
            
            # Fetch Pokemon (will make real API call on first run, replay on subsequent runs)
            pokemon = service.fetch_and_save_pokemon("pikachu")
            
            # Assertions
            assert pokemon is not None
            assert pokemon.name == "pikachu"
            assert pokemon.id == 25
            assert len(pokemon.stats) == 6
            assert len(pokemon.types) >= 1
            assert len(pokemon.abilities) >= 1
            
            # Verify it was saved to database
            test_db.refresh(pokemon)
            assert pokemon.id is not None
        finally:
            client.close()

    @my_vcr.use_cassette('pokemon_service_fetch_charmander.yaml')
    def test_fetch_and_save_pokemon_charmander(self, test_db):
        """Test fetching and saving Charmander - records HTTP interaction."""
        client = PokeAPIClient()
        
        try:
            service = PokemonService(test_db, client)
            
            # Fetch Pokemon
            pokemon = service.fetch_and_save_pokemon("charmander")
            
            # Assertions
            assert pokemon is not None
            assert pokemon.name == "charmander"
            assert pokemon.id == 4
            assert len(pokemon.stats) == 6
            assert len(pokemon.types) >= 1

            # Verify it was saved to database
            test_db.refresh(pokemon)
            assert pokemon.id is not None
        finally:
            client.close()


class TestAPIEndpointsWithVCR:
    """Test suite for API endpoints using VCR to record/replay external API calls."""

    @my_vcr.use_cassette('api_endpoint_get_pokemon_bulbasaur.yaml')
    def test_get_pokemon_endpoint_with_vcr(self, client, test_db):
        """Test GET /pokemon/{name} endpoint - records external API call."""
        # This will make a real API call on first run, then replay from cassette
        response = client.get("/pokemon/bulbasaur")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "bulbasaur"
        assert data["id"] == 1
        assert "stats" in data
        assert "types" in data
        assert "abilities" in data

    @my_vcr.use_cassette('api_endpoint_get_pokemon_squirtle.yaml')
    def test_get_pokemon_by_id_endpoint_with_vcr(self, client, test_db):
        """Test GET /pokemon/{id} endpoint - records external API call."""
        # This will make a real API call on first run, then replay from cassette
        response = client.get("/pokemon/7")  # Squirtle

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "squirtle"
        assert data["id"] == 7
        assert "stats" in data

    @my_vcr.use_cassette('api_endpoint_battle_history_mewtwo.yaml')
    def test_battle_history_endpoint_with_vcr(self, client, test_db):
        """Test GET /battles/{pokemon} endpoint - records external API call."""
        # This will fetch Pokemon from API if not in database
        response = client.get("/battles/mewtwo")

        assert response.status_code == 200
        data = response.json()
        assert data["pokemon"]["name"] == "mewtwo"
        assert data["pokemon"]["id"] == 150
        assert data["total_battles"] == 0  # No battles yet
        assert data["wins"] == 0
        assert data["losses"] == 0

