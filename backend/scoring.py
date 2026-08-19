from __future__ import annotations


def severity_label(score: float) -> str:
    if score >= 65:
        return "High"
    if score >= 35:
        return "Medium"
    if score > 0:
        return "Low"
    return "None"


def priority_label(score: float) -> str:
    if score >= 70:
        return "Urgent"
    if score >= 45:
        return "High"
    if score >= 20:
        return "Medium"
    return "Low"


def calculate_priority(severity_score: float, traffic_density: int) -> float:
    """Transparent PBL formula: 70% damage severity + 30% traffic impact."""
    traffic = max(1, min(10, int(traffic_density))) * 10
    return round(min(100.0, severity_score * 0.70 + traffic * 0.30), 1)
