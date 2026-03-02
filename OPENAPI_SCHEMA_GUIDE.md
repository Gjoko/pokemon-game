# OpenAPI Schema Export and Code Generation Guide

This guide explains how to export the OpenAPI schema from the Pokemon Battle API and generate client code from it.

---

## Overview

The Pokemon Battle API provides tools to:
1. **Export OpenAPI schema** to YAML or JSON format
2. **Generate Pydantic models** from the schema for client applications
3. **Share API contracts** with frontend developers

---

## 📤 Exporting OpenAPI Schema

### Basic Usage

Export the schema to YAML (default):

```bash
poetry run python scripts/export_openapi_schema.py
```

This creates `openapi.yaml` in the project root.

### Custom Output Path

```bash
poetry run python scripts/export_openapi_schema.py --output api/schema.yaml
```

### Export as JSON

```bash
poetry run python scripts/export_openapi_schema.py --format json --output openapi.json
```

### Command Options

```bash
poetry run python scripts/export_openapi_schema.py --help
```

**Options:**
- `-o, --output`: Output file path (default: `openapi.yaml`)
- `-f, --format`: Output format - `yaml` or `json` (default: `yaml`)

---

## 🔧 Generating Client Models

### Basic Usage

Generate Pydantic models from the schema:

```bash
# First, export the schema
poetry run python scripts/export_openapi_schema.py

# Then generate models
poetry run python scripts/generate_models_from_schema.py
```

This creates `generated/client_models.py` with all Pydantic models.

### Custom Paths

```bash
poetry run python scripts/generate_models_from_schema.py \
    --input openapi.yaml \
    --output client/models.py
```

### Add Class Name Prefix

```bash
poetry run python scripts/generate_models_from_schema.py --prefix "Api"
```

This generates classes like `ApiPokemonDetailResponse` instead of `PokemonDetailResponse`.

### Command Options

```bash
poetry run python scripts/generate_models_from_schema.py --help
```

**Options:**
- `-i, --input`: Input OpenAPI schema file (default: `openapi.yaml`)
- `-o, --output`: Output Python file (default: `generated/client_models.py`)
- `-p, --prefix`: Prefix for generated class names (optional)
- `--no-standard-collections`: Use `typing.List/Dict` instead of `list/dict`

---

## 📋 Using Generated Models

### In the Application (API Level)

**This project uses generated models for API responses!** The generated Pydantic models are imported and used in the FastAPI application for type-safe API responses.

```python
# pokemonapp/api/main.py
from generated import (
    BattleHistoryResponse,
    AllBattlesResponse,
    PokemonDetailResponse,
    BattleSchema,
    BattleTurnSchema,
    PokemonBasic,
    MoveInfo,
)

@app.get("/battles/{pokemon_name_or_id}", response_model=BattleHistoryResponse)
async def get_battle_history(pokemon_name_or_id: str):
    # ... business logic ...
    return BattleHistoryResponse(**data)
```

### Dual Model System

The project uses a **dual model system** for separation of concerns:

1. **Generated Models** (`generated/client_models.py`) - Used for **API responses**
   - Auto-generated from OpenAPI schema
   - Used in FastAPI endpoint `response_model` declarations
   - Ensures API responses match the OpenAPI specification
   - Examples: `BattleHistoryResponse`, `PokemonDetailResponse`, `BattleSchema`

2. **Manual Models** (`pokemonapp/api/schemas.py`) - Used for **ORM operations**
   - Manually maintained Pydantic models with `ConfigDict(from_attributes=True)`
   - Used in `to_dict()` methods to convert SQLAlchemy models to dictionaries
   - Used for custom request validation
   - Examples: `BattleRequest`, `BattleResponse`, `BattleTurnDetail`

### Workflow: Schema Generation → Model Generation → Application Usage

```mermaid
graph LR
    A[FastAPI App] -->|Export| B[openapi.yaml]
    B -->|Generate| C[generated/client_models.py]
    C -->|Import| A

    style A fill:#4CAF50
    style B fill:#2196F3
    style C fill:#FF9800
```

**Steps:**

1. **Export OpenAPI Schema**:
   ```bash
   poetry run python scripts/export_openapi_schema.py
   ```
   This creates `openapi.yaml` from the FastAPI application.

2. **Generate Pydantic Models**:
   ```bash
   poetry run python scripts/generate_models_from_schema.py
   ```
   This creates `generated/client_models.py` from `openapi.yaml`.

3. **Import in Application**:
   ```python
   from generated import BattleHistoryResponse, PokemonDetailResponse
   ```
   The generated models are used in FastAPI endpoints.

### Benefits of This Approach

