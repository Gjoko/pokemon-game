from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from concurrent.futures import ThreadPoolExecutor, as_completed

from pokemonapp.models.pokemon import Pokemon, PokemonStat, PokemonType, PokemonAbility
from pokemonapp.models.move import Move, PokemonMove
from pokemonapp.api.pokeapi_client import PokeAPIClient
import random


class PokemonService:
    def __init__(self, db_session: Session, api_client: PokeAPIClient):
        self.db = db_session
        self.api_client = api_client

    def get_or_fetch_pokemon(self, name: str) -> Optional[Pokemon]:
        pokemon = self.db.query(Pokemon).filter(Pokemon.name == name.lower()).first()
        if pokemon:
            return pokemon
        return self.fetch_and_save_pokemon(name)

    def fetch_and_save_pokemon(self, name: str) -> Optional[Pokemon]:
        data = self.api_client.get_pokemon(name)
        if not data:
            return None

        pokemon = Pokemon(
            id=data["id"],
            name=data["name"],
            height=data["height"],
            weight=data["weight"],
            base_experience=data.get("base_experience")
        )

        for stat_data in data.get("stats", []):
            stat = PokemonStat(
                stat_name=stat_data["stat"]["name"],
                base_stat=stat_data["base_stat"],
                effort=stat_data["effort"]
            )
            pokemon.stats.append(stat)

        for type_data in data.get("types", []):
            ptype = PokemonType(
                type_name=type_data["type"]["name"],
                slot=type_data["slot"]
            )
            pokemon.types.append(ptype)

        for ability_data in data.get("abilities", []):
            ability = PokemonAbility(
                ability_name=ability_data["ability"]["name"],
                is_hidden=ability_data.get("is_hidden", False),
                slot=ability_data["slot"]
            )
            pokemon.abilities.append(ability)

        moves_data = data.get("moves", [])
        if moves_data:
            move_names = [move_entry["move"]["name"] for move_entry in moves_data[:50]]
            all_moves = self._fetch_moves_parallel(move_names, max_workers=10)

            damaging_moves = [move for move in all_moves if move.is_damaging()]

            if damaging_moves:
                selected_moves = random.sample(damaging_moves, min(4, len(damaging_moves)))
                for move in selected_moves:
                    pokemon_move = PokemonMove(move=move)
                    pokemon.pokemon_moves.append(pokemon_move)

        self.db.add(pokemon)
        self.db.commit()
        self.db.refresh(pokemon)

        return pokemon

    def _fetch_moves_parallel(self, move_names: List[str], max_workers: int = 10) -> List[Move]:
        """
        Fetch multiple moves in parallel using ThreadPoolExecutor.

        This method:
        1. Checks which moves are already in the database
        2. Fetches missing moves in parallel (concurrent API calls)
        3. Waits for all responses to complete
        4. Bulk inserts all new moves in a single database transaction

        Args:
            move_names: List of move names to fetch
            max_workers: Maximum number of parallel API calls (default: 10)

        Returns:
            List of Move objects (both existing and newly fetched)
        """
        moves = []

        existing_moves = self.db.query(Move).filter(Move.name.in_(move_names)).all()
        existing_move_names = {move.name for move in existing_moves}
        moves.extend(existing_moves)

        missing_move_names = [name for name in move_names if name not in existing_move_names]

        if missing_move_names:
            new_moves = []

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_name = {
                    executor.submit(self.api_client.get_move, name): name
                    for name in missing_move_names
                }

                for future in as_completed(future_to_name):
                    move_name = future_to_name[future]
                    try:
                        move_data = future.result()
                        if move_data:
                            move = Move(
                                id=move_data.id,
                                name=move_data.name,
                                power=move_data.power,
                                pp=move_data.pp,
                                accuracy=move_data.accuracy,
                                priority=move_data.priority,
                                type_name=move_data.type.name,
                                damage_class=move_data.damage_class.name
                            )
                            new_moves.append(move)
                    except Exception as e:
                        print(f"Failed to fetch move {move_name}: {e}")

            if new_moves:
                for move in new_moves:
                    self.db.add(move)

                self.db.commit()

                for move in new_moves:
                    self.db.refresh(move)

                moves.extend(new_moves)

        return moves

    def _get_or_create_move(self, move_name: str) -> Optional[Move]:
        """
        Legacy method for fetching a single move.
        Kept for backward compatibility but prefer _fetch_moves_parallel for multiple moves.
        """
        move = self.db.query(Move).filter(Move.name == move_name).first()
        if move:
            return move

        move_data = self.api_client.get_move(move_name)
        if not move_data:
            return None

        move = Move(
            id=move_data.id,
            name=move_data.name,
            power=move_data.power,
            pp=move_data.pp,
            accuracy=move_data.accuracy,
            priority=move_data.priority,
            type_name=move_data.type.name,
            damage_class=move_data.damage_class.name
        )

        self.db.add(move)
        self.db.commit()
        self.db.refresh(move)

        return move

