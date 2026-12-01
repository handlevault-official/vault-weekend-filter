import json
from datetime import datetime
from zoneinfo import ZoneInfo


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_day_mode(config: dict, now: datetime | None = None) -> dict:
    tz = ZoneInfo(config["schedule"]["timezone"])
    current = now.astimezone(tz) if now else datetime.now(tz)
    day_name = current.strftime("%A")
    is_weekend = day_name in config["schedule"]["vacation_and_filter_days"]

    return {
        "timestamp_manila": current.isoformat(),
        "day": day_name,
        "mode": "VACATION_AND_AUTO_FILTER (2-Day Reset)" if is_weekend else "ACTIVE_APP_USE (5-Day Window)",
        "site_status": "Vacation / Auto-Filter Mode" if is_weekend else "Active Exploration & Utility Mode",
    }


def evaluate_lead(lead_text: str, explored_app: bool, current_members: int, config: dict) -> dict:
    text = (lead_text or "").lower()
    cap = config["membership"]["member_cap"]

    if current_members >= cap:
        return {
            "status": "ARCHIVED_CAP_REACHED",
            "reason": f"Member cap of {cap} reached. POV is archived.",
            "action": "Archive POV / close recruitment queue",
        }

    high_hits = [k for k in config["auto_filter_rules"]["high_intent_signals"] if k in text]
    low_hits = [k for k in config["auto_filter_rules"]["low_intent_or_mismatch_signals"] if k in text]

    if low_hits and not high_hits:
        return {
            "status": "FILTERED_OUT",
            "reason": f"Mismatch signals detected ({', '.join(low_hits)}). Vault is tools-only, not a co-op or income scheme.",
            "action": "Skip / auto-archive",
        }

    score = len(high_hits) * 2 + (2 if explored_app else 0) - len(low_hits) * 3

    if score >= 2 and explored_app:
        tier = "PRIORITY_REVIEW (Sabado-Linggo)"
    elif score >= 1:
        tier = "STANDARD_QUEUE (Sabado-Linggo)"
    else:
        tier = "LOW_SIGNAL_HOLD"

    return {
        "status": "KEPT",
        "score": score,
        "tier": tier,
        "high_intent_matches": high_hits,
        "low_intent_matches": low_hits,
        "explored_app": explored_app,
        "action": "Queue for Sabado-Linggo batch review",
    }


if __name__ == "__main__":
    cfg = load_config()
    print("=== VAULT SCHEDULE & AUTO-FILTER STATUS ===")
    print(json.dumps(get_day_mode(cfg), indent=2))

    sample_leads = [
        ("Gusto ko i-try kuryente check at digital letters, tipid sa life", True),
        ("Paano kumita ng easy money o guaranteed income sa co-op?", False),
        ("Gusto lang ng convenience sa planner at rsvp", True),
    ]

    print("\n=== SAMPLE AUTO-FILTER RESULTS ===")
    for text, explored in sample_leads:
        res = evaluate_lead(text, explored, current_members=120, config=cfg)
        print(json.dumps({"input": text, **res}, indent=2, ensure_ascii=False))
