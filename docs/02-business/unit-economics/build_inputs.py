"""Builds the CommunityOS unit economics input files for founder-cfo.
Every figure is either sourced (see sources.md) or marked ESTIMATE."""
import json, os, sys
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

USD = 94.0      # Rs per USD, mid-market early Nov 2026
GST = 1.18      # not GST-registered yet, so 18% GST on inputs is a real cost
H = 730         # hours in a month

def usd(v):     # USD per month -> Rs per month incl. GST
    return round(v * USD * GST)

# ---------- message volume per flat per month (ESTIMATE, from wave-1 templates) ----------
utility_msgs = {
    "bill_issued": 1.0, "reminder_before_due": 0.7, "reminder_due": 0.5,
    "reminder_overdue (7/15/30 days)": 0.6, "claim_received + payment_receipt": 1.5,
    "notice_ack_reminder": 0.5, "helpdesk updates": 0.6, "poll_open": 0.2,
    "notices (2 per month)": 2.0,
}
total_msgs = sum(utility_msgs.values())            # 7.6
WA_UTILITY = 0.115 * GST                            # Meta India utility rate + GST
WA_MARKETING = 0.8631 * GST                         # Meta India marketing rate + GST
SMS = 0.20 * GST                                    # MSG91 list rate at ~30k-volume tier + GST
wa_share = 0.90                                     # ESTIMATE: 10% fall back to SMS
otp_sms_per_flat = 0.5                              # ESTIMATE: sign-ins needing an OTP
emails_per_flat = 3
SES = 0.10 / 1000 * USD * GST                       # per email

def variable(price, notices_as_marketing=False):
    wa_cost = total_msgs * wa_share * WA_UTILITY
    if notices_as_marketing:
        wa_cost += utility_msgs["notices (2 per month)"] * wa_share * (WA_MARKETING - WA_UTILITY)
    return [
        {"label": "WhatsApp messages (%.1f per flat, 90%% delivered on WhatsApp%s)" % (total_msgs, ", notices billed as marketing" if notices_as_marketing else ""), "cost": round(wa_cost, 3)},
        {"label": "SMS fallback (10% of messages)", "cost": round(total_msgs * (1 - wa_share) * SMS, 3)},
        {"label": "Sign-in OTP by SMS (0.5 per flat)", "cost": round(otp_sms_per_flat * SMS, 3)},
        {"label": "Email via SES (3 per flat)", "cost": round(emails_per_flat * SES, 3)},
        {"label": "Storage and compute that grows with flats (ESTIMATE)", "cost": 0.05},
        {"label": "Collecting our own invoice by gateway, 2.36% of price (zero if the society pays by NEFT)", "cost": round(price * 0.0236, 3)},
    ]

# ---------- fixed monthly ----------
fargate_task = (0.5 * 0.03238 + 1 * 0.00356) * 1.15 * H   # ARM 0.5 vCPU 1 GB, +15% Mumbai buffer (ESTIMATE)
planned = [
    {"label": "Fargate: 2 API tasks + 1 worker", "cost": usd(3 * fargate_task)},
    {"label": "RDS PostgreSQL db.t4g.small Multi-AZ + 20 GB storage", "cost": usd(62 + 5.2)},
    {"label": "RDS Proxy (ESTIMATE)", "cost": usd(2 * 0.015 * H)},
    {"label": "Application Load Balancer (ESTIMATE incl. capacity units)", "cost": usd(0.0225 * H + 5.8)},
    {"label": "NAT gateway (ESTIMATE, Mumbai hourly + data)", "cost": usd(40)},
    {"label": "Public IPv4 addresses (3)", "cost": usd(3 * 0.005 * H)},
    {"label": "Logs, secrets, keys, DNS, S3, image registry, backup copy (ESTIMATE)", "cost": usd(20)},
    {"label": "Staging account, run part-time (ESTIMATE)", "cost": usd(50)},
]
lean = [
    {"label": "One EC2 t4g.small running API + worker in Docker (ESTIMATE)", "cost": usd(0.0184 * H)},
    {"label": "RDS PostgreSQL db.t4g.small single-AZ + 20 GB storage", "cost": usd(31 + 2.6)},
    {"label": "Public IPv4 address (1)", "cost": usd(0.005 * H)},
    {"label": "Logs, secrets, DNS, S3, backup copy (ESTIMATE)", "cost": usd(10)},
    {"label": "Staging on demand only (ESTIMATE)", "cost": usd(10)},
]
common_fixed = [
    {"label": "Vercel Pro, 1 seat", "cost": usd(20)},
    {"label": "Domain (ESTIMATE, Rs 1,200 a year)", "cost": 100},
    {"label": "Phone line for the WhatsApp Business number (ESTIMATE)", "cost": 200},
    {"label": "Apple Developer Program, USD 99 a year", "cost": round(99 * USD * GST / 12)},
    {"label": "Error tracking (Sentry free tier)", "cost": 0},
]

