# Automation Testing Documentation

## Overview
This document outlines the automated testing processes, scripts, and validation mechanisms used to verify the reliability, scalability, and logical correctness of the ReplyIQ SaaS system.

## 1. Test Suite Architecture
The automated testing strategy avoids relying solely on live external APIs (which are prone to rate limiting and non-deterministic behavior) and instead focuses on deterministic unit and integration boundaries.

**Test Script:** `test_validation.py` (Custom pure-Python test runner designed for zero-dependency execution across environments).

### 2. Testing Phases Executed

#### Phase 1: Import & Initialization Testing
- **Goal:** Ensure all modules, models, and routes load without circular dependencies or missing packages.
- **Action:** Dynamically imported 13 SQLAlchemy models, 7 agent modules, infrastructure utilities, and all FastAPI routers.
- **Result:** Caught missing production dependencies (`celery`, `pgvector`, `prometheus_client`), which were subsequently installed.

#### Phase 2: Database Schema & Multi-Tenancy Validation
- **Goal:** Verify that the database schema supports multi-tenant isolation and semantic search.
- **Action:** Inspected `__table__.columns` for `user_id` foreign keys on all new tables (`EmailThread`, `ReplyHistory`, `ProcessedEmail`, `APIUsage`).
- **Action:** Verified `pgvector` presence in `EmailEmbedding` and `FAQEmbedding`.

#### Phase 3: AI Pipeline Logic Verification
Tested the deterministic functions of the AI pipeline to ensure agents behave correctly prior to LLM calls:
1. **Classifier**: Verified priority scoring (e.g., "URGENT" yields "High").
2. **Context Builder**: Verified `format_thread_for_prompt` properly structures recent messages.
3. **Thread Manager**: Tested intent evolution tracking (e.g., classifying follow-up questions vs. escalations based on phrasing).
4. **Personalization**: Verified cold-start profiles successfully fall back to `INDUSTRY_PRESETS`.
5. **Validator Engine**:
   - Injected PII (SSN, Credit Cards) to ensure validation failure.
   - Injected toxic strings to ensure confidence score reduction.
   - Tested hallucination detection bounds (grounded vs. ungrounded claims).

#### Phase 4: Infrastructure & Routing Validation
- **Goal:** Verify the webhook routing, rate limiter, and queue config.
- **Action:** Checked Celery configurations (`task_acks_late=True`, JSON serialization).
- **Action:** Checked router path registrations (`/webhooks/gmail` and `/metrics`).

## 3. Execution & Auto-Fix Feedback Loop
1. Run `python test_validation.py`.
2. Captured `ModuleNotFoundError` for 4 packages.
3. Triggered Auto-Fix: `pip install prometheus_client celery redis pgvector`.
4. Captured 1 assertion failure: webhooks routes evaluated without prefixes.
5. Triggered Auto-Fix: Updated the test regex to account for FastAPI router prefixes.
6. Run `python test_validation.py` → **36/36 Tests Passed**.

## 4. Continuous Integration Recommendations
For future development, this static and logical validation suite (`test_validation.py`) should be integrated into a GitHub Actions or GitLab CI pipeline:
```yaml
steps:
  - name: Install dependencies
    run: pip install -r backend/requirements.txt
  - name: Run Backend Validation
    run: python backend/test_validation.py
```

## 5. Security & Edge Case Coverage
- The test suite explicitly tests for extremely large inputs (3000+ characters) to ensure the AI `Validator` agent does not crash.
- The system correctly handles completely empty strings during style variation (short/friendly/detailed) transformations.
