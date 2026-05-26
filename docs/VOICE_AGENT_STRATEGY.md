# Voice Agent Strategy: Authentication-First, Domain-Aware Claim Intake

**Date:** 2026-02-24  
**Status:** PLAN — Ready for review before implementation

---

## 1. Problem Statement

The current voice agent has three gaps:

| Gap | Current State | Risk |
|---|---|---|
| **Weak authentication** | Only requires policy number + first/last name (partial match). Phone, SSN, address collected but **not validated**. | Anyone who knows a policy number and guesses a common name can access account info. |
| **Flat claim intake** | One generic `submit_voice_claim` tool inserts a single row with `incident_description` text. No domain-specific fields collected. | Claims arrive as free-text blobs with no structured data for the rules engine — every voice claim would need manual review. |
| **No sub-type routing for Life** | System prompt says "ask about claim type" but doesn't distinguish Medical vs Dental vs Vision vs Life/Death under the "Life & Health" umbrella. | Agent may file a dental claim under "medical" or miss critical life-claim-specific fields (death certificate, beneficiary). |

---

## 2. Design Principles

1. **Auth gate is non-negotiable** — No claim data, status lookups, or policy details before the caller passes identity verification.
2. **Progressive disclosure** — Ask the minimum needed at each stage; don't dump a 20-question checklist on the caller.
3. **Domain-specific completeness** — By end of call, every field the rules engine checks should be either captured or explicitly marked as "caller will upload document".
4. **Fail-safe to human review** — If the caller can't provide required info (e.g., death certificate for life claims), the claim is still submitted but flagged for human review, never auto-approved.
5. **Auditable** — Every field captured is stored in `raw_extract` JSONB with source = `voice_agent` so downstream specialty agents can re-process.

---

## 3. Authentication Hardening

### 3.1 Current Flow (Weak)
```
Policy number → First name → Last name → [optional phone/SSN/address] → verify_caller
```
- Phone, SSN-last4, address are collected but **never validated against DB**
- Partial name match (`"jane" in "jane smith"`) is too loose

### 3.2 Proposed Flow (Strong — 3-factor minimum)

```
┌─────────────────────────────────────────────────────┐
│  1. Greeting (language detection)                   │
│  2. "Before I can help, I need to verify your       │
│      identity. What is your policy number?"          │
│  3. Collect: policy_number                           │
│  4. Collect: full name (first + last)                │
│  5. Collect: date of birth                   ← NEW  │
│  6. Call verify_caller                               │
│     ├─ Match policy_id in DB                         │
│     ├─ Match full name (exact word match)    ← FIX  │
│     ├─ Match date_of_birth                   ← NEW  │
│     └─ If all 3 match → VERIFIED                    │
│  7. Optionally collect phone for SMS later           │
└─────────────────────────────────────────────────────┘
```

### 3.3 Implementation Changes

| Component | Change |
|---|---|
| **`verify_caller` tool schema** | Add `date_of_birth` (required, YYYY-MM-DD). Remove `ssn_last4` and `address` (not in DB, giving false sense of security). Keep `phone_number` as optional (for SMS). |
| **`_verify_caller()` function** | Query `date_of_birth` from `claim_policies`. Validate: `db_dob == provided_dob`. Tighten name match: split `db_name` into words, check both `first_name` and `last_name` are words in the name (not substring — "Jan" should not match "Jane"). |
| **System prompt** | Move verification to step 1 (before even asking what they need). Make DOB mandatory. Cap at 3 attempts, then "please call back with your policy documents." |
| **Rate limiting** | Add a failed-attempt counter to `voice_sessions`. After 3 failures in one session → terminate with a polite message. Prevents brute-force policy number guessing. |

### 3.4 Why Date of Birth?

- It's already stored in `claim_policies.date_of_birth` for all 36 seed policies
- It's something only the real policyholder would know
- It's easy to say over the phone ("March fifteenth, nineteen eighty-five")
- Combined with policy number + full name = 3-factor auth sufficient for a demo/hackathon

---

