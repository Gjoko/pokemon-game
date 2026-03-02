import random
from typing import TYPE_CHECKING

from pokemonapp.battle.type_effectiveness import get_type_effectiveness

if TYPE_CHECKING:
    from pokemonapp.models.pokemon import Pokemon
    from pokemonapp.models.move import Move


class DamageCalculator:
    @staticmethod
    def calculate_damage(
        attacker: "Pokemon",
        defender: "Pokemon",
        move: "Move",
        is_critical: bool = False,
        level: int = 50
    ) -> int:
        if not move.power or move.power == 0:
            return 0

        if move.damage_class == "physical":
            attack = attacker.get_stat_by_name("attack")
            defense = defender.get_stat_by_name("defense")
        elif move.damage_class == "special":
            attack = attacker.get_stat_by_name("special-attack")
            defense = defender.get_stat_by_name("special-defense")
        else:
            return 0

        if defense == 0:
            defense = 1

        base = ((2 * level / 5 + 2) * move.power * attack / defense / 50 + 2)
        base = int(base)

        critical = 1.5 if is_critical else 1.0
        random_factor = random.randint(85, 100) / 100
        stab = 1.5 if DamageCalculator._has_stab(attacker, move) else 1.0

        defender_types = [t.type_name for t in defender.types]
        type_effectiveness = get_type_effectiveness(move.type_name, defender_types)

        damage = base * critical * random_factor * stab * type_effectiveness
        damage = int(damage)

        if damage == 0 and type_effectiveness > 0:
            damage = 1

        return damage

    @staticmethod
    def _has_stab(pokemon: "Pokemon", move: "Move") -> bool:
        pokemon_types = [t.type_name for t in pokemon.types]
        return move.type_name in pokemon_types

    @staticmethod
    def calculate_critical_hit_chance() -> bool:
        return random.randint(1, 24) == 1

