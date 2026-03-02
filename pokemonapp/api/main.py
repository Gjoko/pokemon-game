from typing import Union
from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from pokemonapp.database import get_db_session
from pokemonapp.models.battle import Battle
from pokemonapp.models.pokemon import Pokemon
from generated import (
    BattleHistoryResponse,
    AllBattlesResponse,
    HealthCheckResponse,
    RootResponse,
    ErrorResponse,
    PokemonDetailResponse,
    PokemonStatSchema,
    PokemonTypeSchema,
    PokemonAbilitySchema,
    MoveDetailSchema,
    BattleSchema,
    BattleTurnSchema,
    PokemonBasic,
    MoveInfo,
)
from pokemonapp.api.schemas import (
    BattleRequest,
    BattleResponse,
    BattleTurnDetail,
)
from pokemonapp.api.pokeapi_client import PokeAPIClient
from pokemonapp.services.pokemon_service import PokemonService
from pokemonapp.battle.simulator import BattleSimulator

app = FastAPI(
    title="Pokemon Battle Simulator API",
    description="""
    A comprehensive Pokemon Battle Simulator with turn-based combat system.

    ## Features

    * **Pokemon Data**: Fetch detailed Pokemon information from PokeAPI with database caching
    * **Turn-Based Battles**: Simulate realistic Pokemon battles using Bulbapedia damage formula
    * **Battle History**: Track and retrieve complete battle history with turn-by-turn details
    * **Type Effectiveness**: Full 18-type effectiveness chart with STAB and critical hits
    * **Move System**: Complete move database with power, accuracy, PP, and damage classes

    ## Battle System

    The battle simulator uses the Pokemon Generation V+ damage formula:
    ```
    Damage = ((((2 * Level / 5 + 2) * Power * A/D) / 50) + 2) * Modifiers
    ```

    Modifiers include:
    - Type effectiveness (0x, 0.25x, 0.5x, 1x, 2x, 4x)
    - STAB (Same Type Attack Bonus): 1.5x
    - Critical hits: 1.5x
    - Random factor: 0.85-1.0

    ## Data Sources

    - Pokemon data: [PokeAPI](https://pokeapi.co/)
    - Battle mechanics: Bulbapedia damage formula
    - Database: PostgreSQL with SQLAlchemy ORM
    """,
    version="1.0.0",
    contact={
        "name": "Pokemon Battle Simulator",
        "url": "https://github.com/yourusername/pokemonapp",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
)


def get_db():
    db_gen = get_db_session()
    db = next(db_gen)
    try:
        yield db
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass


def validate_and_trim_param(param: Union[str, int], param_name: str = "parameter") -> Union[str, int]:
    if isinstance(param, str):
        trimmed = param.strip()
        if not trimmed:
            raise HTTPException(
                status_code=400,
                detail=f"{param_name} cannot be empty or whitespace"
            )
        return trimmed
    return param


@app.get(
    "/",
    response_model=RootResponse,
    summary="API Root",
    description="Get API information and available endpoints",
    tags=["Info"],
    responses={
        200: {
            "description": "API information with list of available endpoints",
            "model": RootResponse
        }
    }
)
def root():
    """
    Get API root information.

    Returns a welcome message and a list of all available endpoints with their descriptions.
    This is useful for discovering the API capabilities.
    """
    return {
        "message": "Pokemon Battle History API",
        "endpoints": {
            "/pokemon/{pokemon_name_or_id}": "Get Pokemon details by name or ID",
            "/battles/battle": "POST - Initiate a battle between two Pokemon",
            "/battles/{pokemon_name_or_id}": "Get battle history for a Pokemon by name or ID",
            "/battles": "Get all battles",
            "/health": "Health check",
            "/docs": "Swagger UI documentation",
            "/redoc": "ReDoc documentation"
        }
    }


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Check if the API is running and healthy",
    tags=["Info"],
    responses={
        200: {
            "description": "API is healthy and running",
            "model": HealthCheckResponse
        }
    }
)
def health_check():
    """
    Health check endpoint.

    Returns the health status of the API. Useful for monitoring and load balancers.
    """
    return {"status": "healthy"}


