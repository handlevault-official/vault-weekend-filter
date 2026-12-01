cd vault-schedule-auto-filter

cat << 'EOF' > README.md
# Vault — HandleVault

![Sesame Gray Mascot Vacation](./assets/sesame-vacation.svg)

> **"Taking a vacation—please don't force it open."** — **Sesame** (the gray cat mascot of **Vault**) during **Saturday–Sunday** reset mode.

## Core Rules
- **Mascot:** **Sesame** — strictly **gray** (never brown), a reminder on weekends that the system is in rest/filter mode.
- **What Vault Is:** Digital apps and utility tools only (**Kuryente Check** for the Philippines, **Digital Letters**, **Planner**, **RSVP**, and **Design + Send**). It is **not** an investment, co-op, or guaranteed income scheme.
- **Pricing & Payment Limits:**
  - **Minimum:** `$2` per month.
  - **Allowed Maximum:** Up to `$199`.
  - **Ko-fi Cap & Split Payment:** When `$100` is the set maximum on **Ko-fi** (or when an amount exceeds the Ko-fi limit), **the payment method is split** (`$100` max on Ko-fi + remaining balance up to `$199` through a separate payment transaction or alternate payment method).
  - **No Refunds:** **No-refund policy** once paid.
- **AI-Tool Style Quota, Unique IPs & No Global Site Lock:**
  - Works like an AI tool usage limit/lock—**the entire website does not lock**, and there is no "banned" or harsh lockout screen.
  - Shows only a **countdown timer** and **motif reset** (`Reset due in...`) that refreshes cleanly after an exit.
  - Counts **unique IP addresses** with a **daily `1,000` reset** (`Asia/Manila`) and **no forever lock**—preventing a single person or IP from logging `1,000` times to lock everything out while other unique IPs remain unaffected.
- **Schedule (5 Days Use / 2 Days Reset):**
  - **Monday–Friday:** Active window for using and exploring the apps.
  - **Saturday–Sunday:** *Vacation* and *auto-filter* mode so the solo developer can rest and incoming requests are filtered (focused only on orientation, replies, and repairs).
- **Choice Protection:** Recorded user choices are locked with a hash fingerprint so any alteration is immediately detectable, while the developer retains full control to update the system.
EOF

git add README.md
git commit -m "Update README with AI-tool quota style, unique IP daily reset, and countdown motif reset"
git push -u origin main
