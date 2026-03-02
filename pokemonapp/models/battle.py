from datetime import datetime
from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import Integer, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pokemonapp.models.base import Base

if TYPE_CHECKING:
    from pokemonapp.api.schemas import BattleSchema, BattleTurnSchema


class Battle(Base):
    __tablename__ = "battles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon1_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    pokemon2_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    winner_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    loser_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    total_turns: Mapped[int] = mapped_column(Integer, nullable=False)
    battle_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    battle_type: Mapped[str] = mapped_column(String(50), default="turn-based", nullable=False)

    pokemon1: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[pokemon1_id])
    pokemon2: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[pokemon2_id])
    winner: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[winner_id])
    loser: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[loser_id])
    turns: Mapped[List["BattleTurn"]] = relationship("BattleTurn", back_populates="battle", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Battle(id={self.id}, pokemon1_id={self.pokemon1_id}, pokemon2_id={self.pokemon2_id}, winner_id={self.winner_id})>"

    def to_dict(self) -> dict:
        """
        Convert Battle model to dictionary using Pydantic schema.

        This method automatically handles all fields defined in BattleSchema,
        so adding new fields to the schema will automatically include them
        without modifying this method.
        """
        from pokemonapp.api.schemas import BattleSchema
        return BattleSchema.model_validate(self).model_dump(mode='json')


class BattleTurn(Base):
    __tablename__ = "battle_turns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    battle_id: Mapped[int] = mapped_column(Integer, ForeignKey("battles.id"), nullable=False)
    turn_number: Mapped[int] = mapped_column(Integer, nullable=False)
    attacker_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    defender_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    move_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("moves.id"), nullable=True)
    damage_dealt: Mapped[int] = mapped_column(Integer, nullable=False)
    is_critical: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    type_effectiveness: Mapped[float] = mapped_column(nullable=False, default=1.0)
    defender_hp_remaining: Mapped[int] = mapped_column(Integer, nullable=False)
    turn_log: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    battle: Mapped["Battle"] = relationship("Battle", back_populates="turns")
    attacker: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[attacker_id])
    defender: Mapped["Pokemon"] = relationship("Pokemon", foreign_keys=[defender_id])
    move: Mapped[Optional["Move"]] = relationship("Move")

    def __repr__(self) -> str:
        return f"<BattleTurn(id={self.id}, battle_id={self.battle_id}, turn_number={self.turn_number})>"

    def to_dict(self) -> dict:
        """
        Convert BattleTurn model to dictionary using Pydantic schema.

        This method automatically handles all fields defined in BattleTurnSchema,
        so adding new fields to the schema will automatically include them
        without modifying this method.
        """
        from pokemonapp.api.schemas import BattleTurnSchema
        return BattleTurnSchema.model_validate(self).model_dump(mode='json')

