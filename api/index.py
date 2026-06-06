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

ALL_DATA = [
  {"region":"apac","service":"checkout","latency_ms":188.07,"uptime_pct":97.931,"timestamp":20250301},
  {"region":"apac","service":"recommendations","latency_ms":231.21,"uptime_pct":98.766,"timestamp":20250302},
  {"region":"apac","service":"payments","latency_ms":123.64,"uptime_pct":98.185,"timestamp":20250303},
  {"region":"apac","service":"catalog","latency_ms":139.88,"uptime_pct":97.631,"timestamp":20250304},
  {"region":"apac","service":"payments","latency_ms":157.89,"uptime_pct":97.734,"timestamp":20250305},
  {"region":"apac","service":"payments","latency_ms":145.15,"uptime_pct":97.843,"timestamp":20250306},
  {"region":"apac","service":"analytics","latency_ms":182.5,"uptime_pct":99.239,"timestamp":20250307},
  {"region":"apac","service":"analytics","latency_ms":183.48,"uptime_pct":97.789,"timestamp":20250308},
  {"region":"apac","service":"recommendations","latency_ms":152.32,"uptime_pct":98.974,"timestamp":20250309},
  {"region":"apac","service":"catalog","latency_ms":182.88,"uptime_pct":97.734,"timestamp":20250310},
  {"region":"apac","service":"analytics","latency_ms":121.18,"uptime_pct":99.467,"timestamp":20250311},
  {"region":"apac","service":"payments","latency_ms":125.51,"uptime_pct":99.012,"timestamp":20250312},
  {"region":"emea","service":"catalog","latency_ms":143.1,"uptime_pct":98.323,"timestamp":20250301},
  {"region":"emea","service":"support","latency_ms":207.23,"uptime_pct":99.23,"timestamp":20250302},
  {"region":"emea","service":"support","latency_ms":179.65,"uptime_pct":99.117,"timestamp":20250303},
  {"region":"emea","service":"payments","latency_ms":125.91,"uptime_pct":98.792,"timestamp":20250304},
  {"region":"emea","service":"support","latency_ms":176.22,"uptime_pct":97.617,"timestamp":20250305},
  {"region":"emea","service":"recommendations","latency_ms":217.2,"uptime_pct":97.357,"timestamp":20250306},
  {"region":"emea","service":"payments","latency_ms":182.23,"uptime_pct":99.036,"timestamp":20250307},
  {"region":"emea","service":"catalog","latency_ms":141.26,"uptime_pct":98.078,"timestamp":20250308},
  {"region":"emea","service":"checkout","latency_ms":217.01,"uptime_pct":99.125,"timestamp":20250309},
  {"region":"emea","service":"analytics","latency_ms":167.46,"uptime_pct":97.769,"timestamp":20250310},
  {"region":"emea","service":"payments","latency_ms":181.88,"uptime_pct":98.88,"timestamp":20250311},
  {"region":"emea","service":"analytics","latency_ms":168.32,"uptime_pct":97.159,"timestamp":20250312},
  {"region":"amer","service":"payments","latency_ms":197.15,"uptime_pct":98.707,"timestamp":20250301},
  {"region":"amer","service":"catalog","latency_ms":150.16,"uptime_pct":98.233,"timestamp":20250302},
  {"region":"amer","service":"catalog","latency_ms":157.22,"uptime_pct":98.615,"timestamp":20250303},
  {"region":"amer","service":"support","latency_ms":126.13,"uptime_pct":98.685,"timestamp":20250304},
  {"region":"amer","service":"recommendations","latency_ms":127.54,"uptime_pct":98.97,"timestamp":20250305},
  {"region":"amer","service":"catalog","latency_ms":126.8,"uptime_pct":97.635,"timestamp":20250306},
  {"region":"amer","service":"analytics","latency_ms":102.04,"uptime_pct":98.566,"timestamp":20250307},
  {"region":"amer","service":"analytics","latency_ms":111.05,"uptime_pct":98.381,"timestamp":20250308},
  {"region":"amer","service":"analytics","latency_ms":205.85,"uptime_pct":98.923,"timestamp":20250309},
  {"region":"amer","service":"recommendations","latency_ms":199.24,"uptime_pct":97.286,"timestamp":20250310},
  {"region":"amer","service":"checkout","latency_ms":103.58,"uptime_pct":99.366,"timestamp":20250311},
  {"region":"amer","service":"payments","latency_ms":128.85,"uptime_pct":99.294,"timestamp":20250312}
]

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
        uptimes = [r["uptime_pct"] for r in region_records]  # fixed field name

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