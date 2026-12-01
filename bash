mkdir -p vault-schedule-auto-filter
cd vault-schedule-auto-filter

cat << 'EOF' > config.json
{
  "brand": "Vault",
  "repository": "handlevault-official/vault-weekend-filter",
  "mascot": {
    "name": "Sesame",
    "color": "gray",
    "notes": "Strictly gray mascot, never brown"
  },
  "identity": {
    "type": "digital_tools_only",
    "not_investment_or_coop": true,
    "target_market": "Philippines-focused utilities",
    "core_tools": [
      "kuryente_check",
      "digital_letters",
      "planner",
      "rsvp",
      "design_and_send"
    ]
  },
  "membership": {
    "price_usd_monthly": 2,
    "minimum_usd": 2,
    "allowed_max_usd": 199,
    "kofi_cap_usd": 100,
    "split_payment_above_kofi_cap": true,
    "daily_count_cap": 1000,
    "unique_ip_count_cap": 1000,
    "count_unique_ips_only": true,
    "prevent_single_ip_1000_spam": true,
    "lock_website_globally": false,
    "reset_frequency": "daily",
    "reset_timezone": "Asia/Manila",
    "permanent_lock_on_cap": false,
    "gross_ceiling_usd_monthly": 2000,
    "refund_policy": "no_refund",
    "archive_pov_on_cap": false
  },
  "usage_lock": {
    "style": "ai_tool_quota_per_user_or_ip",
    "website_remains_accessible": true,
    "lock_applies_to_quota_exceeded_only": true
  },
  "reset_motif": {
    "style": "countdown_and_motif_reset_only",
    "show_countdown_timer": true,
    "reset_due_label": "Reset due in",
    "trigger_on_exit": "refresh_countdown_only",
    "lock_entire_page": false,
    "show_ban_or_lockout_message": false
  },
  "schedule": {
    "timezone": "Asia/Manila",
    "active_days": [
      "Monday",
      "Tuesday",
      "Wednesday",
      "Thursday",
      "Friday"
    ],
    "vacation_and_filter_days": [
      "Saturday",
      "Sunday"
    ],
    "weekend_tasks": [
      "orientation",
      "replies",
      "repairs",
      "auto_filter"
    ]
  },
  "auto_filter_rules": {
    "high_intent_signals": [
      "tipid sa life",
      "kuryente check",
      "digital letter",
      "penpal",
      "planner",
      "rsvp",
      "design + send",
      "app explore"
    ],
    "low_intent_or_mismatch_signals": [
      "easy money",
      "guaranteed income",
      "investment",
      "co-op",
      "mlm",
      "passive income without effort"
    ]
  },
  "choice_lock": {
    "algorithm": "SHA-256",
    "dev_can_update_code_and_config": true,
    "external_tamper_detected_by_hash_mismatch": true
  }
}
EOF

cat << 'EOF' > README.md
# Vault — HandleVault

> **"Taking a vacation—please don't force it open."** — **Sesame** (the gray cat mascot of **Vault**) during **Saturday–Sunday** reset mode.

## Core Rules
- **Mascot:** **Sesame** — strictly **gray** (never brown), a reminder on weekends that the system is in rest/filter mode.
- **What Vault Is:** Digital apps and utility tools only (**Kuryente Check** for the Philippines, **Digital Letters**, **Planner**, **RSVP**, and **Design + Send**). It is **not** an investment, co-op, or guaranteed income scheme.
- **Pricing & Payment Limits:**
  - **Minimum:** `$2` per month.
  - **Allowed Maximum:** Up to `$199`.
  - **Ko-fi Cap & Split Payment:** When `$100` is the set maximum on **Ko-fi** (or when an amount exceeds the Ko-fi limit), **the payment method is split** (`$100` max on Ko-fi + remaining balance up to `$199` through a separate payment transaction or alternate payment method).
  - **No Refunds:** **No-refund policy** once paid.
- **Daily Reset, Unique IPs & No Global Site Lock:**
  - Resets **every day** (`1,000` count reset, **no forever lock**).
  - Counts **unique IP addresses**, not one person logging `1,000` times.
  - Works like an AI tool quota/lock—**does not lock the whole website** or look like a ban; shows only a **countdown timer** and **motif reset** (`Reset due in...`) after an exit.
- **Schedule (5 Days Use / 2 Days Reset):**
  - **Monday–Friday:** Active window for using and exploring the apps.
  - **Saturday–Sunday:** *Vacation* and *auto-filter* mode so the solo developer can rest and incoming requests are filtered (focused only on orientation, replies, and repairs).
- **Choice Protection:** Recorded user choices are locked with a hash fingerprint so any alteration is immediately detectable, while the developer retains full control to update the system.
EOF

git status