## 4. Claim Type Routing: Two-Stage Classification

### 4.1 Stage 1 — Top-Level Category

After authentication, ask:

> "What type of claim would you like to file?  
> Is it related to **Life & Health**, **Auto**, or **Property**?"

| Caller says | Maps to |
|---|---|
| Life & Health / Medical / Health / Doctor / Hospital | → Stage 2 (Life & Health sub-classification) |
| Auto / Car / Vehicle / Accident (vehicle) | → `auto` domain |
| Property / Home / House / Fire / Flood / Storm | → `property` domain |

### 4.2 Stage 2 — Life & Health Sub-Classification

> "I can help with several types of health and life claims.  
> Which of these best describes your situation?  
> **Medical** (doctor visit, hospital stay, surgery),  
> **Dental** (dentist, oral surgery),  
> **Vision** (eye exam, glasses, contacts),  
> **Pharmacy** (prescription medication), or  
> **Life / Death claim** (beneficiary claim after a death)?"

| Caller says | Domain |
|---|---|
| Medical / Doctor / Hospital / Surgery | `medical_professional` |
| Dental / Dentist / Teeth / Oral | `dental` |
| Vision / Eye / Glasses / Contacts | `vision_medical` or `vision_benefit` (clarify: *"Was this an eye exam or a purchase of eyewear?"*) |
| Pharmacy / Prescription / Medication / Drug | `pharmacy` |
| Life / Death / Beneficiary / Deceased | `life` |

### 4.3 Policy Validation at Routing

After classification, check `plan_type` on the verified policy:

```python
# Policy POL-MED-001 has plan_type = 'medical'
# If caller wants to file a dental claim, check for a dental policy:
#   → Search claim_policies WHERE member_id = X AND plan_type = 'dental'
#   → If found, use that policy. If not found, inform caller no dental coverage.
```

This prevents filing claims against wrong policy types. The caller's verified `member_id` is used to look up the correct domain-specific policy.

---

## 5. Domain-Specific Question Trees

Each domain has a set of **required** and **optional** fields. The voice agent must collect all required fields conversationally. Below are the question flows derived from the DB schema, rules engine conditions, and specialty agent normalization.

---

### 5.1 Medical Professional (`claims_medical_professional`)

**Required fields** (rules engine will DENY or REVIEW without these):

| # | Question | Field | Rules that fire if missing |
|---|---|---|---|
| 1 | "When did you see the doctor?" | `service_date` | M2 (outside coverage) |
| 2 | "What is the name of the doctor or clinic?" | `provider_name` | — |
| 3 | "Do you know the diagnosis? Any condition name is fine." | `diagnosis_codes` (→ lookup ICD-10) | M3 (invalid/missing) |
| 4 | "What procedure or treatment was done?" | `procedure_codes` (→ lookup CPT) | M4 (not covered) |
| 5 | "How much were you billed?" | `claimed_amount` | M15-M17 (fee schedule, OOP, deductible) |

**Optional / auto-filled:**
- `provider_npi` — not expected from caller, can be looked up or left null
- `provider_in_network` — can be determined from policy's `network_tier`
- `prior_auth_required` / `referral_required` — agent will ask: *"Did your doctor mention needing a referral or prior authorization?"*

**Closing script:**
> "I've filed medical claim [TX-ID] for your visit to [provider] on [date]. The billed amount is $[X]. I'll send you an SMS link to upload your bill or Explanation of Benefits if you have one."

---

### 5.2 Dental (`claims_dental`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "When was your dental appointment?" | `service_date` | — |
| 2 | "What is the name of your dentist?" | `provider_name` | — |
| 3 | "What procedures were done? For example, cleaning, filling, crown, extraction..." | `procedure_codes` (→ CDT) | D2, D7, D8 |
| 4 | "Which teeth were treated? Top or bottom, and which ones?" | `tooth_numbers`, `surfaces` | — |
| 5 | "How much is the total bill?" | `claimed_amount` | D6, D16 |

