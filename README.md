# Pokemon Battle Simulator API

A comprehensive **REST API** for Pokemon battles with turn-based combat, built with FastAPI. Features real-time battle simulation using the Bulbapedia damage formula, complete battle history tracking, and automatic Pokemon data caching from [PokeAPI](https://pokeapi.co).

## 🚀 Features

- ⚔️ **Turn-Based Battle System**: Realistic Pokemon battles using Bulbapedia damage formula
- 🎯 **Type Effectiveness**: Full 18-type chart with 0x, 0.5x, 1x, 2x, 4x multipliers
- 💥 **Advanced Combat Mechanics**: STAB bonus, critical hits, random damage factors
- 📊 **Battle History & Analytics**: Complete turn-by-turn battle logs with win/loss statistics
- 🔄 **Smart Caching**: PostgreSQL database caching for Pokemon data
- 📚 **Interactive API Docs**: Swagger UI and ReDoc for easy testing
- 🐳 **Docker Support**: Fully containerized with Docker Compose
- ✅ **100% Test Coverage**: 102 tests with VCR recording and snapshot testing
- 🔧 **Auto-Generated Models**: OpenAPI schema generation with Pydantic models

---

## 📐 Architecture

```mermaid
graph TB
    Client[Client/Frontend]
    API[FastAPI Application]
    Service[Pokemon Service]
    Battle[Battle Simulator]
    PokeAPI[PokeAPI.co]
    DB[(PostgreSQL)]

    Client -->|HTTP Requests| API
    API -->|Business Logic| Service
    API -->|Battle Logic| Battle
    Service -->|Fetch Pokemon| PokeAPI
    Service -->|Cache/Retrieve| DB
    Battle -->|Save Battle History| DB

    style API fill:#4CAF50
    style DB fill:#2196F3
    style PokeAPI fill:#FF9800
```

### Battle Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Service
    participant Battle
    participant DB
    participant PokeAPI

    Client->>API: POST /battles/battle
    API->>Service: Get Pokemon 1 & 2
    Service->>DB: Check cache
    alt Not in cache
        Service->>PokeAPI: Fetch Pokemon data
        Service->>DB: Save to cache
    end
    Service-->>API: Pokemon data
    API->>Battle: Simulate battle
    loop Until HP = 0
        Battle->>Battle: Calculate damage
        Battle->>Battle: Update HP
        Battle->>Battle: Log turn
    end
    Battle->>DB: Save battle history
    Battle-->>API: Battle result
    API-->>Client: Battle response
```

---

## 🏃 Quick Start

### Option 1: Docker (Recommended)

```bash
# Start all services (API + Database)
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# API is now running at http://localhost:8000
# Swagger UI: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# 1. Start PostgreSQL
docker-compose up -d postgres

# 2. Install dependencies
poetry install

# 3. Run migrations
poetry run alembic upgrade head

# 4. Start API server
poetry run uvicorn pokemonapp.api.main:app --reload

# API is now running at http://localhost:8000
```

---

## 🎮 Battle System

### How Battles Work

1. **Turn-Based Combat**: Pokemon take turns attacking until one reaches 0 HP
2. **Damage Calculation**: Uses the Bulbapedia damage formula (Generation V+):
   ```
   Damage = ((((2 * Level / 5 + 2) * Power * A/D) / 50) + 2) * Modifiers
   ```
3. **Modifiers Include**:
   - **Type Effectiveness**: 0x (immune), 0.5x (not very effective), 1x (normal), 2x (super effective), 4x (double super effective)
   - **STAB (Same Type Attack Bonus)**: 1.5x when move type matches Pokemon type
   - **Critical Hits**: 1/24 chance, 1.5x damage multiplier
   - **Random Factor**: 0.85-1.00 damage variance

### Example Battle

```bash
# Using the API
curl -X POST http://localhost:8000/battles/battle \
  -H "Content-Type: application/json" \
  -d '{"first_pokemon": "pikachu", "second_pokemon": "charizard"}'

# Response includes:
# - Winner and loser
# - Total turns
# - Turn-by-turn battle log
# - Damage dealt each turn
# - Type effectiveness
# - HP remaining after each turn
```

---

## 📚 API Documentation

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs (Try out endpoints interactively)
- **ReDoc**: http://localhost:8000/redoc (Clean, readable documentation)
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Main Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/battles/battle` | Create a battle between two Pokemon |
| `GET` | `/battles/{pokemon_name_or_id}` | Get battle history for a Pokemon |
| `GET` | `/battles` | Get all battles (with pagination) |
| `GET` | `/pokemon/{pokemon_name_or_id}` | Get detailed Pokemon information |
| `GET` | `/health` | Health check endpoint |

**See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for detailed endpoint documentation.**

---

## 🔧 OpenAPI Schema Generation

This project uses auto-generated Pydantic models from the OpenAPI schema for API responses.

### Generate OpenAPI Schema

```bash
# Export OpenAPI schema to YAML
poetry run python scripts/export_openapi_schema.py

# Export as JSON
poetry run python scripts/export_openapi_schema.py --format json --output openapi.json
```

### Generate Pydantic Models

```bash
# Generate client models from OpenAPI schema
poetry run python scripts/generate_models_from_schema.py
```

This creates `generated/client_models.py` with Pydantic models that are used in the API for type-safe responses.

**See [OPENAPI_SCHEMA_GUIDE.md](OPENAPI_SCHEMA_GUIDE.md) for detailed schema generation documentation.**

---

## 🗄️ Database

### PostgreSQL Configuration

- **Host**: `localhost` (from host) or `postgres` (from Docker)
- **Port**: `5433` (from host) or `5432` (from container)
- **Database**: `pokemondb`
- **User**: `pokemonuser`
- **Password**: `pokemonpass`

### Connection Strings

```bash
# From host machine
postgresql://pokemonuser:pokemonpass@localhost:5433/pokemondb

# From Docker network
postgresql://pokemonuser:pokemonpass@postgres:5432/pokemondb
```

### Database Migrations

```bash
# Create a new migration
poetry run alembic revision --autogenerate -m "description"

# Apply migrations
poetry run alembic upgrade head

# Rollback one migration
poetry run alembic downgrade -1

# View migration history
poetry run alembic history
```

---

## 🧪 Testing

### Run All Tests

```bash
# Run all tests with coverage
poetry run pytest tests/ --cov=pokemonapp --cov-report=html --cov-report=term-missing

# Run specific test file
poetry run pytest tests/test_battle_simulator.py -v

# Run with VCR recording (for API calls)
poetry run pytest tests/test_api_with_vcr.py -v
```

### Test Results

- **102 tests** (100% pass rate)
- **81% code coverage**
- **VCR recording** for external API calls
- **Snapshot testing** with Syrupy

---

## 🐳 Docker

### Services

- **api**: FastAPI application (port 8000)
- **postgres**: PostgreSQL database (port 5433)

### Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild containers
docker-compose build

# Execute command in container
docker-compose exec api poetry run pytest
```

---

## 📦 Requirements

- **Python**: >= 3.11
- **Poetry**: For dependency management
- **Docker**: For containerization (optional)
- **PostgreSQL**: 16+ (provided via Docker)

---

## 🛠️ Development

### Install Dependencies

```bash
# Install all dependencies
poetry install

# Add new dependency
poetry add <package-name>

# Add development dependency
poetry add --group dev <package-name>
```

### Project Structure

```
pokemonapp/
├── api/              # FastAPI application & PokeAPI client
│   ├── main.py       # API endpoints
│   ├── schemas.py    # Pydantic schemas for ORM
│   └── pokeapi_client.py
├── battle/           # Battle simulation logic
│   ├── simulator.py  # Turn-based battle system
│   ├── damage_calculator.py  # Bulbapedia formula
│   └── type_effectiveness.py # Type chart
├── models/           # SQLAlchemy database models
│   ├── pokemon.py    # Pokemon, Stats, Types, Abilities
│   ├── move.py       # Move model
│   └── battle.py     # Battle & BattleTurn models
├── services/         # Business logic layer
│   └── pokemon_service.py
└── database.py       # Database configuration

generated/            # Auto-generated Pydantic models
├── __init__.py
└── client_models.py  # Generated from OpenAPI schema

scripts/              # Utility scripts
├── export_openapi_schema.py
└── generate_models_from_schema.py

tests/                # 102 comprehensive tests
├── cassettes/        # VCR HTTP recordings
└── __snapshots__/    # Syrupy snapshots
```

---

## 🎯 Key Technologies

- **FastAPI**: Modern, high-performance web framework
- **SQLAlchemy 2.0**: ORM with Mapped types
- **PostgreSQL**: Relational database
- **Pydantic v2**: Data validation and serialization
- **Alembic**: Database migrations
- **Poetry**: Dependency management
- **Docker**: Containerization
- **Pytest**: Testing framework
- **VCR.py**: HTTP interaction recording
- **Syrupy**: Snapshot testing

---

## 📖 Additional Documentation

- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - Detailed API endpoint documentation
- **[OPENAPI_SCHEMA_GUIDE.md](OPENAPI_SCHEMA_GUIDE.md)** - OpenAPI schema export and code generation

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👤 Author

**gjoko** (goko_kostadinov@hotmail.com)

---

## 🙏 Acknowledgments

- [PokeAPI](https://pokeapi.co) for providing comprehensive Pokemon data
- [Bulbapedia](https://bulbapedia.bulbagarden.net) for battle mechanics documentation
- FastAPI team for the excellent web framework

