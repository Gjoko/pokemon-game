from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator

from generated import PokemonBasic as GeneratedPokemonBasic


class PokemonBasic(BaseModel):
    """Basic Pokemon information."""
    id: int = Field(..., description="Pokemon ID from PokeAPI", example=25)
    name: str = Field(..., description="Pokemon name", example="pikachu")

    model_config = ConfigDict(from_attributes=True)


class MoveInfo(BaseModel):
    """Basic move information."""
    id: int = Field(..., description="Move ID from PokeAPI", example=85)
    name: str = Field(..., description="Move name", example="thunderbolt")
    power: Optional[int] = Field(None, description="Move base power (null for status moves)", example=90)

    model_config = ConfigDict(from_attributes=True)


class BattleTurnSchema(BaseModel):
    """Detailed information about a single battle turn."""
    turn_number: int = Field(..., description="Turn number in the battle", example=1)
    attacker: PokemonBasic = Field(..., description="Pokemon that attacked this turn")
    defender: PokemonBasic = Field(..., description="Pokemon that defended this turn")
    move: Optional[MoveInfo] = Field(None, description="Move used by the attacker")
    damage_dealt: int = Field(..., description="Damage dealt this turn", example=45)
    is_critical: bool = Field(..., description="Whether this was a critical hit", example=False)
    type_effectiveness: float = Field(..., description="Type effectiveness multiplier", example=2.0)
    defender_hp_remaining: int = Field(..., description="Defender's HP after this turn", example=55)
    turn_log: Optional[str] = Field(None, description="Text log of turn events")

    model_config = ConfigDict(from_attributes=True)


class BattleSchema(BaseModel):
    """Complete battle record with all turns."""
    id: int = Field(..., description="Battle ID in database", example=1)
    pokemon1: PokemonBasic = Field(..., description="First Pokemon in battle")
    pokemon2: PokemonBasic = Field(..., description="Second Pokemon in battle")
    winner: PokemonBasic = Field(..., description="Battle winner")
    loser: PokemonBasic = Field(..., description="Battle loser")
    total_turns: int = Field(..., description="Total number of turns in battle", example=5)
    battle_date: datetime = Field(..., description="When the battle occurred")
    battle_type: str = Field(..., description="Type of battle simulation", example="turn-based")
    turns: List[BattleTurnSchema] = Field(..., description="Turn-by-turn battle history")

    model_config = ConfigDict(from_attributes=True)


class BattleHistoryResponse(BaseModel):
    """Battle history and statistics for a Pokemon."""
    pokemon: PokemonBasic = Field(..., description="Pokemon whose history is being retrieved")
    total_battles: int = Field(..., description="Total number of battles", example=10)
    wins: int = Field(..., description="Number of wins", example=7)
    losses: int = Field(..., description="Number of losses", example=3)
    win_rate: str = Field(..., description="Win rate percentage", example="70.0%")
    battles: List[BattleSchema] = Field(..., description="List of all battles")

    model_config = ConfigDict(from_attributes=True)


class AllBattlesResponse(BaseModel):
    """Paginated list of all battles."""
    total_battles: int = Field(..., description="Total number of battles in database", example=100)
    limit: int = Field(..., description="Maximum battles returned", example=50)
    offset: int = Field(..., description="Number of battles skipped", example=0)
    battles: List[BattleSchema] = Field(..., description="List of battle records")

    model_config = ConfigDict(from_attributes=True)


class HealthCheckResponse(BaseModel):
    """API health status."""
    status: str = Field(..., description="Health status", example="healthy")


class RootResponse(BaseModel):
    """API root information."""
    message: str = Field(..., description="Welcome message", example="Pokemon Battle History API")
    endpoints: dict = Field(..., description="Available API endpoints")


class ErrorResponse(BaseModel):
    """Error response."""
    detail: str = Field(..., description="Error message", example="Pokemon 'invalidname' not found")


class PokemonStatSchema(BaseModel):
    """Pokemon stat information."""
    stat_name: str = Field(..., description="Stat name (hp, attack, defense, etc.)", example="attack")
    base_stat: int = Field(..., description="Base stat value", example=55)
    effort: int = Field(..., description="Effort value (EV) yield", example=0)

    model_config = ConfigDict(from_attributes=True)


class PokemonTypeSchema(BaseModel):
    """Pokemon type information."""
    type_name: str = Field(..., description="Type name", example="electric")
    slot: int = Field(..., description="Type slot (1 for primary, 2 for secondary)", example=1)

    model_config = ConfigDict(from_attributes=True)


class PokemonAbilitySchema(BaseModel):
    """Pokemon ability information."""
    ability_name: str = Field(..., description="Ability name", example="static")
    is_hidden: bool = Field(..., description="Whether this is a hidden ability", example=False)
    slot: int = Field(..., description="Ability slot", example=1)

    model_config = ConfigDict(from_attributes=True)