✅ **Single Source of Truth**: OpenAPI schema defines all API contracts
✅ **Type Safety**: Pydantic models ensure type-safe responses
✅ **Consistency**: Frontend and backend use the same model definitions
✅ **Maintainability**: Changes to OpenAPI schema automatically update models
✅ **Separation of Concerns**: Generated models for API, manual models for ORM

### In Python Client Code

External clients can also use the generated models:

```python
from generated.client_models import PokemonDetailResponse, MoveDetailSchema

# Use the models for type hints and validation
def get_pokemon(pokemon_id: int) -> PokemonDetailResponse:
    response = requests.get(f"http://localhost:8000/pokemon/{pokemon_id}")
    data = response.json()

    # Validate and parse response
    pokemon = PokemonDetailResponse(**data)
    return pokemon

# Example usage
pikachu = get_pokemon(25)
print(f"Name: {pikachu.name}")
print(f"Types: {[t.name for t in pikachu.types]}")
```

### Generated Model Structure

The generated `client_models.py` includes:

- **PokemonDetailResponse** - Complete Pokemon information
- **PokemonBasic** - Basic Pokemon info (id, name)
- **PokemonStatSchema** - Pokemon stats (HP, Attack, etc.)
- **PokemonTypeSchema** - Pokemon types
- **PokemonAbilitySchema** - Pokemon abilities
- **MoveDetailSchema** - Move information
- **MoveInfo** - Basic move info (id, name, power)
- **BattleHistoryResponse** - Battle history data
- **AllBattlesResponse** - All battles with pagination
- **BattleSchema** - Individual battle details
- **BattleTurnSchema** - Turn-by-turn battle data
- **BattleResponse** - Battle result (custom)
- **ErrorResponse** - Error messages
- **HealthCheckResponse** - Health check status
- **RootResponse** - API root information

---

## 🌐 For Frontend Developers

### Sharing the Schema

Frontend developers can use the `openapi.yaml` file to:

1. **Generate TypeScript types** using tools like:
   - [openapi-typescript](https://github.com/drwpow/openapi-typescript)
   - [openapi-generator](https://openapi-generator.tech/)

2. **Generate API clients** for various languages:
   ```bash
   # TypeScript/JavaScript
   npx openapi-generator-cli generate -i openapi.yaml -g typescript-axios -o ./src/api
   
   # Python
   openapi-generator-cli generate -i openapi.yaml -g python -o ./client
   ```

3. **View API documentation** using:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`
   - [Swagger Editor](https://editor.swagger.io/) (upload `openapi.yaml`)

### Example: TypeScript Types

```bash
# Install openapi-typescript
npm install -D openapi-typescript

# Generate TypeScript types
npx openapi-typescript openapi.yaml --output src/types/api.ts
```

Then use in TypeScript:

```typescript
import type { components } from './types/api';

type Pokemon = components['schemas']['PokemonDetailResponse'];
type Move = components['schemas']['MoveDetailSchema'];

async function getPokemon(id: number): Promise<Pokemon> {
  const response = await fetch(`http://localhost:8000/pokemon/${id}`);
  return response.json();
}
```

---

## 🔄 Workflow

### Development Workflow

1. **Make changes** to API endpoints or schemas
2. **Export schema**:
   ```bash
   poetry run python scripts/export_openapi_schema.py
   ```
3. **Generate models** (if needed):
   ```bash
   poetry run python scripts/generate_models_from_schema.py
   ```
4. **Commit** `openapi.yaml` to version control
5. **Share** with frontend team

### CI/CD Integration

Add to your CI/CD pipeline:

```yaml
# .github/workflows/export-schema.yml
name: Export OpenAPI Schema

on:
  push:
    branches: [main]

jobs:
  export-schema:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
      - name: Install dependencies
        run: poetry install
      - name: Export schema
        run: poetry run python scripts/export_openapi_schema.py
      - name: Commit schema
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "GitHub Action"
          git add openapi.yaml
          git commit -m "Update OpenAPI schema" || exit 0
          git push
```

---

## 📁 File Locations

- **Export Script**: `scripts/export_openapi_schema.py`
- **Generation Script**: `scripts/generate_models_from_schema.py`
- **OpenAPI Schema**: `openapi.yaml` (generated)
- **Generated Models**: `generated/client_models.py` (generated)
- **Source Schemas**: `pokemonapp/api/schemas.py`

---

## 🛠️ Tools Used

- **PyYAML**: YAML serialization
- **datamodel-code-generator**: Pydantic model generation from OpenAPI
- **FastAPI**: Automatic OpenAPI schema generation

---

## 💡 Tips

1. **Version Control**: Commit `openapi.yaml` to track API changes
2. **Breaking Changes**: Review schema diffs before releasing
3. **Documentation**: Keep schema in sync with code
4. **Validation**: Use generated models for request/response validation
5. **Frontend Sync**: Share schema updates with frontend team regularly

