# api/index.py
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

ALL_DATA = [
  {"region":"apac","service":"checkout","latency_ms":188.07,"uptime_pct":97.931},
  {"region":"apac","service":"recommendations","latency_ms":231.21,"uptime_pct":98.766},
  {"region":"apac","service":"payments","latency_ms":123.64,"uptime_pct":98.185},
  {"region":"apac","service":"catalog","latency_ms":139.88,"uptime_pct":97.631},
  {"region":"apac","service":"payments","latency_ms":157.89,"uptime_pct":97.734},
  {"region":"apac","service":"payments","latency_ms":145.15,"uptime_pct":97.843},
  {"region":"apac","service":"analytics","latency_ms":182.5,"uptime_pct":99.239},
  {"region":"apac","service":"analytics","latency_ms":183.48,"uptime_pct":97.789},
  {"region":"apac","service":"recommendations","latency_ms":152.32,"uptime_pct":98.974},
  {"region":"apac","service":"catalog","latency_ms":182.88,"uptime_pct":97.734},
  {"region":"apac","service":"analytics","latency_ms":121.18,"uptime_pct":99.467},
  {"region":"apac","service":"payments","latency_ms":125.51,"uptime_pct":99.012},
  {"region":"emea","service":"catalog","latency_ms":143.1,"uptime_pct":98.323},
  {"region":"emea","service":"support","latency_ms":207.23,"uptime_pct":99.23},
  {"region":"emea","service":"support","latency_ms":179.65,"uptime_pct":99.117},
  {"region":"emea","service":"payments","latency_ms":125.91,"uptime_pct":98.792},
  {"region":"emea","service":"support","latency_ms":176.22,"uptime_pct":97.617},
  {"region":"emea","service":"recommendations","latency_ms":217.2,"uptime_pct":97.357},
  {"region":"emea","service":"payments","latency_ms":182.23,"uptime_pct":99.036},
  {"region":"emea","service":"catalog","latency_ms":141.26,"uptime_pct":98.078},
  {"region":"emea","service":"checkout","latency_ms":217.01,"uptime_pct":99.125},
  {"region":"emea","service":"analytics","latency_ms":167.46,"uptime_pct":97.769},
  {"region":"emea","service":"payments","latency_ms":181.88,"uptime_pct":98.88},
  {"region":"emea","service":"analytics","latency_ms":168.32,"uptime_pct":97.159},
  {"region":"amer","service":"payments","latency_ms":197.15,"uptime_pct":98.707},
  {"region":"amer","service":"catalog","latency_ms":150.16,"uptime_pct":98.233},
  {"region":"amer","service":"catalog","latency_ms":157.22,"uptime_pct":98.615},
  {"region":"amer","service":"support","latency_ms":126.13,"uptime_pct":98.685},
  {"region":"amer","service":"recommendations","latency_ms":127.54,"uptime_pct":98.97},
  {"region":"amer","service":"catalog","latency_ms":126.8,"uptime_pct":97.635},
  {"region":"amer","service":"analytics","latency_ms":102.04,"uptime_pct":98.566},
  {"region":"amer","service":"analytics","latency_ms":111.05,"uptime_pct":98.381},
  {"region":"amer","service":"analytics","latency_ms":205.85,"uptime_pct":98.923},
  {"region":"amer","service":"recommendations","latency_ms":199.24,"uptime_pct":97.286},
  {"region":"amer","service":"checkout","latency_ms":103.58,"uptime_pct":99.366},
  {"region":"amer","service":"payments","latency_ms":128.85,"uptime_pct":99.294}
]

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "*",
}

@app.get("/")
def read_root():
    return JSONResponse(content={"message": "eShopCo Analytics API is running!"}, headers=CORS_HEADERS)

# Handle preflight OPTIONS request — browsers send this before POST
@app.options("/analytics")
async def options_analytics():
    return JSONResponse(content={}, headers=CORS_HEADERS)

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
        uptimes = [r["uptime_pct"] for r in region_records]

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

    # Manually attach CORS headers to every response
    return JSONResponse(content=result, headers=CORS_HEADERS)