**Extra check:** If procedure is major work (crown, bridge, implant), ask: *"Did your dentist get pre-authorization from the insurance company first?"* → `prior_auth_obtained`

---

### 5.3 Vision — Medical (`claims_vision_medical`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "When was your eye exam?" | `service_date` | V6 |
| 2 | "Who was your eye doctor?" | `provider_name` | — |
| 3 | "Was this a routine eye exam, or related to a medical condition?" | determines `vision_medical` vs `vision_benefit` | V7 |
| 4 | "What was the diagnosis, if any?" | `diagnosis_codes` | V3 |
| 5 | "How much were you charged?" | `claimed_amount` | V14, V15 |

### 5.4 Vision — Benefit/Retail (`claims_vision_benefit`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "When did you purchase your eyewear?" | `purchase_date` | — |
| 2 | "Where did you buy it? The store or retailer name." | `retailer_name` | VB5 |
| 3 | "What did you buy? Frames, lenses, contacts?" | `item_description`, `item_category` | VB3 |
| 4 | "How much did you spend?" | `claimed_amount` | VB4, VB8 |
| 5 | "Do you have a current prescription?" | `valid_prescription` (bool) | VB12 |

---

### 5.5 Pharmacy (`claims_pharmacy`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "What medication was prescribed?" | `drug_name` | PH2 (formulary) |
| 2 | "When was it filled?" | `fill_date` | PH5 (refill timing) |
| 3 | "Which pharmacy filled it?" | `pharmacy_name` | PH13 (specialty) |
| 4 | "Who prescribed it? The doctor's name." | `prescriber_name` | PH6, PH18 |
| 5 | "How much did you pay?" | `claimed_amount` | PH19 |
| 6 | "How many pills/doses, and how many days supply?" | `quantity`, `days_supply` | PH4, PH12 |

**Extra:** *"Is this a refill of a previous prescription?"* → check `refill_too_soon`

---

### 5.6 Life / Death Claim (`claims_life`)

**Sensitivity note:** This is the most emotionally sensitive domain. The agent MUST lead with empathy.

**Opening:**
> "I'm very sorry for your loss. I'll guide you through filing a life insurance claim as gently as I can. I'll need to ask a few important questions."

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "What was the name of the insured person who passed away?" | `insured_name` | — |
| 2 | "When did they pass away?" | `date_of_death` | L1 (policy active at death) |
| 3 | "What was the cause of death?" | `cause_of_death` | L3 (excluded cause), L6 (suicide) |
| 4 | "Do you have a death certificate?" | `death_certificate` (bool) | L4 (missing = REVIEW) |
| 5 | "What is your name as the beneficiary?" | `beneficiary_name` | L5 (mismatch = REVIEW) |
| 6 | "What is the face value amount of the policy?" | `face_amount` / `claimed_amount` | L15 (exceeds face value) |

**Auto-calculated:** `policy_active_at_death`, `in_contestability` (from policy dates), `cause_excluded` (from rules)

---

### 5.7 Property (`claims_property`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "What is the address of the property?" | `property_address` | PR14 (not at covered address) |
| 2 | "When did the damage or loss occur?" | `loss_date` | PR2, PR7, PR16 |
| 3 | "What type of damage? For example: fire, water, wind, theft, vandalism..." | `loss_type` | PR3, PR4 |
| 4 | "Can you describe what happened?" | `claim_type` / description | — |
| 5 | "What is your estimate of the total damage?" | `claimed_amount` | PR5, PR6 |
| 6 | "Have you already gotten a contractor estimate?" | `contractor_estimate_present` (bool) | PR12 |
| 7 | "Are you currently unable to live in the home?" | `ale_claimed` (additional living expense) | PR13 |

---

### 5.8 Auto (`claims_auto`)

**Required:**

