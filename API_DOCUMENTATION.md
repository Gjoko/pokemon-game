# Pokemon Battle History API Documentation

## 🚀 Quick Start

### Starting the API Server

```bash
# Using Poetry
poetry run uvicorn pokemonapp.api.main:app --host 0.0.0.0 --port 8000

# Or using the helper script
poetry run python run_api.py

# Using Docker Compose
docker-compose up -d api
```

The API will be available at: **http://localhost:8000**

---

## 📚 Interactive Documentation

### Swagger UI (Recommended for Testing)
**URL:** http://localhost:8000/docs

Swagger UI provides an interactive interface where you can:
- ✅ View all available endpoints
- ✅ See request/response schemas
- ✅ **Test endpoints directly in the browser**
- ✅ View example requests and responses
- ✅ Download OpenAPI specification

### ReDoc (Alternative Documentation)
**URL:** http://localhost:8000/redoc

ReDoc provides a clean, three-panel documentation interface:
- Left panel: Navigation
- Center panel: Detailed endpoint documentation
- Right panel: Code examples

### OpenAPI Schema
**URL:** http://localhost:8000/openapi.json

Download the raw OpenAPI 3.1.0 specification in JSON format.

---

## 🎯 API Endpoints

### 1. Create Battle
**Endpoint:** `POST /battles/battle`

Create a new battle between two Pokemon and get the complete battle result.

**Request Body:**
```json
{
  "first_pokemon": "pikachu",
  "second_pokemon": "charizard"
}
```

**Parameters:**
- `first_pokemon` (string) - Pokemon name or ID
- `second_pokemon` (string) - Pokemon name or ID

**Examples:**
```bash
# Battle by names
curl -X POST http://localhost:8000/battles/battle \
  -H "Content-Type: application/json" \
  -d '{"first_pokemon": "pikachu", "second_pokemon": "charizard"}'

# Battle by IDs
curl -X POST http://localhost:8000/battles/battle \
  -H "Content-Type: application/json" \
  -d '{"first_pokemon": "25", "second_pokemon": "6"}'
```

**Response:**
```json
{
  "battle_id": 1,
  "pokemon1": {"id": 25, "name": "pikachu"},
  "pokemon2": {"id": 6, "name": "charizard"},
  "winner": {"id": 25, "name": "pikachu"},
  "loser": {"id": 6, "name": "charizard"},
  "total_turns": 5,
  "battle_type": "turn-based",
  "battle_date": "2026-03-01T12:00:00",
  "battle_log": [
    {
      "turn_number": 1,
      "attacker": {"id": 25, "name": "pikachu"},
      "defender": {"id": 6, "name": "charizard"},
      "move_used": {"id": 85, "name": "thunderbolt", "power": 90},
      "damage_dealt": 45,
      "is_critical": false,
      "type_effectiveness": 2.0,
      "defender_hp_remaining": 55,
      "log": "pikachu used thunderbolt! Super effective! Dealt 45 damage! charizard: 55/100 HP"
    }
  ]
}
```

---

### 2. Get Pokemon Details
**Endpoint:** `GET /pokemon/{pokemon_name_or_id}`

Get detailed information about a specific Pokemon.

**Parameters:**
- `pokemon_name_or_id` (path) - Pokemon name (case-insensitive) or numeric ID

**Examples:**
```bash
# By name
curl http://localhost:8000/pokemon/pikachu

# By ID
curl http://localhost:8000/pokemon/25
```

**Response:**
```json
{
  "id": 25,
  "name": "pikachu",
  "height": 4,
  "weight": 60,
  "base_experience": 112,
  "sprite_url": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png",
  "stats": [
    {"name": "hp", "base_stat": 35, "effort": 0},
    {"name": "attack", "base_stat": 55, "effort": 0},
    {"name": "defense", "base_stat": 40, "effort": 0},
    {"name": "special-attack", "base_stat": 50, "effort": 0},
    {"name": "special-defense", "base_stat": 50, "effort": 0},
    {"name": "speed", "base_stat": 90, "effort": 2}
  ],
  "types": [
    {"name": "electric", "slot": 1}
  ],
  "abilities": [
    {"name": "static", "slot": 1, "is_hidden": false},
    {"name": "lightning-rod", "slot": 3, "is_hidden": true}
  ],
  "moves": [
    {"id": 85, "name": "thunderbolt", "power": 90, "accuracy": 100, "pp": 15, "type": "electric"}
  ]
}
```