@app.get(
    "/pokemon/{pokemon_name_or_id}",
    response_model=PokemonDetailResponse,
    summary="Get Pokemon Details",
    description="Retrieve comprehensive Pokemon information by name or ID",
    tags=["Pokemon"],
    responses={
        200: {
            "description": "Pokemon details retrieved successfully",
            "model": PokemonDetailResponse
        },
        400: {
            "description": "Invalid parameter - empty or whitespace-only value",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "pokemon_name_or_id cannot be empty or whitespace"}
                }
            }
        },
        404: {
            "description": "Pokemon not found in database or PokeAPI",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "Pokemon 'invalidname' not found"}
                }
            }
        }
    }
)
def get_pokemon_details(
    pokemon_name_or_id: Union[str, int],
    db: Session = Depends(get_db)
):
    """
    Get detailed Pokemon information.

    Fetches comprehensive Pokemon data including:
    - Basic info (ID, name, height, weight, base experience)
    - Stats (HP, Attack, Defense, Special Attack, Special Defense, Speed)
    - Types (primary and secondary)
    - Abilities (including hidden abilities)
    - Moves (with power, PP, accuracy, type, damage class)
    - Sprite URL
    - Total stats calculation

    The data is first checked in the local database cache. If not found,
    it's fetched from PokeAPI and cached for future requests.

    **Parameters:**
    - **pokemon_name_or_id**: Pokemon name (e.g., "pikachu") or ID (e.g., 25)

    **Returns:**
    - Complete Pokemon details with all stats, types, abilities, and moves

    **Errors:**
    - **400**: Parameter is empty or contains only whitespace
    - **404**: Pokemon not found in database or PokeAPI
    """
    pokemon_name_or_id = validate_and_trim_param(pokemon_name_or_id, "pokemon_name_or_id")
    api_client = PokeAPIClient()
    pokemon_service = PokemonService(db, api_client)
    pokemon = None
    try:
        pokemon_id = int(pokemon_name_or_id)
        pokemon = db.query(Pokemon).filter(Pokemon.id == pokemon_id).first()
        if not pokemon:
            pokemon = pokemon_service.get_or_fetch_pokemon(str(pokemon_id))
    except ValueError:
        pokemon = pokemon_service.get_or_fetch_pokemon(str(pokemon_name_or_id).lower())

    if not pokemon:
        raise HTTPException(
            status_code=404,
            detail=f"Pokemon '{pokemon_name_or_id}' not found"
        )

    # Build the response with all Pokemon details
    return {
        "id": pokemon.id,
        "name": pokemon.name,
        "height": pokemon.height,
        "weight": pokemon.weight,
        "base_experience": pokemon.base_experience,
        "sprite_url": pokemon.get_sprite_url(),
        "stats": [
            {
                "stat_name": stat.stat_name,
                "base_stat": stat.base_stat,
                "effort": stat.effort
            }
            for stat in pokemon.stats
        ],
        "types": [
            {
                "type_name": ptype.type_name,
                "slot": ptype.slot
            }
            for ptype in sorted(pokemon.types, key=lambda x: x.slot)
        ],
        "abilities": [
            {
                "ability_name": ability.ability_name,
                "is_hidden": ability.is_hidden,
                "slot": ability.slot
            }
            for ability in pokemon.abilities
        ],
        "moves": [
            {
                "id": pm.move.id,
                "name": pm.move.name,
                "power": pm.move.power,
                "pp": pm.move.pp,
                "accuracy": pm.move.accuracy,
                "priority": pm.move.priority,
                "type_name": pm.move.type_name,
                "damage_class": pm.move.damage_class
            }
            for pm in pokemon.pokemon_moves
        ],
        "total_stats": pokemon.get_total_stats()
    }