startup = [
    {"label": "Dev environment during an 8-month build (ESTIMATE, USD 40 a month)", "cost": usd(8 * 40)},
    {"label": "Messages during a 3-month free pilot, 500 flats", "cost": 0},  # filled below
    {"label": "Business registration, when you register (ESTIMATE)", "cost": 12000},
    {"label": "SMS DLT entity registration (ESTIMATE)", "cost": 5900},
    {"label": "Chartered accountant review of accounting specs (ESTIMATE)", "cost": 15000},
    {"label": "Lawyer: privacy notice, terms, data processing agreement (ESTIMATE)", "cost": 25000},
    {"label": "External security test before pilot (ESTIMATE)", "cost": 75000},
    {"label": "Google Play developer account, USD 25 once", "cost": usd(25)},
    {"label": "Pilot onboarding material: posters, printing (ESTIMATE)", "cost": 5000},
]
pilot_var = sum(i["cost"] for i in variable(0))
startup[1]["cost"] = round(3 * 500 * pilot_var)

ramp = [0, 0, 0, 500, 500, 1000, 1000, 1500, 1500, 2000, 2000, 2500]   # ESTIMATE: billed flats

def spec(name, price, infra, notices_marketing=False):
    return {
        "business": "CommunityOS (%s)" % name, "unit": "flat", "currency": "Rs ",
        "volume_period": "a month", "days_per_month": 1,
        "price": price, "variable": variable(price, notices_marketing),
        "fixed_monthly": infra + common_fixed, "startup": startup,
        "plan_per_day": 2500, "ramp_per_day": ramp,
    }

files = {
    "rs10-planned": spec("Rs 10 per flat, planned AWS setup", 10, planned),
    "rs15-planned": spec("Rs 15 per flat, planned AWS setup", 15, planned),
    "rs20-planned": spec("Rs 20 per flat, planned AWS setup", 20, planned),
    "rs10-lean": spec("Rs 10 per flat, lean pilot AWS setup", 10, lean),
    "rs15-lean": spec("Rs 15 per flat, lean pilot AWS setup", 15, lean),
    "rs20-lean": spec("Rs 20 per flat, lean pilot AWS setup", 20, lean),
    "rs15-planned-notices-marketing": spec("Rs 15 per flat, planned AWS, notices billed as WhatsApp marketing", 15, planned, True),
}
for k, v in files.items():
    json.dump(v, open(os.path.join(OUT, k + ".json"), "w"), indent=1)
summary = {"msgs_per_flat": total_msgs, "wa_utility": WA_UTILITY, "wa_marketing": WA_MARKETING, "sms": SMS,
           "var_excl_collection": round(pilot_var, 3),
           "fixed_planned": sum(i["cost"] for i in planned + common_fixed),
           "fixed_lean": sum(i["cost"] for i in lean + common_fixed),
           "startup": sum(i["cost"] for i in startup)}
print(json.dumps(summary, indent=1))
