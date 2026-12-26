"""Editable scenario assumptions, deterministic USD-cents outputs; no providers."""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT=Path(__file__).resolve().parent
p=json.loads((ROOT/'pricing-inputs.json').read_text())
def cents(value):return int(Decimal(str(value)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
rows=[]
for name,s in p['cases'].items():
    sms=cents(Decimal(str(p['sms_base_usd_per_segment']+p['sms_carrier_reserve_usd_per_segment']))*s['sms_segments']*100)
    email=cents(Decimal(str(p['email_reserve_usd_per_message']))*s['emails']*100)
    support=cents(s['support_hours']*p['labor_hour_cents'])
    onboard=cents(s['onboarding_hours']*p['labor_hour_cents'])
    recurring=sms+email+s['llm_reserve_cents']+s['crm_reserve_cents']+s['hosting_cents']+support
    contribution=p['monthly_fee_cents']-recurring
    rows.append(dict(scenario=name,classification='ASSUMPTIONS NOT QUOTES',sms_segments=s['sms_segments'],
        sms_cost_cents=sms,email_cost_cents=email,llm_reserve_cents=s['llm_reserve_cents'],
        crm_reserve_cents=s['crm_reserve_cents'],hosting_cents=s['hosting_cents'],
        support_hours=s['support_hours'],support_cents=support,onboarding_hours=s['onboarding_hours'],onboarding_cents=onboard,
        core_voice_minutes=0,core_STT_TTS_cents=0,recurring_cost_cents=recurring,pilot_cost_cents=recurring+onboard,
        pilot_fee_cents=p['pilot_fee_cents'],pilot_contribution_cents=p['pilot_fee_cents']-recurring-onboard,
        monthly_fee_cents=p['monthly_fee_cents'],monthly_contribution_cents=contribution,
        contribution_margin_percent=round(100*contribution/p['monthly_fee_cents'],2),
        cac_cents=s['cac_cents'],payback_months=round(s['cac_cents']/contribution,2) if contribution>0 else 'NOT ACHIEVABLE',
        assumed_churn=s['monthly_churn'],simplified_lifetime_months=round(1/s['monthly_churn'],2),
        optional_voice_minutes=s['optional_voice_minutes'],optional_voice_increment_cents=cents(s['optional_voice_minutes']*p['voice_optional_usd_per_minute']*100)))
with (ROOT/'pricing-model.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(rows,indent=2))
