"""Pytest configuration and fixtures for testing."""

import os
import pytest
import vcr
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from pokemonapp.models.base import Base
from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.models.battle import Battle, BattleTurn
from pokemonapp.api.main import app
from pokemonapp.database import get_db_session


# Test database URL - connects to Docker PostgreSQL on port 5433
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://pokemonuser:pokemonpass@localhost:5433/pokemondb"
)


@pytest.fixture(scope="session")
def test_engine():
    """Create a test database engine for the entire test session."""
    engine = create_engine(TEST_DATABASE_URL, echo=False)

    # Tables should already exist from Alembic migrations
    # We don't create or drop them here

    yield engine

    # Cleanup - dispose of the engine
    engine.dispose()


@pytest.fixture(scope="function")
def test_db(test_engine):
    """Create a test database session with cleanup between tests."""
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()

    # Clear all data from tables before each test (in reverse dependency order)
    try:
        session.execute(text("TRUNCATE TABLE battle_turns, battles, pokemon_moves, pokemon_abilities, pokemon_types, pokemon_stats, moves, pokemons RESTART IDENTITY CASCADE"))
        session.commit()
    except Exception as e:
        session.rollback()
        # If tables don't exist, create them
        Base.metadata.create_all(test_engine)
        session.commit()

    yield session

    # Cleanup - rollback any uncommitted changes and close
    session.rollback()
    session.close()


@pytest.fixture(scope="function")
def client(test_db):
    """Create a test client with database dependency override."""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db_session] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def mock_pokemon_pikachu():
    """Create a mock Pikachu Pokemon object.

    Note: ID is set to 25 to match PokeAPI, but tests should use test_db.refresh()
    after adding to get the actual database-assigned ID.
    """
    pikachu = Pokemon(
        id=25,
        name="pikachu",
        height=4,
        weight=60,
        base_experience=112
    )

    # Add stats (using append to avoid setting pokemon_id directly)
    pikachu.stats.append(PokemonStat(stat_name="hp", base_stat=35, effort=0))
    pikachu.stats.append(PokemonStat(stat_name="attack", base_stat=55, effort=0))
    pikachu.stats.append(PokemonStat(stat_name="defense", base_stat=40, effort=0))
    pikachu.stats.append(PokemonStat(stat_name="special-attack", base_stat=50, effort=0))
    pikachu.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
    pikachu.stats.append(PokemonStat(stat_name="speed", base_stat=90, effort=0))

    # Add types (using append to avoid setting pokemon_id directly)
    type_obj = PokemonType(type_name="electric", slot=1)
    pikachu.types.append(type_obj)

    # Add abilities (using append to avoid setting pokemon_id directly)
    pikachu.abilities.append(PokemonAbility(ability_name="static", is_hidden=False, slot=1))

    return pikachu


@pytest.fixture
def mock_pokemon_charmander():
    """Create a mock Charmander Pokemon object.

    Note: ID is set to 4 to match PokeAPI, but tests should use test_db.refresh()
    after adding to get the actual database-assigned ID.
    """
    charmander = Pokemon(
        id=4,
        name="charmander",
        height=6,
        weight=85,
        base_experience=62
    )

    # Add stats (using append to avoid setting pokemon_id directly)
    charmander.stats.append(PokemonStat(stat_name="hp", base_stat=39, effort=0))
    charmander.stats.append(PokemonStat(stat_name="attack", base_stat=52, effort=0))
    charmander.stats.append(PokemonStat(stat_name="defense", base_stat=43, effort=0))
    charmander.stats.append(PokemonStat(stat_name="special-attack", base_stat=60, effort=0))
    charmander.stats.append(PokemonStat(stat_name="special-defense", base_stat=50, effort=0))
    charmander.stats.append(PokemonStat(stat_name="speed", base_stat=65, effort=0))

    # Add types (using append to avoid setting pokemon_id directly)
    type_obj = PokemonType(type_name="fire", slot=1)
    charmander.types.append(type_obj)

    # Add abilities (using append to avoid setting pokemon_id directly)
    charmander.abilities.append(PokemonAbility(ability_name="blaze", is_hidden=False, slot=1))

    return charmander


@pytest.fixture
def mock_move_thunderbolt():
    """Create a mock Thunderbolt move."""
    return Move(
        id=85,
        name="thunderbolt",
        power=90,
        pp=15,
        accuracy=100,
        priority=0,
        type_name="electric",
        damage_class="special"
    )


@pytest.fixture
def mock_move_ember():
    """Create a mock Ember move."""
    return Move(
        id=52,
        name="ember",
        power=40,
        pp=25,
        accuracy=100,
        priority=0,
        type_name="fire",
        damage_class="special"
    )


# VCR Configuration
@pytest.fixture(scope="module")
def vcr_config():
    """Configure VCR for recording and replaying HTTP interactions."""
    return {
        "cassette_library_dir": "tests/cassettes",
        "record_mode": "once",  # Record once, then replay
        "match_on": ["method", "scheme", "host", "port", "path", "query"],
        "filter_headers": ["authorization"],  # Filter sensitive headers if any
        "decode_compressed_response": True,
    }


@pytest.fixture(scope="module")
def vcr_cassette_dir(request):
    """Return the directory where cassettes should be stored."""
    return os.path.join(os.path.dirname(__file__), "cassettes")

