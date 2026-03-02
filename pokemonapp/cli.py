import sys
from typing import Optional

from pokemonapp.api.pokeapi_client import PokeAPIClient
from pokemonapp.battle.simulator import BattleSimulator
from pokemonapp.database import get_db_session, init_db
from pokemonapp.services.pokemon_service import PokemonService
from pokemonapp.models.pokemon import Pokemon


class PokemonBattleCLI:
    def __init__(self):
        self.api_client = PokeAPIClient()

    def run(self, pokemon1_name: str, pokemon2_name: str):
        print("\n" + "="*60)
        print("  POKEMON BATTLE SIMULATOR")
        print("="*60)

        print("\nInitializing database...")
        init_db()

        db_gen = get_db_session()
        db_session = next(db_gen)

        try:
            pokemon_service = PokemonService(db_session, self.api_client)
            battle_simulator = BattleSimulator(db_session=db_session)

            print(f"\nFetching data for {pokemon1_name}...")
            pokemon1 = pokemon_service.get_or_fetch_pokemon(pokemon1_name)

            if not pokemon1:
                print(f"Error: Pokemon '{pokemon1_name}' not found!")
                return

            print(f"Fetching data for {pokemon2_name}...")
            pokemon2 = pokemon_service.get_or_fetch_pokemon(pokemon2_name)

            if not pokemon2:
                print(f"Error: Pokemon '{pokemon2_name}' not found!")
                return

            print("\n" + "="*60)
            print("  POKEMON INFORMATION")
            print("="*60)
            print(pokemon1.display_card())
            print(pokemon2.display_card())

            print("\n" + "="*60)
            print("  STARTING BATTLE...")
            print("="*60)

            p1_moves = pokemon1.get_damaging_moves()
            p2_moves = pokemon2.get_damaging_moves()

            if p1_moves and p2_moves:
                print("\nUsing TURN-BASED BATTLE with moves!")
                winner, loser, battle_details = battle_simulator.simulate_turn_based_battle(
                    pokemon1, pokemon2
                )

                for log_entry in battle_details.get("battle_log", []):
                    print(log_entry)

                print(f"\nBattle ended in {battle_details.get('turns', 0)} turns!")
                print("✅ Battle history saved to database!")
            else:
                print("\nUsing STAT-BASED BATTLE (no moves available)!")
                winner, loser, battle_details = battle_simulator.simulate_battle(
                    pokemon1, pokemon2
                )

                result = battle_simulator.display_battle_result(
                    winner, loser, battle_details
                )
                print(result)

        except Exception as e:
            print(f"\nError: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            try:
                next(db_gen)
            except StopIteration:
                pass

            self.api_client.close()


def main():
    if len(sys.argv) != 3:
        print("Usage: python -m pokemonapp <pokemon1_name> <pokemon2_name>")
        print("Example: python -m pokemonapp pikachu charizard")
        sys.exit(1)

    pokemon1_name = sys.argv[1]
    pokemon2_name = sys.argv[2]

    cli = PokemonBattleCLI()
    cli.run(pokemon1_name, pokemon2_name)


if __name__ == "__main__":
    main()

