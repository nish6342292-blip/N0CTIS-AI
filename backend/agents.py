import re
from backend.llm import optional_llm_summary

def investigate(description: str) -> dict:
    lowered = description.lower()
    metrics = {}
    patterns = {
        "cpu_percent": r"cpu(?: usage)?\D{0,12}(\d{1,3})\s*%",
        "latency_ms": r"(?:latency|response time)\D{0,12}(\d{1,6})\s*ms",
        "error_rate_percent": r"(?:error rate|errors?)\D{0,12}(\d{1,3})\s*%",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, lowered)
        if match:
            metrics[key] = float(match.group(1))
    signals = []
    for term in ("timeout", "unavailable", "dependency", "database", "memory", "overload", "5xx", "failed", "failure"):
        if term in lowered:
            signals.append(term)
    if not signals:
        signals = ["general service degradation"]
    return {
        "summary": optional_llm_summary(description) or description[:240],
        "metrics": metrics,
        "signals": sorted(set(signals)),
        "evidence": [
            f"Incident description contains signal: {signal}" for signal in sorted(set(signals))
        ],
    }

def diagnose(description: str, investigation: dict) -> dict:
    signals = investigation["signals"]
    if "dependency" in signals or "unavailable" in signals:
        cause = "Possible upstream service or dependency outage"
    elif "database" in signals or "timeout" in signals:
        cause = "Possible database saturation or request timeout"
    elif "overload" in signals or "cpu" in description.lower():
        cause = "Possible compute capacity pressure"
    elif "memory" in signals:
        cause = "Possible memory pressure"
    else:
        cause = "Insufficient evidence for a definitive root cause"
    confidence = 0.85 if len(signals) >= 2 else 0.70 if signals[0] != "general service degradation" else 0.45
    return {"root_cause": cause, "confidence": confidence, "evidence_count": len(investigation["evidence"])}

def plan_recovery(diagnosis: dict, investigation: dict) -> list[str]:
    cause = diagnosis["root_cause"].lower()
    if "dependency" in cause:
        return [
            "Check upstream dependency health and recent deployment changes.",
            "Route traffic to a healthy dependency instance if one is available.",
            "Retry failed requests with bounded backoff and monitor error rate.",
            "Verify service health before closing the incident.",
        ]
    if "database" in cause:
        return [
            "Inspect database health, connection pool saturation, and slow queries.",
            "Reduce non-critical load and restore healthy connection capacity.",
            "Re-run a small health check and monitor latency and errors.",
        ]
    if "capacity" in cause or "memory" in cause:
        return [
            "Inspect resource utilization and recent workload changes.",
            "Scale or restart only an approved unhealthy instance.",
            "Monitor resource levels, latency, and error rate after the change.",
        ]
    return [
        "Collect service logs, traces, and dependency health checks.",
        "Compare recent changes with the incident start time.",
        "Choose a low-risk remediation after confirming the root cause.",
        "Run health checks and monitor recovery signals.",
    ]

def execute_recovery(plan: list[str]) -> dict:
    """A safe demo simulation. It does not operate on real infrastructure."""
    return {
        "execution_mode": "SIMULATED",
        "actions": [f"Simulated: {step}" for step in plan],
        "note": "No production systems or external infrastructure were modified.",
    }

def verify_recovery(investigation: dict, execution: dict) -> dict:
    # A deterministic demo verification result, not a real system health probe.
    return {
        "verified": True,
        "method": "simulated_post_action_check",
        "checks": [
            "Recovery workflow completed",
            "Human-approved execution path was used",
            "No production infrastructure was modified",
        ],
        "note": "This is a workflow demonstration, not proof that a live service recovered.",
    }