| # | Question | Field | Rules |
|---|---|---|---|
| 1 | "What is the year, make, and model of the vehicle?" | `vehicle_year`, `vehicle_make`, `vehicle_model` | — |
| 2 | "Do you have the VIN number?" | `vin` | — |
| 3 | "Who was driving at the time?" | `driver_name` | AC5 (not listed) |
| 4 | "Do you have their driver's license number?" | `driver_license` | — |
| 5 | "When did the accident or incident happen?" | `loss_date` | AC2, AC10 |
| 6 | "What type of incident? Collision, theft, vandalism, weather damage...?" | `loss_type` | AC4 |
| 7 | "Please describe what happened." | `accident_description` | AC3 |
| 8 | "Was a police report filed?" | `police_report` (bool) | AC6 |
| 9 | "Do you have photos of the damage?" | `damage_photos` (bool) | AC7 |
| 10 | "What is your estimate of the repair cost?" | `claimed_amount` | AC8, AC9 |

**Auto-deny triggers the agent should watch for:**
- If caller mentions DUI → agent must still record it but flag `dui_illegal_activity = true` → AC12 DENY
- If vehicle was used for commercial purposes → `commercial_use = true` → AC13 DENY

---

## 6. Tool Redesign

### 6.1 Replace single `submit_voice_claim` with domain-specific tools

The current single tool can't capture domain-specific fields. Options:

| Option | Pros | Cons |
|---|---|---|
| **A: One tool per domain** (7 tools) | Clean schema per domain, OpenAI gets exact params | 7 tool definitions = longer session config, token overhead |
| **B: One tool + dynamic required fields** | Single tool, fewer tokens | OpenAI can't enforce domain-specific required fields |
| **C: Structured `claim_data` JSON parameter** | One tool, domain-aware | OpenAI may not fill nested JSON correctly in real-time voice |

**Recommendation: Option A** — One tool per domain. The OpenAI Realtime API handles tools well, and having explicit schemas per domain means the model will ask for the right fields. We only need 3 tools for the hackathon focus (Life/Health, Auto, Property) plus the sub-types.

### 6.2 New Tool Inventory

```
AUTHENTICATION:
  verify_caller          — policy_number + full_name + date_of_birth (required)

CLAIM INTAKE (domain-specific):
  submit_medical_claim   — service_date, provider_name, diagnosis, procedure, amount
  submit_dental_claim    — service_date, provider_name, procedures, teeth, amount
  submit_vision_claim    — service_date, provider_name, type (exam/purchase), amount
  submit_pharmacy_claim  — drug_name, fill_date, pharmacy, prescriber, quantity, amount
  submit_life_claim      — insured_name, date_of_death, cause, death_cert, beneficiary, face_amount
  submit_property_claim  — address, loss_date, loss_type, description, amount, contractor_estimate
  submit_auto_claim      — vehicle (year/make/model/VIN), driver, loss_date, loss_type,
                           description, police_report, damage_photos, amount

EXISTING (keep):
  check_claim_status     — unchanged
  get_policy_details     — unchanged
  send_document_upload_link — unchanged

NEW:
  lookup_member_policies — Given verified member_id, return all policies for the member
                           (so we can find the right policy for the claim domain)
```

### 6.3 Domain-Specific Insert Logic

Each `submit_*_claim` function maps directly to the correct Postgres table and inserts all domain-specific columns (not just `raw_extract`). This means the claim can go straight through the rules engine without needing document extraction.

---

## 7. System Prompt Redesign

### 7.1 Structure

