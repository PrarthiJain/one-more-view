import runpod

app = runpod.App("one-more-view")


@app.queue(name="plan_scan", cpu="cpu3c-2-4", workers=(0, 1), idle_timeout=15,
           dependencies=["numpy"], execution_timeout_ms=60000)
def plan_scan(job: dict) -> dict:
    import os
    from tomography import solve
    result = solve(job)
    result["worker"] = os.environ.get("RUNPOD_POD_ID", "local")
    return result
