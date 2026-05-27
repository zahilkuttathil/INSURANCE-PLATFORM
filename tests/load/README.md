# Phase 3 Load Tests

Run locally with:

```powershell
locust -f tests/load/locustfile.py --host http://localhost:8000 --users 100 --spawn-rate 10 -t 5m
```

Scenarios cover listing claims, adjudication, payment creation, and MCP discovery.