```
ROLE:
  You are an AI Insurance Claims phone agent for FSI Hackathon.

LANGUAGE SUPPORT:
  (unchanged — English, Hindi, Tamil, Spanish, French)

CONVERSATION FLOW:
  Phase 1 — AUTHENTICATE (mandatory, no exceptions)
    • Collect policy number, full name, date of birth
    • Call verify_caller
    • Max 3 attempts, then end call politely
    • On success, announce: "Verified. How can I help?"

  Phase 2 — INTENT
    • "Are you calling to file a new claim, check a claim status, or ask about your policy?"

  Phase 3a — NEW CLAIM ROUTING
    • "Is this related to Life & Health, Auto, or Property?"
    • If Life & Health → "Is it Medical, Dental, Vision, Pharmacy, or a Life/Death claim?"
    • If Vision → "Was this an eye exam or a purchase of eyewear?"
    • Call lookup_member_policies to find the right policy for the domain
    • If no policy found for that domain → "I don't see [domain] coverage on your account.
      Would you like me to check another type?"

  Phase 3b — DOMAIN-SPECIFIC INTAKE
    • Follow the question tree for the selected domain (see Section 5)
    • Collect all required fields conversationally
    • Confirm details back to caller before submitting
    • Call the domain-specific submit tool
    • Offer SMS document upload link

  Phase 3c — CLAIM STATUS (unchanged flow)
  Phase 3d — POLICY QUESTIONS (unchanged flow)

  Phase 4 — WRAP-UP
    • Summarize: claim ID, what was filed, expected next steps
    • "Your claim [TX-ID] has been submitted. You'll receive an SMS
      with a link to upload supporting documents. Our team will
      review within 3-5 business days."
    • "Is there anything else I can help with?"

DOMAIN-SPECIFIC RULES:
  (embedded per-domain checklists — see Section 5 above)

SAFETY RULES:
  • NEVER proceed without verification
  • NEVER reveal full SSN, DOB, or other PII back to caller
  • For life claims, always lead with empathy
  • If DUI or illegal activity is mentioned, still file the claim
    but inform caller it may affect coverage
  • Always offer document upload for supporting evidence
  • If unsure of claim type, ask clarifying questions — never guess
```

---

## 8. Implementation Plan

### Phase 1: Authentication Hardening (voice/main.py)
- [ ] Update `verify_caller` tool schema: add `date_of_birth` (required), remove `ssn_last4`, `address`
- [ ] Update `_verify_caller()`: validate DOB against DB, tighten name matching (word-boundary match)
- [ ] Add failed-attempt counter to session state (max 3)
- [ ] Update system prompt with auth-first flow

### Phase 2: Claim Routing & Policy Lookup
- [ ] Add `lookup_member_policies` tool: query `claim_policies WHERE member_id = $1` → return list of policies with plan_type, coverage_status
- [ ] Update system prompt with two-stage classification (top-level → sub-type)
- [ ] Add policy-domain validation: check the right policy exists before intake

### Phase 3: Domain-Specific Intake Tools
- [ ] Create `submit_medical_claim` tool + `_submit_medical_claim()` handler
- [ ] Create `submit_dental_claim` tool + handler
- [ ] Create `submit_vision_claim` tool + handler (handles both vision_medical and vision_benefit)
- [ ] Create `submit_pharmacy_claim` tool + handler
- [ ] Create `submit_life_claim` tool + handler
- [ ] Create `submit_property_claim` tool + handler
- [ ] Create `submit_auto_claim` tool + handler
- [ ] Remove old generic `submit_voice_claim`

### Phase 4: Insert Logic per Domain
- [ ] Each submit handler inserts into the correct domain table with full column coverage
- [ ] Store `source: voice_agent` in `raw_extract` for audit trail
- [ ] Generate `VOICE-{uuid}` transaction IDs (keep existing pattern)

### Phase 5: Testing & Validation
- [ ] Test auth: verify DOB mismatch blocks access
- [ ] Test auth: verify 3-attempt lockout
- [ ] Test routing: "I need to file a dental claim" → dental intake flow
- [ ] Test routing: member with no auto policy → graceful "no coverage" message
- [ ] Test each domain: file a complete claim with all required fields
- [ ] Test edge cases: DUI mention in auto claim, death claim empathy flow
- [ ] Deploy to Container App: `azd deploy voice-agent --no-prompt`

---

## 9. Data Completeness Matrix

This table shows what the rules engine checks vs. what the voice agent can realistically collect:

