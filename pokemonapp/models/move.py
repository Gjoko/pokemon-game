from typing import List, Optional

from sqlalchemy import Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pokemonapp.models.base import Base


class Move(Base):
    __tablename__ = "moves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    power: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    pp: Mapped[int] = mapped_column(Integer, nullable=False)
    accuracy: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    type_name: Mapped[str] = mapped_column(String(50), nullable=False)
    damage_class: Mapped[str] = mapped_column(String(50), nullable=False)

    pokemon_moves: Mapped[List["PokemonMove"]] = relationship("PokemonMove", back_populates="move")

    def __repr__(self) -> str:
        return f"<Move(id={self.id}, name='{self.name}', power={self.power})>"

    def is_damaging(self) -> bool:
        return self.power is not None and self.power > 0


class PokemonMove(Base):
    __tablename__ = "pokemon_moves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    move_id: Mapped[int] = mapped_column(Integer, ForeignKey("moves.id"), nullable=False)
    level_learned_at: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    learn_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, default="unknown")

    pokemon: Mapped["Pokemon"] = relationship("Pokemon", back_populates="pokemon_moves")
    move: Mapped["Move"] = relationship("Move", back_populates="pokemon_moves")

    def __repr__(self) -> str:
        return f"<PokemonMove(pokemon_id={self.pokemon_id}, move_id={self.move_id})>"

