# VCR Cassettes

This directory contains VCR cassettes that record HTTP interactions with external APIs (PokeAPI).

## What is VCR?

VCR (Video Cassette Recorder) is a testing library that records HTTP interactions and replays them during subsequent test runs. This provides several benefits:

1. **Faster Tests**: No need to make real HTTP requests after the first recording
2. **Reliable Tests**: Tests don't fail due to network issues or API downtime
3. **Offline Testing**: Tests can run without internet connection
4. **Consistent Results**: Same responses every time, no API changes breaking tests

## How It Works

### First Run (Recording)
When a test with VCR runs for the first time:
1. VCR intercepts the HTTP request
2. Allows the real request to go through to PokeAPI
3. Records the request and response in a YAML file (cassette)
4. Test uses the real API response

### Subsequent Runs (Replay)
When the same test runs again:
1. VCR intercepts the HTTP request
2. Finds the matching cassette file
3. Returns the recorded response without making a real HTTP request
4. Test runs much faster (no network latency)

## Cassette Files

Each cassette file is a YAML file containing:
- HTTP request details (method, URL, headers, body)
- HTTP response details (status code, headers, body)
- Metadata about the recording

### Current Cassettes

- `pokeapi_get_pokemon_pikachu.yaml` - Pikachu data from PokeAPI
- `pokeapi_get_pokemon_charizard.yaml` - Charizard data from PokeAPI
- `pokeapi_get_pokemon_by_id.yaml` - Pokemon data fetched by ID
- `pokeapi_get_move_thunderbolt.yaml` - Thunderbolt move data
- `pokeapi_get_move_ember.yaml` - Ember move data
- `pokemon_service_fetch_pikachu.yaml` - Full Pokemon fetch including moves
- `pokemon_service_fetch_charmander.yaml` - Full Pokemon fetch including moves
- `api_endpoint_get_pokemon_bulbasaur.yaml` - API endpoint test for Bulbasaur
- `api_endpoint_get_pokemon_squirtle.yaml` - API endpoint test for Squirtle
- `api_endpoint_battle_history_mewtwo.yaml` - Battle history endpoint test

## VCR Configuration

VCR is configured in `tests/conftest.py` with the following settings:

```python
my_vcr = vcr.VCR(
    cassette_library_dir='tests/cassettes',  # Where to store cassettes
    record_mode='once',                       # Record once, then replay
    match_on=['method', 'scheme', 'host', 'port', 'path', 'query'],
    filter_headers=['authorization'],         # Filter sensitive headers
    decode_compressed_response=True,
)
```

### Record Modes

- `once` (default): Record on first run, replay on subsequent runs
- `new_episodes`: Record new requests, replay existing ones
- `all`: Always record (overwrites cassettes)
- `none`: Never record, only replay (fails if cassette doesn't exist)

## Using VCR in Tests

### Decorator Approach

```python
@my_vcr.use_cassette('my_test_cassette.yaml')
def test_my_api_call(self):
    client = PokeAPIClient()
    pokemon = client.get_pokemon("pikachu")
    assert pokemon["name"] == "pikachu"
```

### Context Manager Approach

```python
def test_my_api_call(self):
    with my_vcr.use_cassette('my_test_cassette.yaml'):
        client = PokeAPIClient()
        pokemon = client.get_pokemon("pikachu")
        assert pokemon["name"] == "pikachu"
```

## Re-recording Cassettes

To re-record cassettes (e.g., if API responses change):

1. Delete the cassette file(s) you want to re-record
2. Run the tests again - VCR will create new recordings

Or change the record mode to `all` temporarily:

```python
my_vcr = vcr.VCR(
    record_mode='all',  # Overwrites existing cassettes
    # ... other config
)
```

## Best Practices

1. **Commit Cassettes**: Check cassettes into version control so all developers use the same recordings
2. **Descriptive Names**: Use clear cassette names that describe what they're testing
3. **One Cassette Per Test**: Keep cassettes focused on specific test scenarios
4. **Review Cassettes**: Occasionally review cassettes to ensure they're still relevant
5. **Sensitive Data**: Use `filter_headers` to remove sensitive information (API keys, tokens)

## Performance Impact

**Without VCR** (making real API calls):
- Test suite: ~19-25 seconds
- Network latency: ~500-1000ms per request
- Dependent on internet connection and API availability

**With VCR** (using cassettes):
- Test suite: ~8-12 seconds
- No network latency
- Works offline
- Consistent timing

## Troubleshooting

### Cassette Not Found
If you see "Can't find cassette" errors:
- Make sure the cassette file exists in `tests/cassettes/`
- Check that the cassette name in the test matches the filename
- Run the test once to create the cassette

### Request Not Matching
If VCR can't find a matching request in the cassette:
- Check the `match_on` configuration
- Ensure the request parameters haven't changed
- Delete and re-record the cassette

### Outdated Cassettes
If API responses have changed:
- Delete the cassette and re-run the test
- Or use `record_mode='all'` to force re-recording