@app.get(
    "/battles/{pokemon_name_or_id}",
    response_model=BattleHistoryResponse,
    summary="Get Pokemon Battle History",
    description="Retrieve complete battle history and statistics for a specific Pokemon",
    tags=["Battles"],
    responses={
        200: {
            "description": "Battle history retrieved successfully",
            "model": BattleHistoryResponse
        },
        400: {
            "description": "Invalid parameter - empty or whitespace-only value",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "pokemon_name_or_id cannot be empty or whitespace"}
                }
            }
        },
        404: {
            "description": "Pokemon not found in database or PokeAPI",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "Pokemon 'invalidname' not found"}
                }
            }
        }
    }
)
def get_battle_history(
    pokemon_name_or_id: Union[str, int],
    db: Session = Depends(get_db)
):
    """
    Get battle history for a specific Pokemon.

    Retrieves all battles involving the specified Pokemon, including:
    - Total number of battles
    - Wins and losses count
    - Win rate percentage
    - Detailed battle records with turn-by-turn information

    Each battle record includes:
    - Battle participants (Pokemon 1 and Pokemon 2)
    - Winner and loser
    - Total turns
    - Battle date and time
    - Battle type (turn-based or stat-based)
    - Complete turn history with damage, moves, and effectiveness

    **Parameters:**
    - **pokemon_name_or_id**: Pokemon name (e.g., "charizard") or ID (e.g., 6)

    **Returns:**
    - Battle statistics and complete history for the Pokemon
    - Returns empty battle list if Pokemon has no battle history

    **Errors:**
    - **400**: Parameter is empty or contains only whitespace
    - **404**: Pokemon not found in database or PokeAPI
    """
    pokemon_name_or_id = validate_and_trim_param(pokemon_name_or_id, "pokemon_name_or_id")
    api_client = PokeAPIClient()
    pokemon_service = PokemonService(db, api_client)
    pokemon = None
    try:
        pokemon_id = int(pokemon_name_or_id)
        pokemon = db.query(Pokemon).filter(Pokemon.id == pokemon_id).first()
        if not pokemon:
            pokemon = pokemon_service.get_or_fetch_pokemon(str(pokemon_id))
    except ValueError:
        pokemon = pokemon_service.get_or_fetch_pokemon(str(pokemon_name_or_id).lower())

    if not pokemon:
        raise HTTPException(
            status_code=404,
            detail=f"Pokemon '{pokemon_name_or_id}' not found"
        )

    battles = db.query(Battle).filter(
        (Battle.pokemon1_id == pokemon.id) | (Battle.pokemon2_id == pokemon.id)
    ).order_by(Battle.battle_date.desc()).all()

    if not battles:
        return {
            "pokemon": {
                "id": pokemon.id,
                "name": pokemon.name
            },
            "total_battles": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": "0.0%",
            "battles": []
        }

    wins = sum(1 for b in battles if b.winner_id == pokemon.id)
    losses = len(battles) - wins

    return {
        "pokemon": {
            "id": pokemon.id,
            "name": pokemon.name
        },
        "total_battles": len(battles),
        "wins": wins,
        "losses": losses,
        "win_rate": f"{(wins / len(battles) * 100):.1f}%",
        "battles": [battle.to_dict() for battle in battles]
    }


