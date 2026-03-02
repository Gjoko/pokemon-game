import requests
import pokebase as pb
from typing import Dict, Any, Optional
from pydantic import BaseModel


class MoveTypeInfo(BaseModel):
    name: str


class MoveDamageClassInfo(BaseModel):
    name: str


class MoveDTO(BaseModel):
    id: int
    name: str
    power: Optional[int]
    pp: int
    accuracy: Optional[int]
    priority: int
    type: MoveTypeInfo
    damage_class: MoveDamageClassInfo


class PokeAPIClient:
    BASE_URL = "https://pokeapi.co/api/v2"

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()

    def get_pokemon(self, name_or_id: str | int) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.BASE_URL}/pokemon/{str(name_or_id).lower()}"
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as e:
            if e.response.status_code == 404:
                return None
            raise
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch Pokemon data: {str(e)}")

    def get_move(self, name_or_id: str | int) -> Optional[MoveDTO]:
        try:
            move = pb.move(str(name_or_id).lower())
            return MoveDTO(
                id=move.id,
                name=move.name,
                power=move.power,
                pp=move.pp,
                accuracy=move.accuracy,
                priority=move.priority,
                type=MoveTypeInfo(name=move.type.name),
                damage_class=MoveDamageClassInfo(name=move.damage_class.name)
            )
        except (ValueError, AttributeError) as e:
            return None
        except Exception as e:
            raise Exception(f"Failed to fetch move data: {str(e)}")

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

