import os
from datetime import datetime
from typing import List

from sqlalchemy import Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pokemonapp.models.base import Base


class Pokemon(Base):
    __tablename__ = "pokemons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    weight: Mapped[int] = mapped_column(Integer, nullable=False)
    base_experience: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    stats: Mapped[List["PokemonStat"]] = relationship("PokemonStat", back_populates="pokemon", cascade="all, delete-orphan")
    types: Mapped[List["PokemonType"]] = relationship("PokemonType", back_populates="pokemon", cascade="all, delete-orphan")
    abilities: Mapped[List["PokemonAbility"]] = relationship("PokemonAbility", back_populates="pokemon", cascade="all, delete-orphan")
    pokemon_moves: Mapped[List["PokemonMove"]] = relationship("PokemonMove", back_populates="pokemon", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Pokemon(id={self.id}, name='{self.name}')>"

    def get_total_stats(self) -> int:
        return sum(stat.base_stat for stat in self.stats)

    def get_stat_by_name(self, stat_name: str) -> int:
        for stat in self.stats:
            if stat.stat_name == stat_name:
                return stat.base_stat
        return 0

    def get_damaging_moves(self):
        from pokemonapp.models.move import Move
        return [pm.move for pm in self.pokemon_moves if pm.move.is_damaging()]

    def get_sprite_url(self) -> str:
        template = os.getenv(
            "POKEMON_SPRITE_URL_TEMPLATE",
            "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
        )
        return template.format(pokemon_id=self.id)

    def display_card(self) -> str:
        card = f"\n{'='*50}\n"
        card += f"  POKEMON ID CARD\n"
        card += f"{'='*50}\n"
        card += f"  Name: {self.name.upper()}\n"
        card += f"  ID: #{self.id}\n"
        card += f"  Height: {self.height / 10}m\n"
        card += f"  Weight: {self.weight / 10}kg\n"
        card += f"  Base Experience: {self.base_experience}\n"
        card += f"\n  Types:\n"
        for ptype in sorted(self.types, key=lambda x: x.slot):
            card += f"    - {ptype.type_name.upper()}\n"
        card += f"\n  Abilities:\n"
        for ability in self.abilities:
            hidden = " (Hidden)" if ability.is_hidden else ""
            card += f"    - {ability.ability_name.title()}{hidden}\n"
        card += f"\n  Stats:\n"
        for stat in self.stats:
            card += f"    {stat.stat_name.upper()}: {stat.base_stat}\n"
        card += f"  TOTAL STATS: {self.get_total_stats()}\n"
        card += f"{'='*50}\n"
        return card


class PokemonStat(Base):
    __tablename__ = "pokemon_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    stat_name: Mapped[str] = mapped_column(String(50), nullable=False)
    base_stat: Mapped[int] = mapped_column(Integer, nullable=False)
    effort: Mapped[int] = mapped_column(Integer, default=0)

    pokemon: Mapped["Pokemon"] = relationship("Pokemon", back_populates="stats")

    def __repr__(self) -> str:
        return f"<PokemonStat(pokemon_id={self.pokemon_id}, stat='{self.stat_name}', value={self.base_stat})>"


class PokemonType(Base):
    __tablename__ = "pokemon_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    type_name: Mapped[str] = mapped_column(String(50), nullable=False)
    slot: Mapped[int] = mapped_column(Integer, nullable=False)

    pokemon: Mapped["Pokemon"] = relationship("Pokemon", back_populates="types")

    def __repr__(self) -> str:
        return f"<PokemonType(pokemon_id={self.pokemon_id}, type='{self.type_name}')>"


class PokemonAbility(Base):
    __tablename__ = "pokemon_abilities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(Integer, ForeignKey("pokemons.id"), nullable=False)
    ability_name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_hidden: Mapped[bool] = mapped_column(default=False)
    slot: Mapped[int] = mapped_column(Integer, nullable=False)

    pokemon: Mapped["Pokemon"] = relationship("Pokemon", back_populates="abilities")

    def __repr__(self) -> str:
        return f"<PokemonAbility(pokemon_id={self.pokemon_id}, ability='{self.ability_name}')>"