### Auto Claims (23 rules)
| Field | Voice Collectible? | If Not, Fallback |
|---|---|---|
| coverage_status | Auto (from policy lookup) | — |
| loss_date | Yes ✓ | — |
| accident_description | Yes ✓ | — |
| loss_type_covered | Yes ✓ (ask type) | — |
| driver_listed | Partial (name, check against policy) | Flag for review |
| police_report | Yes ✓ (bool question) | — |
| damage_photos | Yes ✓ (bool question) | SMS upload link |
| dui_illegal_activity | Yes ✓ (listen for keywords) | — |
| commercial_use | Yes ✓ (ask purpose of trip) | — |
| claimed_amount | Yes ✓ | — |
| is_duplicate | Auto (check DB) | — |
| timely_filing_met | Auto (compare loss_date vs filing rules) | — |

### Life Claims (20 rules)
| Field | Voice Collectible? | If Not, Fallback |
|---|---|---|
| policy_active_at_death | Auto (policy lookup by date) | — |
| in_contestability | Auto (calculate from policy dates) | — |
| cause_excluded | Partial (capture cause, rules evaluate) | — |
| death_certificate | Yes ✓ (bool — "do you have it?") | SMS upload |
| beneficiary_match | Partial (capture name, match in DB) | — |
| suicide_exclusion | Agent listens for cause | — |
| claimed_amount / face_amount | Yes ✓ | — |

### Property Claims (20 rules)
| Field | Voice Collectible? | If Not, Fallback |
|---|---|---|
| property_address | Yes ✓ | — |
| loss_date | Yes ✓ | — |
| loss_type | Yes ✓ | — |
| claimed_amount | Yes ✓ | — |
| documentation_complete | Partial (ask, SMS upload) | Flag for review |
| contractor_estimate | Yes ✓ (bool) | SMS upload |
| fraud_indicators | Auto (rules engine) | — |
| property_address_match | Auto (compare to policy) | — |

### Medical Professional (24 rules)
| Field | Voice Collectible? | If Not, Fallback |
|---|---|---|
| service_date | Yes ✓ | — |
| diagnosis_codes | Partial (capture description, map later) | Flag for review |
| procedure_codes | Partial (capture description, map later) | Flag for review |
| provider_in_network | Auto (from policy network_tier) | — |
| provider_license_valid | Not from caller | Default true, verify async |
| medical_necessity | Not from caller | Default true |
| claimed_amount | Yes ✓ | — |
| prior_auth_required | Yes ✓ (ask caller) | — |

---

## 10. Risk Mitigations

| Risk | Mitigation |
|---|---|
| Caller can't remember policy number | Agent says: "Your policy number is on your insurance card, usually starting with P-O-L." If still stuck, offer to look up by member name + DOB (future enhancement — requires searching by name, not implemented in v1). |
| Caller provides wrong claim type | After collecting details, cross-reference with policy `plan_type`. If mismatch, suggest correct type. |
| Voice transcription errors on medical terms | Store both the transcript AND the structured fields. Flag low-confidence medical terms for human review. |
| Caller mentions multiple claims | Handle one at a time. After completing the first, ask "Would you like to file another claim?" |
| Emotional caller (life claim) | Prompt explicitly instructs empathy-first. Allow pauses. Don't rush through the checklist. |
| Abuse / fraud attempts | Auth-first blocks unauthenticated fishing. Failed-attempt limit prevents enumeration. DUI/fraud keywords are captured honestly. |

---

## 11. Summary

| Dimension | Before | After |
|---|---|---|
| Authentication | 2-factor (policy + name), no DOB check | 3-factor (policy + name + DOB), word-boundary name match, 3-attempt lockout |
| Claim types supported | 7 generic (all identical intake) | 7 domain-specific (Medical, Dental, Vision, Pharmacy, Life, Property, Auto) with tailored question trees |
| Life sub-routing | None | Medical → Dental → Vision → Pharmacy → Life/Death |
| Fields captured | `incident_description` (free text) only | Full domain-specific fields per DB schema |
| Rules engine integration | Voice claims can't be adjudicated | Voice claims insert all fields needed for rules evaluation |
| Claim submission | Single generic INSERT | Domain-specific INSERT into correct table with all columns |
| Abuse prevention | None | Auth-first, DOB validation, attempt limiting |