class PokemonMoveSchema(BaseModel):
    """Pokemon move learning information."""
    move: MoveInfo = Field(..., description="Move details")
    level_learned_at: Optional[int] = Field(None, description="Level at which move is learned", example=10)
    learn_method: Optional[str] = Field(None, description="How the move is learned", example="level-up")

    model_config = ConfigDict(from_attributes=True)


class MoveDetailSchema(BaseModel):
    """Detailed move information."""
    id: int = Field(..., description="Move ID", example=85)
    name: str = Field(..., description="Move name", example="thunderbolt")
    power: Optional[int] = Field(None, description="Move base power", example=90)
    pp: int = Field(..., description="Power Points (max uses)", example=15)
    accuracy: Optional[int] = Field(None, description="Move accuracy (1-100)", example=100)
    priority: int = Field(..., description="Move priority (-7 to +5)", example=0)
    type_name: str = Field(..., description="Move type", example="electric")
    damage_class: str = Field(..., description="Damage class (physical, special, status)", example="special")

    model_config = ConfigDict(from_attributes=True)


class PokemonDetailResponse(BaseModel):
    """Complete Pokemon details."""
    id: int = Field(..., description="Pokemon ID", example=25)
    name: str = Field(..., description="Pokemon name", example="pikachu")
    height: int = Field(..., description="Height in decimeters", example=4)
    weight: int = Field(..., description="Weight in hectograms", example=60)
    base_experience: Optional[int] = Field(None, description="Base experience yield", example=112)
    sprite_url: str = Field(..., description="URL to Pokemon sprite image", example="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png")
    stats: List[PokemonStatSchema] = Field(..., description="Pokemon stats (HP, Attack, Defense, etc.)")
    types: List[PokemonTypeSchema] = Field(..., description="Pokemon types (1-2 types)")
    abilities: List[PokemonAbilitySchema] = Field(..., description="Pokemon abilities")
    moves: List[MoveDetailSchema] = Field(..., description="Pokemon moves")
    total_stats: int = Field(..., description="Sum of all base stats", example=320)

    model_config = ConfigDict(from_attributes=True)


class BattleRequest(BaseModel):
    """Request to create a battle between two Pokemon."""
    first_pokemon: str = Field(
        ...,
        description="First Pokemon name or ID",
        example="pikachu"
    )
    second_pokemon: str = Field(
        ...,
        description="Second Pokemon name or ID",
        example="charizard"
    )

    model_config = ConfigDict(from_attributes=True)

    @field_validator('first_pokemon', 'second_pokemon')
    @classmethod
    def validate_and_trim_pokemon(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError('Pokemon name or ID must be a string')
        trimmed = v.strip()
        if not trimmed:
            raise ValueError('Pokemon name or ID cannot be empty or whitespace')
        return trimmed


class BattleTurnDetail(BaseModel):
    """Detailed turn information for battle response."""
    turn_number: int = Field(..., description="Turn number", example=1)
    attacker_name: str = Field(..., description="Name of attacking Pokemon", example="pikachu")
    defender_name: str = Field(..., description="Name of defending Pokemon", example="charizard")
    move_name: str = Field(..., description="Name of move used", example="thunderbolt")
    move_power: Optional[int] = Field(None, description="Base power of move", example=90)
    move_type: str = Field(..., description="Type of move", example="electric")
    damage_dealt: int = Field(..., description="Damage dealt this turn", example=45)
    is_critical: bool = Field(..., description="Whether this was a critical hit", example=False)
    type_effectiveness: float = Field(..., description="Type effectiveness multiplier", example=2.0)
    defender_hp_remaining: int = Field(..., description="Defender's HP after turn", example=55)
    attacker_hp_remaining: int = Field(..., description="Attacker's HP after turn", example=100)
    log_entries: List[str] = Field(..., description="Text log entries for this turn")

    model_config = ConfigDict(from_attributes=True)


class BattleResponse(BaseModel):
    """Complete battle result with turn-by-turn details."""
    battle_id: int = Field(..., description="Battle ID in database", example=1)
    pokemon1: GeneratedPokemonBasic = Field(..., description="First Pokemon")
    pokemon2: GeneratedPokemonBasic = Field(..., description="Second Pokemon")
    winner: GeneratedPokemonBasic = Field(..., description="Battle winner")
    loser: GeneratedPokemonBasic = Field(..., description="Battle loser")
    total_turns: int = Field(..., description="Total number of turns", example=5)
    battle_type: str = Field(..., description="Type of battle", example="turn-based")
    battle_date: datetime = Field(..., description="When the battle occurred")
    turns: List[BattleTurnDetail] = Field(..., description="Turn-by-turn battle details")
    battle_log: List[str] = Field(..., description="Complete battle log")

    model_config = ConfigDict(from_attributes=True)

