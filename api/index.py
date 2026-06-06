# api/index.py
import json
import statistics
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data embedded directly — no file reading needed
ALL_DATA = json.loads(r"""
[
  {"region": "emea", "latency_ms": 143, "uptime": 0.99},
  {"region": "amer", "latency_ms": 201, "uptime": 0.97},
  ...
]
""")

@app.get("/")
def read_root():
    return {"message": "eShopCo Analytics API is running!"}

@app.post("/analytics")
async def analytics(request: Request):
    body = await request.json()
    regions = body.get("regions", [])
    threshold_ms = body.get("threshold_ms", 180)

    result = {}

    for region in regions:
        region_records = [
            record for record in ALL_DATA
            if record.get("region", "").lower() == region.lower()
        ]

        if not region_records:
            result[region] = {"error": "No data found for this region"}
            continue

        latencies = [r["latency_ms"] for r in region_records]
        uptimes = [r["uptime"] for r in region_records]

        sorted_latencies = sorted(latencies)
        n = len(sorted_latencies)
        p95_index = min(int(0.95 * n), n - 1)
        p95 = sorted_latencies[p95_index]

        result[region] = {
            "avg_latency": round(statistics.mean(latencies), 2),
            "p95_latency": round(p95, 2),
            "avg_uptime": round(statistics.mean(uptimes), 4),
            "breaches": sum(1 for l in latencies if l > threshold_ms)
        }

    return JSONResponse(content=result)