cd vault-schedule-auto-filter

cat << 'EOF' > server.py
import hashlib
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_choice_hash(choice_payload: str) -> str:
    return hashlib.sha256(choice_payload.encode("utf-8")).hexdigest()


def compute_reset_countdown(
    config: dict,
    now: datetime | None = None,
    exited_session: bool = False,
) -> dict:
    reset_cfg = config.get("reset_motif", {})
    tz_name = config.get("membership", {}).get(
        "reset_timezone",
        config.get("schedule", {}).get("timezone", "Asia/Manila"),
    )
    tz = ZoneInfo(tz_name)
    current = now.astimezone(tz) if now else datetime.now(tz)

    next_midnight = (current + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    remaining = max(timedelta(0), next_midnight - current)
    hours, rem = divmod(int(remaining.total_seconds()), 3600)
    minutes, seconds = divmod(rem, 60)
    countdown_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    label = reset_cfg.get("reset_due_label", "Reset due in")
    trigger = reset_cfg.get("trigger_on_exit", "refresh_countdown_only")

    return {
        "timezone": tz_name,
        "label": label,
        "countdown": countdown_str,
        "motif_text": f"{label} {countdown_str}",
        "show_countdown_timer": reset_cfg.get("show_countdown_timer", True),
        "trigger_on_exit": trigger,
        "refreshed_on_exit": bool(exited_session and trigger == "refresh_countdown_only"),
        "lock_entire_page": False,
        "show_ban_or_lockout_message": False,
    }


def evaluate_action_quota(
    ip_address: str,
    action_name: str,
    actions_used_in_window: int,
    is_kofi_member: bool,
    seen_unique_ips: set[str],
    config: dict,
    free_action_limit: int = 3,
    now: datetime | None = None,
    exited_session: bool = False,
) -> dict:
    mem_cfg = config.get("membership", {})
    daily_cap = mem_cfg.get(
        "unique_ip_count_cap",
        mem_cfg.get("daily_count_cap", 3333000),
    )

    clean_ip = (ip_address or "").strip()
    is_new_unique_ip = clean_ip not in seen_unique_ips and bool(clean_ip)
    if is_new_unique_ip:
        seen_unique_ips.add(clean_ip)

    unique_count = len(seen_unique_ips)
    countdown = compute_reset_countdown(config, now=now, exited_session=exited_session)

    if is_kofi_member:
        return {
            "ip": clean_ip,
            "action": action_name,
            "is_kofi_member": True,
            "counted_as_unique_ip": is_new_unique_ip,
            "unique_ip_count_today": unique_count,
            "daily_unique_ip_cap": daily_cap,
            "allowed": True,
            "continuous_access": True,
            "server_refresh_mode": "continuous_with_server_refresh",
            "lock_website_globally": False,
            "reset_motif": countdown,
            "note": "Ko-fi member: tuloy-tuloy na paggamit kada action at server refresh nang walang lock.",
        }

    used = max(0, int(actions_used_in_window))
    allowed = (used < free_action_limit) and (unique_count <= daily_cap)
    remaining_actions = max(0, free_action_limit - used - (1 if allowed else 0))

    return {
        "ip": clean_ip,
        "action": action_name,
        "is_kofi_member": False,
        "counted_as_unique_ip": is_new_unique_ip,
        "unique_ip_count_today": unique_count,
        "daily_unique_ip_cap": daily_cap,
        "free_action_limit_per_window": free_action_limit,
        "remaining_free_actions": remaining_actions,
        "allowed": allowed,
        "continuous_access": False,
        "server_refresh_mode": "per_action_reset_timer_for_refresh",
        "lock_website_globally": False,
        "reset_motif": countdown,
        "note": (
            f"Allowed ({remaining_actions} free action(s) left)."
            if allowed
            else f"Free action limit reached — {countdown['motif_text']} para sa refresh (walang site lock)."
        ),
    }


def record_ip_event(
    seen_unique_ips: set[str],
    ip_address: str,
    config: dict,
    now: datetime | None = None,
    exited_session: bool = False,
    is_kofi_member: bool = False,
) -> dict:
    mem_cfg = config.get("membership", {})
    daily_cap = mem_cfg.get(
        "unique_ip_count_cap",
        mem_cfg.get("daily_count_cap", 3333000),
    )
    count_unique_only = mem_cfg.get("count_unique_ips_only", True)

    clean_ip = (ip_address or "").strip()
    is_new_unique_ip = clean_ip not in seen_unique_ips and bool(clean_ip)

    if is_new_unique_ip:
        seen_unique_ips.add(clean_ip)

    unique_count = len(seen_unique_ips)
    quota_exceeded = (not is_kofi_member) and count_unique_only and (unique_count > daily_cap)
    countdown = compute_reset_countdown(config, now=now, exited_session=exited_session)

    return {
        "ip": clean_ip,
        "is_kofi_member": is_kofi_member,
        "access_mode": (
            "CONTINUOUS_KO_FI_REFRESH" if is_kofi_member else "PER_ACTION_QUOTA_WITH_RESET_TIMER"
        ),
        "counted_as_unique_ip": is_new_unique_ip if count_unique_only else bool(clean_ip),
        "unique_ip_count_today": unique_count,
        "daily_unique_ip_cap": daily_cap,
        "monthly_ceiling": mem_cfg.get("monthly_ceiling_count", 99990000),
        "lock_website_globally": False,
        "permanent_lock_on_cap": False,
        "website_remains_accessible": True,
        "quota_exceeded_for_new_unique_ip": quota_exceeded,
        "status_notice": (
            "CONTINUOUS_ACCESS_NO_LOCK"
            if is_kofi_member
            else ("QUOTA_NOTICE_COUNTDOWN_ONLY" if quota_exceeded else "OK_NO_LOCK")
        ),
        "reset_motif": countdown,
    }


def evaluate_access_mode(
    ip_address: str,
    is_kofi_member: bool,
    seen_unique_ips: set[str],
    config: dict,
    now: datetime | None = None,
    exited_session: bool = False,
) -> dict:
    event = record_ip_event(
        seen_unique_ips=seen_unique_ips,
        ip_address=ip_address,
        config=config,
        now=now,
        exited_session=exited_session,
        is_kofi_member=is_kofi_member,
    )
    countdown = event["reset_motif"]

    if is_kofi_member:
        return {
            **event,
            "continuous_access": True,
            "server_refresh_mode": "continuous_with_server_refresh",
            "note": "Tuloy-tuloy na paggamit at server refresh para sa Ko-fi member; walang global site lock.",
        }

    return {
        **event,
        "continuous_access": False,
        "server_refresh_mode": "per_action_reset_timer_for_refresh",
        "note": (
            f"May {countdown['motif_text']} para sa server/session refresh; "
            "puwedeng mag-Ko-fi membership para sa tuloy-tuloy na paggamit."
        ),
    }


def get_day_mode(config: dict, now: datetime | None = None) -> dict:
    tz = ZoneInfo(config["schedule"]["timezone"])
    current = now.astimezone(tz) if now else datetime.now(tz)
    day_name = current.strftime("%A")
    is_weekend = day_name in config["schedule"]["vacation_and_filter_days"]

    return {
        "timestamp_manila": current.isoformat(),
        "day": day_name,
        "mascot": config.get("mascot", {}).get("name", "Sesame"),
        "mascot_color": config.get("mascot", {}).get("color", "gray"),
        "mode": (
            "VACATION_AND_AUTO_FILTER (2-Day Reset)"
            if is_weekend
            else "ACTIVE_APP_USE (5-Day Window)"
        ),
        "site_status": (
            "Vacation / Auto-Filter Mode (No Global Lock)"
            if is_weekend
            else "Active Exploration & Utility Mode (No Global Lock)"
        ),
        "lock_website_globally": False,
    }


def evaluate_lead(
    lead_text: str,
    explored_app: bool,
    config: dict,
    unique_ip_count_today: int = 0,
    exited_session: bool = False,
    is_kofi_member: bool = False,
) -> dict:
    text = (lead_text or "").lower()
    mem_cfg = config.get("membership", {})
    daily_cap = mem_cfg.get(
        "unique_ip_count_cap",
        mem_cfg.get("daily_count_cap", 3333000),
    )

    high_hits = [
        k for k in config["auto_filter_rules"]["high_intent_signals"] if k in text
    ]
    low_hits = [
        k
        for k in config["auto_filter_rules"]["low_intent_or_mismatch_signals"]
        if k in text
    ]

    if low_hits and not high_hits:
        return {
            "status": "FILTERED_OUT",
            "reason": (
                f"Mismatch signals detected ({', '.join(low_hits)}). "
                "Vault is tools-only, not a co-op or income scheme."
            ),
            "action": "Skip / auto-archive",
            "lock_website_globally": False,
            "reset_motif": compute_reset_countdown(config, exited_session=exited_session),
        }

    score = len(high_hits) * 2 + (2 if explored_app else 0) - len(low_hits) * 3

    if score >= 2 and explored_app:
        tier = "PRIORITY_REVIEW (Sabado-Linggo)"
    elif score >= 1:
        tier = "STANDARD_QUEUE (Sabado-Linggo)"
    else:
        tier = "LOW_SIGNAL_HOLD"

    if is_kofi_member:
        quota_note = "Ko-fi member continuous access active; no global lock."
    elif unique_ip_count_today > daily_cap:
        quota_note = "Daily unique IP cap reached; showing countdown motif reset only without page lock."
    else:
        quota_note = "Within daily unique IP quota with per-action reset timer for refresh; no global lock."

    return {
        "status": "KEPT",
        "score": score,
        "tier": tier,
        "high_intent_matches": high_hits,
        "low_intent_matches": low_hits,
        "explored_app": explored_app,
        "is_kofi_member": is_kofi_member,
        "unique_ip_count_today": (
            unique_ip_count_today
            if not isinstance(unique_ip_count_today, set)
            else len(unique_ip_count_today)
        ),
        "daily_unique_ip_cap": daily_cap,
        "quota_note": quota_note,
        "lock_website_globally": False,
        "permanent_lock_on_cap": False,
        "reset_motif": compute_reset_countdown(config, exited_session=exited_session),
        "action": "Queue for Sabado-Linggo batch review",
    }


if __name__ == "__main__":
    cfg = load_config()
    print("=== VAULT SCHEDULE & AUTO-FILTER STATUS ===")
    print(json.dumps(get_day_mode(cfg), indent=2, ensure_ascii=False))

    sample_ips: set[str] = set()
    print("\n=== SAMPLE PER-ACTION QUOTA & RESET CHECK ===")
    for used_actions, is_member in [(2, False), (3, False), (10, True)]:
        act_res = evaluate_action_quota(
            ip_address="203.177.1.10",
            action_name="digital_letters",
            actions_used_in_window=used_actions,
            is_kofi_member=is_member,
            seen_unique_ips=sample_ips,
            config=cfg,
            free_action_limit=3,
            exited_session=True,
        )
        print(json.dumps(act_res, indent=2, ensure_ascii=False))

    sample_leads = [
        ("Gusto ko i-try kuryente check at digital letters, tipid sa life", True, False),
        ("Paano kumita ng easy money o guaranteed income sa co-op?", False, False),
        ("Gusto lang ng convenience sa planner at rsvp", True, True),
    ]

    print("\n=== SAMPLE AUTO-FILTER RESULTS ===")
    for text, explored, is_member in sample_leads:
        res = evaluate_lead(
            text,
            explored,
            config=cfg,
            unique_ip_count_today=len(sample_ips),
            exited_session=True,
            is_kofi_member=is_member,
        )
        print(json.dumps({"input": text, **res}, indent=2, ensure_ascii=False))
EOF

python3 server.py
git add server.py
git commit -m "Switch server.py quota logic from per-hour to per-action free runs with reset timer"
git push -u origin main
            