---

### 3. Get Pokemon Battle History
**Endpoint:** `GET /battles/{pokemon_name_or_id}`

Get complete battle history for a specific Pokemon.

**Parameters:**
- `pokemon_name_or_id` (path) - Pokemon name (case-insensitive) or numeric ID

**Examples:**
```bash
# By name
curl http://localhost:8000/battles/pikachu

# By ID
curl http://localhost:8000/battles/25
```

**Response:**
```json
{
  "pokemon": {"id": 25, "name": "pikachu"},
  "total_battles": 10,
  "wins": 7,
  "losses": 3,
  "win_rate": "70.0%",
  "battles": [...]
}
```

---

### 4. Get All Battles
**Endpoint:** `GET /battles`

Retrieve all battles with pagination support.

**Query Parameters:**
- `limit` (optional) - Maximum results (1-100, default: 50)
- `offset` (optional) - Number of results to skip (default: 0)

**Examples:**
```bash
# Get first 50 battles
curl http://localhost:8000/battles

# Get 10 battles, skip first 20
curl http://localhost:8000/battles?limit=10&offset=20
```

**Response:**
```json
{
  "total_battles": 100,
  "limit": 50,
  "offset": 0,
  "battles": [...]
}
```

---

### 5. Health Check
**Endpoint:** `GET /health`

Check if the API service is running.

**Example:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{"status": "healthy"}
```

---

### 6. API Root
**Endpoint:** `GET /`

Get information about available endpoints.

**Example:**
```bash
curl http://localhost:8000/
```

---

## 📊 Response Schemas

### BattleHistoryResponse
```json
{
  "pokemon": {
    "id": 25,
    "name": "pikachu"
  },
  "total_battles": 10,
  "wins": 7,
  "losses": 3,
  "win_rate": "70.0%",
  "battles": [
    {
      "id": 1,
      "pokemon1": {"id": 25, "name": "pikachu"},
      "pokemon2": {"id": 6, "name": "charizard"},
      "winner": {"id": 25, "name": "pikachu"},
      "loser": {"id": 6, "name": "charizard"},
      "total_turns": 3,
      "battle_date": "2026-02-28T15:32:07.962409",
      "battle_type": "turn-based",
      "turns": [
        {
          "turn_number": 1,
          "attacker": {"id": 25, "name": "pikachu"},
          "defender": {"id": 6, "name": "charizard"},
          "move": {"id": 85, "name": "thunderbolt", "power": 90},
          "damage_dealt": 45,
          "is_critical": false,
          "type_effectiveness": 2.0,
          "defender_hp_remaining": 55,
          "turn_log": "pikachu used thunderbolt!\\nSuper effective!\\nDealt 45 damage!\\ncharizard: 55/100 HP"
        }
      ]
    }
  ]
}
```

---

## 🧪 Testing with Swagger UI

1. **Start the API server** (see Quick Start above)
2. **Open Swagger UI** in your browser: http://localhost:8000/docs
3. **Select an endpoint** from the list
4. **Click "Try it out"** button
5. **Enter parameters** (e.g., Pokemon name or ID)
6. **Click "Execute"** to send the request
7. **View the response** below, including status code and response body

### Example: Testing Battle History Endpoint

1. Navigate to http://localhost:8000/docs
2. Find `GET /battles/{pokemon_name_or_id}` under "Battles" section
3. Click "Try it out"
4. Enter `pikachu` in the `pokemon_name_or_id` field
5. Click "Execute"
6. See the complete battle history response!

---

## 🔍 Error Responses

### 404 Not Found
```json
{
  "detail": "Pokemon 'unknown' not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["query", "limit"],
      "msg": "ensure this value is less than or equal to 100",
      "type": "value_error.number.not_le"
    }
  ]
}
```

---

## 🐳 Docker Deployment

The API is configured in `docker-compose.yml`:

```yaml
api:
  build: .
  command: poetry run uvicorn pokemonapp.api.main:app --host 0.0.0.0 --port 8000
  ports:
    - "8000:8000"
  depends_on:
    - postgres
```

Start with:
```bash
docker-compose up -d api
```

---

## 📝 Notes

- All timestamps are in UTC
- Battle history is automatically saved when running battles via CLI
- Pagination is recommended for large datasets
- The API uses OpenAPI 3.1.0 specification
- Response models are validated using Pydantic schemas

