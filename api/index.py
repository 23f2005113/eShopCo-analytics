# api/index.py

import json
import os
import statistics
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Create the app
app = FastAPI()

# Enable CORS — allows any website/dashboard to call this endpoint
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Find the data file
# __file__ = path to this file (api/index.py)
# Two dirname() calls go up two levels to reach the root folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "q-vercel-latency.json")

# Load the data once when the function starts
with open(DATA_PATH, "r") as f:
    ALL_DATA = json.load(f)

# Health check — visit your URL in a browser to confirm it's working
@app.get("/")
def read_root():
    return {"message": "eShopCo Analytics API is running!"}

# The main analytics endpoint
@app.post("/analytics")
async def analytics(request: Request):
    body = await request.json()

    regions = body.get("regions", [])
    threshold_ms = body.get("threshold_ms", 180)

    result = {}

    for region in regions:
        # Keep only records matching this region (case-insensitive)
        region_records = [
            record for record in ALL_DATA
            if record.get("region", "").lower() == region.lower()
        ]

        if not region_records:
            result[region] = {"error": "No data found for this region"}
            continue

        latencies = [r["latency_ms"] for r in region_records]
        uptimes = [r["uptime"] for r in region_records]

        # Sort latencies to calculate P95
        sorted_latencies = sorted(latencies)
        n = len(sorted_latencies)

        p95_index = int(0.95 * n)
        if p95_index >= n:
            p95_index = n - 1
        p95 = sorted_latencies[p95_index]

        result[region] = {
            "avg_latency": round(statistics.mean(latencies), 2),
            "p95_latency": round(p95, 2),
            "avg_uptime": round(statistics.mean(uptimes), 4),
            "breaches": sum(1 for l in latencies if l > threshold_ms)
        }

    return JSONResponse(content=result)