@app.get(
    "/battles",
    response_model=AllBattlesResponse,
    summary="Get All Battles",
    description="Retrieve all battles with pagination support",
    tags=["Battles"],
    responses={
        200: {
            "description": "List of battles retrieved successfully",
            "model": AllBattlesResponse
        },
        422: {
            "description": "Invalid query parameters (limit or offset out of range)",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": [{"loc": ["query", "limit"], "msg": "ensure this value is less than or equal to 100", "type": "value_error"}]}
                }
            }
        }
    }
)
def get_all_battles(
    limit: int = Query(default=50, ge=1, le=100, description="Maximum number of battles to return (1-100)"),
    offset: int = Query(default=0, ge=0, description="Number of battles to skip for pagination"),
    db: Session = Depends(get_db)
):
    """
    Get all battles with pagination.

    Retrieves a paginated list of all battles in the database, ordered by most recent first.

    **Query Parameters:**
    - **limit**: Maximum number of battles to return (1-100, default: 50)
    - **offset**: Number of battles to skip for pagination (default: 0)

    **Returns:**
    - Total count of all battles in database
    - Current limit and offset values
    - List of battle records with complete details

    **Pagination Example:**
    - First page: `?limit=50&offset=0`
    - Second page: `?limit=50&offset=50`
    - Third page: `?limit=50&offset=100`

    **Errors:**
    - **422**: Invalid query parameters (limit > 100 or < 1, offset < 0)
    """
    battles = db.query(Battle).order_by(
        Battle.battle_date.desc()
    ).limit(limit).offset(offset).all()

    total_battles = db.query(Battle).count()

    return {
        "total_battles": total_battles,
        "limit": limit,
        "offset": offset,
        "battles": [battle.to_dict() for battle in battles]
    }


