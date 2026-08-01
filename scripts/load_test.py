from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import time
from urllib.request import Request, urlopen

URL = os.getenv("ORDER_URL", "http://localhost:8088/api/orders")
REQUESTS = int(os.getenv("REQUESTS", "100"))
WORKERS = int(os.getenv("WORKERS", "10"))

def send(i: int) -> tuple[int, float]:
    payload = json.dumps({"customerId": f"LOAD-{i}", "amount": 25 + (i % 1000)}).encode()
    request = Request(URL, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    start = time.perf_counter()
    with urlopen(request, timeout=10) as response:
        response.read()
        return response.status, time.perf_counter() - start

start = time.perf_counter()
results = []
with ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futures = [pool.submit(send, i) for i in range(REQUESTS)]
    for future in as_completed(futures):
        results.append(future.result())

elapsed = time.perf_counter() - start
latencies = sorted(duration for _, duration in results)
p95 = latencies[max(0, int(len(latencies) * 0.95) - 1)]
print(f"requests={len(results)} elapsed={elapsed:.2f}s rate={len(results)/elapsed:.1f}/s p95={p95*1000:.0f}ms")
