import json, os, random, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "https://ibsemojqgf.execute-api.us-east-1.amazonaws.com/prod"
OPTIONS = ["Python", "JavaScript", "Java", "Go"]
TOTAL_VOTES = 500
CONCURRENCY = 25
ID_TOKEN = os.environ.get("COGNITO_ID_TOKEN", "").strip()

def http_json(method, path, payload=None):
    url = BASE_URL.rstrip("/") + path
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if ID_TOKEN:
        headers["Authorization"] = f"Bearer {ID_TOKEN}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return resp.status, body, (time.perf_counter() - t0) * 1000
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            body = json.loads(raw)
        except Exception:
            body = {"raw": raw}
        return e.code, body, (time.perf_counter() - t0) * 1000

def percentile(values, p):
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, int(round((p / 100.0) * (len(s) - 1))))
    return s[idx]

def main():
    status, poll, _ = http_json("POST", "/polls", {
        "title": "Load Test 500 Votes - Week 3",
        "options": OPTIONS
    })
    assert status == 201, f"Tao poll that bai: {status} {poll}"
    poll_id = poll["pollId"]
    print(f"Da tao poll test: {poll_id}")

    t_start = time.perf_counter()
    statuses = {}
    latencies = []

    def send_vote(i):
        voter_id = f"loadtest-{i:04d}"
        opt = random.choice(OPTIONS)
        return http_json("POST", f"/polls/{poll_id}/vote", {
            "voterId": voter_id,
            "option": opt
        })

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        futures = [pool.submit(send_vote, i) for i in range(1, TOTAL_VOTES + 1)]
        for f in as_completed(futures):
            code, _, ms = f.result()
            statuses[code] = statuses.get(code, 0) + 1
            latencies.append(ms)

    elapsed = time.perf_counter() - t_start
    print("\n=== KET QUA 500 LUOT BO PHIEU ===")
    print(f"Tong thoi gian : {elapsed:.2f}s | Thong luong: {TOTAL_VOTES / elapsed:.2f} req/s")
    print(f"Phan bo HTTP   : {statuses}")
    print(f"Do tre (ms)    : avg={sum(latencies)/len(latencies):.1f} | p95={percentile(latencies, 95):.1f} | p99={percentile(latencies, 99):.1f}")

    # Kiểm tra chống trùng lặp: gửi lại 10 voterId đã vote
    dup_409 = 0
    for i in range(1, 11):
        code, _, _ = http_json("POST", f"/polls/{poll_id}/vote", {
            "voterId": f"loadtest-{i:04d}",
            "option": OPTIONS[0]
        })
        if code == 409:
            dup_409 += 1
    print(f"Test trung lap : {dup_409}/10 tra ve 409 Conflict")

    # Đối chiếu tổng phiếu thực tế trên DynamoDB
    r_code, result, _ = http_json("GET", f"/polls/{poll_id}/results")
    counts = result.get("counts", {})
    total_saved = sum(counts.values())
    print(f"Ket qua DB     : {counts} | Tong = {total_saved}/{TOTAL_VOTES} (GET {r_code})")

if __name__ == "__main__":
    main()
