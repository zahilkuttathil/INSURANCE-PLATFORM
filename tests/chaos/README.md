# Chaos scenarios

Run lightweight local failure injection without a Chaos Mesh dependency:

```powershell
python tests\chaos\chaos_runner.py cosmos-throttle-429 --duration 60
```

Available scenarios:

- `db-connection-drop`
- `blob-503-storm`
- `cosmos-throttle-429`
- `mcp-server-crash`
- `network-partition`

The runner starts a local HTTP mock on `127.0.0.1:18080` that returns the selected failure. Point a service dependency URL at that mock to validate retries, circuit breakers, and telemetry.

Optional Toxiproxy mode:

```powershell
$env:TOXIPROXY_URL = 'http://localhost:8474'
python tests\chaos\chaos_runner.py network-partition --toxiproxy --duration 120
```

When `TOXIPROXY_URL` is set, the runner also POSTs the matching toxic to a docker-compose Toxiproxy instance.
