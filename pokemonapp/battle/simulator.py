import random
from typing import Tuple, List, Dict, Any, Optional
from sqlalchemy.orm import Session
from pokemonapp.models.pokemon import Pokemon
from pokemonapp.models.move import Move
from pokemonapp.models.battle import Battle, BattleTurn
from pokemonapp.battle.damage_calculator import DamageCalculator
from pokemonapp.battle.type_effectiveness import get_type_effectiveness, get_effectiveness_message


class BattleSimulator:
    def __init__(self, level: int = 50, max_turns: int = 100, db_session: Optional[Session] = None):
        self.level = level
        self.max_turns = max_turns
        self.damage_calculator = DamageCalculator()
        self.db_session = db_session

    def simulate_turn_based_battle(
        self, pokemon1: Pokemon, pokemon2: Pokemon
    ) -> Tuple[Pokemon, Pokemon, Dict[str, Any]]:
        p1_max_hp = pokemon1.get_stat_by_name("hp")
        p2_max_hp = pokemon2.get_stat_by_name("hp")
        p1_current_hp = p1_max_hp
        p2_current_hp = p2_max_hp

        p1_moves = pokemon1.get_damaging_moves()
        p2_moves = pokemon2.get_damaging_moves()

        if not p1_moves or not p2_moves:
            return self.simulate_battle(pokemon1, pokemon2)

        battle_log: List[str] = []
        turn_data: List[Dict[str, Any]] = []
        battle_log.append(f"{'='*60}")
        battle_log.append(f"BATTLE START: {pokemon1.name.upper()} vs {pokemon2.name.upper()}")
        battle_log.append(f"{'='*60}")

        p1_speed = pokemon1.get_stat_by_name("speed")
        p2_speed = pokemon2.get_stat_by_name("speed")

        if p1_speed > p2_speed:
            first, second = pokemon1, pokemon2
            first_hp, second_hp = p1_current_hp, p2_current_hp
            first_moves, second_moves = p1_moves, p2_moves
            first_is_p1 = True
        elif p2_speed > p1_speed:
            first, second = pokemon2, pokemon1
            first_hp, second_hp = p2_current_hp, p1_current_hp
            first_moves, second_moves = p2_moves, p1_moves
            first_is_p1 = False
        else:
            if random.choice([True, False]):
                first, second = pokemon1, pokemon2
                first_hp, second_hp = p1_current_hp, p2_current_hp
                first_moves, second_moves = p1_moves, p2_moves
                first_is_p1 = True
            else:
                first, second = pokemon2, pokemon1
                first_hp, second_hp = p2_current_hp, p1_current_hp
                first_moves, second_moves = p2_moves, p1_moves
                first_is_p1 = False

        battle_log.append(f"{first.name} will go first (Speed: {first.get_stat_by_name('speed')})")
        battle_log.append(f"{second.name} will go second (Speed: {second.get_stat_by_name('speed')})")

        turn = 0
        while turn < self.max_turns:
            turn += 1
            battle_log.append(f"--- Turn {turn} ---")

            move = random.choice(first_moves)
            is_critical = DamageCalculator.calculate_critical_hit_chance()
            damage = self.damage_calculator.calculate_damage(
                first, second, move, is_critical, self.level
            )
            second_hp -= damage

            turn_log_entries = []
            turn_log_entries.append(f"{first.name} used {move.name}!")
            battle_log.append(f"{first.name} used {move.name}!")
            if is_critical:
                turn_log_entries.append("Critical hit!")
                battle_log.append("Critical hit!")

            defender_types = [t.type_name for t in second.types]
            effectiveness = get_type_effectiveness(move.type_name, defender_types)
            eff_msg = get_effectiveness_message(effectiveness)
            if eff_msg:
                turn_log_entries.append(eff_msg)
                battle_log.append(eff_msg)

            turn_log_entries.append(f"Dealt {damage} damage!")
            turn_log_entries.append(f"{second.name}: {max(0, second_hp)}/{second.get_stat_by_name('hp')} HP")
            battle_log.append(f"Dealt {damage} damage!")
            battle_log.append(f"{second.name}: {max(0, second_hp)}/{second.get_stat_by_name('hp')} HP")

            turn_data.append({
                "turn_number": turn,
                "attacker": first,
                "defender": second,
                "move": move,
                "damage": damage,
                "is_critical": is_critical,
                "effectiveness": effectiveness,
                "defender_hp": max(0, second_hp),
                "turn_log": "\n".join(turn_log_entries)
            })

            if second_hp <= 0:
                battle_log.append(f"{second.name} fainted!")
                battle_log.append(f"{first.name} wins!")
                battle_log.append(f"{'='*60}")

                if self.db_session:
                    self._save_battle_history(pokemon1, pokemon2, first, second, turn, turn_data, "turn-based")

                if first_is_p1:
                    return pokemon1, pokemon2, {"battle_log": battle_log, "turns": turn}
                else:
                    return pokemon2, pokemon1, {"battle_log": battle_log, "turns": turn}

            # Second Pokemon attacks
            move = random.choice(second_moves)
            is_critical = DamageCalculator.calculate_critical_hit_chance()
            damage = self.damage_calculator.calculate_damage(
                second, first, move, is_critical, self.level
            )
            first_hp -= damage

            turn_log_entries = []
            turn_log_entries.append(f"{second.name} used {move.name}!")
            battle_log.append(f"{second.name} used {move.name}!")
            if is_critical:
                turn_log_entries.append("Critical hit!")
                battle_log.append("Critical hit!")

            defender_types = [t.type_name for t in first.types]
            effectiveness = get_type_effectiveness(move.type_name, defender_types)
            eff_msg = get_effectiveness_message(effectiveness)
            if eff_msg:
                turn_log_entries.append(eff_msg)
                battle_log.append(eff_msg)

            turn_log_entries.append(f"Dealt {damage} damage!")
            turn_log_entries.append(f"{first.name}: {max(0, first_hp)}/{first.get_stat_by_name('hp')} HP")
            battle_log.append(f"Dealt {damage} damage!")
            battle_log.append(f"{first.name}: {max(0, first_hp)}/{first.get_stat_by_name('hp')} HP")

            turn_data.append({
                "turn_number": turn,
                "attacker": second,
                "defender": first,
                "move": move,
                "damage": damage,
                "is_critical": is_critical,
                "effectiveness": effectiveness,
                "defender_hp": max(0, first_hp),
                "turn_log": "\n".join(turn_log_entries)
            })

            if first_hp <= 0:
                battle_log.append(f"{first.name} fainted!")
                battle_log.append(f"{second.name} wins!")
                battle_log.append(f"{'='*60}")

                if self.db_session:
                    self._save_battle_history(pokemon1, pokemon2, second, first, turn, turn_data, "turn-based")

                if first_is_p1:
                    return pokemon2, pokemon1, {"battle_log": battle_log, "turns": turn}
                else:
                    return pokemon1, pokemon2, {"battle_log": battle_log, "turns": turn}

        battle_log.append(f"Max turns ({self.max_turns}) reached!")
        first_hp_pct = first_hp / first.get_stat_by_name("hp")
        second_hp_pct = second_hp / second.get_stat_by_name("hp")

        if first_hp_pct > second_hp_pct:
            battle_log.append(f"{first.name} wins by HP!")
            battle_log.append(f"{'='*60}")

            if self.db_session:
                self._save_battle_history(pokemon1, pokemon2, first, second, turn, turn_data, "turn-based")

            if first_is_p1:
                return pokemon1, pokemon2, {"battle_log": battle_log, "turns": turn}
            else:
                return pokemon2, pokemon1, {"battle_log": battle_log, "turns": turn}
        else:
            battle_log.append(f"{second.name} wins by HP!")
            battle_log.append(f"{'='*60}")

            if self.db_session:
                self._save_battle_history(pokemon1, pokemon2, second, first, turn, turn_data, "turn-based")

            if first_is_p1:
                return pokemon2, pokemon1, {"battle_log": battle_log, "turns": turn}
            else:
                return pokemon1, pokemon2, {"battle_log": battle_log, "turns": turn}

    @staticmethod
    def calculate_battle_score(pokemon: Pokemon) -> float:
        hp = pokemon.get_stat_by_name("hp")
        attack = pokemon.get_stat_by_name("attack")
        defense = pokemon.get_stat_by_name("defense")
        special_attack = pokemon.get_stat_by_name("special-attack")
        special_defense = pokemon.get_stat_by_name("special-defense")
        speed = pokemon.get_stat_by_name("speed")

        score = (
            hp * 0.20 +
            attack * 0.25 +
            defense * 0.15 +
            special_attack * 0.20 +
            special_defense * 0.10 +
            speed * 0.10
        )

        return score

    @staticmethod
    def simulate_battle(pokemon1: Pokemon, pokemon2: Pokemon) -> Tuple[Pokemon, Pokemon, dict]:
        score1 = BattleSimulator.calculate_battle_score(pokemon1)
        score2 = BattleSimulator.calculate_battle_score(pokemon2)
        
        battle_details = {
            "pokemon1_name": pokemon1.name,
            "pokemon1_score": score1,
            "pokemon1_total_stats": pokemon1.get_total_stats(),
            "pokemon2_name": pokemon2.name,
            "pokemon2_score": score2,
            "pokemon2_total_stats": pokemon2.get_total_stats(),
            "score_difference": abs(score1 - score2),
        }
        
        if score1 > score2:
            return pokemon1, pokemon2, battle_details
        elif score2 > score1:
            return pokemon2, pokemon1, battle_details
        else:
            total1 = pokemon1.get_total_stats()
            total2 = pokemon2.get_total_stats()
            if total1 >= total2:
                return pokemon1, pokemon2, battle_details
            else:
                return pokemon2, pokemon1, battle_details

    @staticmethod
    def display_battle_result(winner: Pokemon, loser: Pokemon, battle_details: dict) -> str:
        result = f"\n{'='*60}\n"
        result += f"  BATTLE RESULT\n"
        result += f"{'='*60}\n\n"
        result += f"  {battle_details['pokemon1_name'].upper()}\n"
        result += f"    Battle Score: {battle_details['pokemon1_score']:.2f}\n"
        result += f"    Total Stats: {battle_details['pokemon1_total_stats']}\n\n"
        result += f"  VS\n\n"
        result += f"  {battle_details['pokemon2_name'].upper()}\n"
        result += f"    Battle Score: {battle_details['pokemon2_score']:.2f}\n"
        result += f"    Total Stats: {battle_details['pokemon2_total_stats']}\n\n"
        result += f"{'='*60}\n"
        result += f"  WINNER: {winner.name.upper()}!\n"
        result += f"  Score Difference: {battle_details['score_difference']:.2f}\n"
        result += f"{'='*60}\n"

        return result

    def _save_battle_history(
        self,
        pokemon1: Pokemon,
        pokemon2: Pokemon,
        winner: Pokemon,
        loser: Pokemon,
        total_turns: int,
        turn_data: List[Dict[str, Any]],
        battle_type: str
    ) -> None:
        if not self.db_session:
            return

        battle = Battle(
            pokemon1_id=pokemon1.id,
            pokemon2_id=pokemon2.id,
            winner_id=winner.id,
            loser_id=loser.id,
            total_turns=total_turns,
            battle_type=battle_type
        )

        self.db_session.add(battle)
        self.db_session.flush()

        for turn_info in turn_data:
            battle_turn = BattleTurn(
                battle_id=battle.id,
                turn_number=turn_info["turn_number"],
                attacker_id=turn_info["attacker"].id,
                defender_id=turn_info["defender"].id,
                move_id=turn_info["move"].id if turn_info.get("move") else None,
                damage_dealt=turn_info["damage"],
                is_critical=turn_info["is_critical"],
                type_effectiveness=turn_info["effectiveness"],
                defender_hp_remaining=turn_info["defender_hp"],
                turn_log=turn_info["turn_log"]
            )
            self.db_session.add(battle_turn)

        self.db_session.commit()