@app.post(
    "/battles/battle",
    response_model=BattleResponse,
    summary="Create Pokemon Battle",
    description="Simulate a turn-based battle between two Pokemon",
    tags=["Battles"],
    responses={
        200: {
            "description": "Battle completed successfully",
            "model": BattleResponse
        },
        400: {
            "description": "Invalid request - empty or whitespace-only Pokemon names",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "Pokemon name or ID cannot be empty or whitespace"}
                }
            }
        },
        404: {
            "description": "One or both Pokemon not found",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "examples": {
                        "first_pokemon_not_found": {
                            "summary": "First Pokemon not found",
                            "value": {"detail": "Pokemon 'invalidname' not found"}
                        },
                        "second_pokemon_not_found": {
                            "summary": "Second Pokemon not found",
                            "value": {"detail": "Pokemon 'anotherbadname' not found"}
                        }
                    }
                }
            }
        },
        422: {
            "description": "Validation error - invalid request body format",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "first_pokemon"],
                                "msg": "field required",
                                "type": "value_error.missing"
                            }
                        ]
                    }
                }
            }
        },
        500: {
            "description": "Internal server error - battle not saved to database",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {"detail": "Battle was not saved to database"}
                }
            }
        }
    }
)
def create_battle(
    battle_request: BattleRequest,
    db: Session = Depends(get_db)
):
    """
    Simulate a Pokemon battle.

    Creates and simulates a turn-based battle between two Pokemon using the
    Bulbapedia damage formula with full type effectiveness, STAB, and critical hits.

    ## Battle Mechanics

    The battle uses the Pokemon Generation V+ damage formula:
    ```
    Damage = ((((2 * Level / 5 + 2) * Power * A/D) / 50) + 2) * Modifiers
    ```

    **Modifiers include:**
    - **Type Effectiveness**: 0x (immune), 0.25x, 0.5x, 1x, 2x, 4x (super effective)
    - **STAB** (Same Type Attack Bonus): 1.5x when move type matches Pokemon type
    - **Critical Hit**: 1.5x damage (6.25% chance)
    - **Random Factor**: 0.85-1.0 variation

    ## Battle Flow

    1. Both Pokemon start at full HP (calculated from base stats)
    2. Speed determines who attacks first each turn
    3. Attacker selects a random damaging move
    4. Damage is calculated using the formula above
    5. Battle continues until one Pokemon reaches 0 HP
    6. Complete battle history is saved to database

    ## Request Body

    ```json
    {
        "first_pokemon": "pikachu",
        "second_pokemon": "charizard"
    }
    ```

    Both fields accept:
    - Pokemon name (case-insensitive): "pikachu", "Charizard"
    - Pokemon ID (as string): "25", "6"

    ## Response

    Returns complete battle details including:
    - Battle ID (database record)
    - Both Pokemon participants
    - Winner and loser
    - Total turns
    - Turn-by-turn breakdown with:
      - Attacker and defender
      - Move used (name, power, type)
      - Damage dealt
      - Critical hit status
      - Type effectiveness multiplier
      - Remaining HP
      - Turn log entries
    - Complete battle log

    **Errors:**
    - **400**: Pokemon name/ID is empty or whitespace-only
    - **404**: One or both Pokemon not found in database or PokeAPI
    - **422**: Invalid request body (missing fields, wrong types)
    - **500**: Battle simulation succeeded but failed to save to database
    """
    api_client = PokeAPIClient()

    try:
        pokemon_service = PokemonService(db, api_client)

        pokemon1 = None
        try:
            pokemon1_id = int(battle_request.first_pokemon)
            pokemon1 = db.query(Pokemon).filter(Pokemon.id == pokemon1_id).first()
            if not pokemon1:
                pokemon1 = pokemon_service.get_or_fetch_pokemon(str(pokemon1_id))
        except ValueError:
            pokemon1 = pokemon_service.get_or_fetch_pokemon(battle_request.first_pokemon.lower())

        if not pokemon1:
            raise HTTPException(
                status_code=404,
                detail=f"Pokemon '{battle_request.first_pokemon}' not found"
            )

        pokemon2 = None
        try:
            pokemon2_id = int(battle_request.second_pokemon)
            pokemon2 = db.query(Pokemon).filter(Pokemon.id == pokemon2_id).first()
            if not pokemon2:
                pokemon2 = pokemon_service.get_or_fetch_pokemon(str(pokemon2_id))
        except ValueError:
            pokemon2 = pokemon_service.get_or_fetch_pokemon(battle_request.second_pokemon.lower())

        if not pokemon2:
            raise HTTPException(
                status_code=404,
                detail=f"Pokemon '{battle_request.second_pokemon}' not found"
            )

        # Create battle simulator with database session
        battle_simulator = BattleSimulator(db_session=db)

        # Simulate the battle
        winner, loser, battle_details = battle_simulator.simulate_turn_based_battle(
            pokemon1, pokemon2
        )

        # Get the saved battle from database (most recent battle)
        saved_battle = db.query(Battle).order_by(Battle.battle_date.desc()).first()

        if not saved_battle:
            raise HTTPException(
                status_code=500,
                detail="Battle was not saved to database"
            )

        # Build detailed turn information from battle_details
        battle_log = battle_details.get("battle_log", [])

        # Parse turns from the saved battle
        turn_details = []
        for turn in saved_battle.turns:
            turn_details.append({
                "turn_number": turn.turn_number,
                "attacker_name": turn.attacker.name,
                "defender_name": turn.defender.name,
                "move_name": turn.move.name if turn.move else "Unknown",
                "move_power": turn.move.power if turn.move else None,
                "move_type": turn.move.type_name if turn.move else "normal",
                "damage_dealt": turn.damage_dealt,
                "is_critical": turn.is_critical,
                "type_effectiveness": turn.type_effectiveness,
                "defender_hp_remaining": turn.defender_hp_remaining,
                "attacker_hp_remaining": 0,  # We'll need to track this
                "log_entries": turn.turn_log.split("\n") if turn.turn_log else []
            })

        # Return complete battle response
        return {
            "battle_id": saved_battle.id,
            "pokemon1": {
                "id": pokemon1.id,
                "name": pokemon1.name
            },
            "pokemon2": {
                "id": pokemon2.id,
                "name": pokemon2.name
            },
            "winner": {
                "id": winner.id,
                "name": winner.name
            },
            "loser": {
                "id": loser.id,
                "name": loser.name
            },
            "total_turns": saved_battle.total_turns,
            "battle_type": saved_battle.battle_type,
            "battle_date": saved_battle.battle_date,
            "turns": turn_details,
            "battle_log": battle_log
        }

    finally:
        # Close API client
        api_client.close()

