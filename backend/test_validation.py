"""
ReplyIQ Comprehensive Validation Suite
Tests all modules without requiring external services (Redis, external APIs).
Validates: imports, models, logic, agents, router, validators, rate limiter, etc.
"""
import sys
import os
import traceback

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PASSED = 0
FAILED = 0
ISSUES = []

def test(name, fn):
    global PASSED, FAILED
    try:
        result = fn()
        if result is not False:
            PASSED += 1
            print(f"  [PASS] {name}")
            return True
        else:
            FAILED += 1
            ISSUES.append(f"FAIL: {name} - returned False")
            print(f"  [FAIL] {name} - returned False")
            return False
    except Exception as e:
        FAILED += 1
        tb = traceback.format_exc()
        ISSUES.append(f"FAIL: {name} - {e}\n{tb}")
        print(f"  [FAIL] {name} - {e}")
        return False


# ═══════════════════════════════════════════════════════════════════
# SECTION 1: IMPORT VALIDATION
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("SECTION 1: IMPORT VALIDATION")
print("="*70)

def test_import_models():
    from models.user import User
    from models.email import Email
    from models.email_account import EmailAccount
    from models.knowledge_base import KnowledgeBase, FAQ
    from models.auto_reply_rule import AutoReplyRule
    from models.priority_keyword import PriorityKeyword
    from models.email_thread import EmailThread
    from models.reply_history import ReplyHistory
    from models.processed_email import ProcessedEmail
    from models.api_usage import APIUsage
    return True

def test_import_agents():
    from agents.classifier import classify_email, detect_priority, classify_and_prioritize
    from agents.summarizer import summarize_email
    from agents.context_builder import build_context, format_thread_for_prompt
    from agents.reply_generator import generate_reply
    from agents.validator import validate_reply
    from agents.thread_manager import get_thread_context, detect_intent_evolution
    from agents.personalization import get_user_profile, TONE_PRESETS, INDUSTRY_PRESETS
    return True

def test_import_infrastructure():
    from monitoring.logger import get_logger, JSONFormatter
    from monitoring.metrics import emails_processed_total, ai_calls_total
    from utils.rate_limiter import check_budget, record_usage, get_usage_summary
    from ai_services.reply_utils import build_style_variants, make_short, make_friendly, make_detailed
    return True

def test_import_routes():
    from routes.auth_routes import router as auth_router
    from routes.email_routes import router as email_router
    from routes.integration_routes import router as integration_router
    from routes.knowledge_routes import router as knowledge_router
    from routes.system_routes import router as system_router
    from routes.user_routes import router as user_router
    from routes.webhook_routes import router as webhook_router
    return True

def test_import_ai_router():
    from ai_router import route_email
    return True

def test_import_embedding_service():
    from embeddings.embedding_service import generate_embedding, semantic_search, cosine_similarity
    return True

def test_import_celery():
    from celery_app import celery
    return True

test("Import all models (13 tables)", test_import_models)
test("Import all agents (7 modules)", test_import_agents)
test("Import infrastructure (logger, metrics, rate_limiter, reply_utils)", test_import_infrastructure)
test("Import all routes (7 routers)", test_import_routes)
test("Import AI router", test_import_ai_router)
test("Import embedding service", test_import_embedding_service)
test("Import Celery app", test_import_celery)


# ═══════════════════════════════════════════════════════════════════
# SECTION 2: MODEL VALIDATION
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("SECTION 2: MODEL SCHEMA VALIDATION")
print("="*70)

def test_user_model_columns():
    from models.user import User
    expected = ['id', 'name', 'email', 'password_hash', 'gemini_api_key_enc',
                'huggingface_api_key_enc', 'gemini_quota_exceeded',
                'gemini_key_updated_at', 'hf_key_updated_at', 'created_at',
                'industry', 'default_tone_preset', 'daily_gemini_limit', 'daily_hf_limit']
    actual = [c.name for c in User.__table__.columns]
    missing = [e for e in expected if e not in actual]
    if missing:
        raise Exception(f"Missing columns: {missing}")
    return True

def test_email_model_columns():
    from models.email import Email
    expected = ['id', 'user_id', 'account_id', 'message_id', 'thread_id',
                'rfc_message_id', 'sender', 'sender_name', 'recipient',
                'subject', 'body', 'snippet', 'ai_summary', 'ai_category',
                'ai_priority', 'ai_service', 'draft_reply', 'draft_status',
                'is_read', 'received_at', 'created_at']
    actual = [c.name for c in Email.__table__.columns]
    missing = [e for e in expected if e not in actual]
    if missing:
        raise Exception(f"Missing columns: {missing}")
    return True

def test_knowledge_base_extensions():
    from models.knowledge_base import KnowledgeBase
    actual = [c.name for c in KnowledgeBase.__table__.columns]
    for col in ['writing_examples', 'industry', 'intent_keywords']:
        if col not in actual:
            raise Exception(f"Missing extended column: {col}")
    return True

def test_new_models_schema():
    from models.email_thread import EmailThread
    from models.reply_history import ReplyHistory
    from models.processed_email import ProcessedEmail
    from models.api_usage import APIUsage
    
    # EmailThread
    et_cols = [c.name for c in EmailThread.__table__.columns]
    for c in ['thread_id', 'user_id', 'last_context_summary', 'message_count']:
        assert c in et_cols, f"EmailThread missing column: {c}"
    
    # ReplyHistory
    rh_cols = [c.name for c in ReplyHistory.__table__.columns]
    for c in ['email_id', 'user_id', 'selected_style', 'original_draft', 'final_text', 'was_edited']:
        assert c in rh_cols, f"ReplyHistory missing column: {c}"
    
    # ProcessedEmail
    pe_cols = [c.name for c in ProcessedEmail.__table__.columns]
    for c in ['provider_email_id', 'user_id', 'processed_at']:
        assert c in pe_cols, f"ProcessedEmail missing column: {c}"
    
    # APIUsage
    au_cols = [c.name for c in APIUsage.__table__.columns]
    for c in ['user_id', 'service', 'tokens_used', 'call_count', 'date']:
        assert c in au_cols, f"APIUsage missing column: {c}"
    
    return True

def test_embedding_models():
    from models.email_embedding import EmailEmbedding
    from models.faq_embedding import FAQEmbedding
    ee_cols = [c.name for c in EmailEmbedding.__table__.columns]
    fe_cols = [c.name for c in FAQEmbedding.__table__.columns]
    assert 'embedding' in ee_cols, "EmailEmbedding missing 'embedding'"
    assert 'embedding' in fe_cols, "FAQEmbedding missing 'embedding'"
    assert 'email_id' in ee_cols, "EmailEmbedding missing 'email_id'"
    assert 'faq_id' in fe_cols, "FAQEmbedding missing 'faq_id'"
    return True

test("User model columns (SaaS extensions)", test_user_model_columns)
test("Email model columns", test_email_model_columns)
test("KnowledgeBase extension columns", test_knowledge_base_extensions)
test("New models schema (thread, history, processed, usage)", test_new_models_schema)
test("Embedding models (pgvector)", test_embedding_models)


# ═══════════════════════════════════════════════════════════════════
# SECTION 3: AGENT LOGIC VALIDATION
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("SECTION 3: AGENT LOGIC VALIDATION")
print("="*70)

def test_classifier_returns_valid_categories():
    from agents.classifier import CATEGORIES, classify_and_prioritize
    result = classify_and_prioritize("Meeting tomorrow", "Let's schedule a call about the project.")
    assert result["category"] in CATEGORIES, f"Invalid category: {result['category']}"
    assert result["priority"] in ["High", "Medium", "Low"], f"Invalid priority: {result['priority']}"
    return True

def test_classifier_priority_detection():
    from agents.classifier import detect_priority
    p = detect_priority("URGENT: Server Down!", "Everything is broken, need fix ASAP immediately.")
    assert p in ["High", "Medium", "Low"], f"Invalid priority: {p}"
    return True

def test_validator_clean_text():
    from agents.validator import validate_reply
    result = validate_reply("Thank you for reaching out. I have reviewed your request and will respond shortly.", {})
    assert "confidence" in result
    assert "issues" in result
    assert "passed" in result
    assert result["confidence"] >= 0.5, f"Clean text should pass with confidence >= 0.5, got {result['confidence']}"
    assert result["passed"] == True, "Clean text should pass validation"
    return True

def test_validator_toxic_text():
    from agents.validator import validate_reply
    result = validate_reply("You are so stupid and pathetic, shut up you idiot!", {})
    assert result["confidence"] < 1.0, "Toxic text should reduce confidence"
    assert len(result["issues"]) > 0, "Toxic text should have issues"
    return True

def test_validator_pii_detection():
    from agents.validator import validate_reply
    result = validate_reply("Your SSN is 123-45-6789 and card is 4111-2222-3333-4444.", {})
    assert len(result["issues"]) > 0, "PII should be detected"
    assert result["passed"] == False, "PII should fail validation"
    return True

def test_validator_empty_text():
    from agents.validator import validate_reply
    result = validate_reply("", {})
    assert result["confidence"] == 0.0, "Empty text should have 0 confidence"
    assert result["passed"] == False, "Empty text should fail"
    return True

def test_reply_utils_style_variants():
    from ai_services.reply_utils import build_style_variants
    neutral = "Thank you for reaching out.\n\nI will review your request and get back to you soon."
    variants = build_style_variants(neutral, "John Smith", "Project Update")
    assert "short_reply" in variants
    assert "friendly_reply" in variants
    assert "detailed_reply" in variants
    assert len(variants["short_reply"]) > 0, "Short reply shouldn't be empty"
    assert len(variants["friendly_reply"]) > 0, "Friendly reply shouldn't be empty"
    assert len(variants["detailed_reply"]) > 0, "Detailed reply shouldn't be empty"
    assert "Dear" in variants["detailed_reply"], "Detailed reply should have 'Dear'"
    return True

def test_format_thread_for_prompt():
    from agents.context_builder import format_thread_for_prompt
    history = [
        {"sender": "Alice", "body_preview": "Can you update the status?", "draft_reply": "Sure, done."},
        {"sender": "Bob", "body_preview": "Thanks Alice", "draft_reply": ""},
    ]
    result = format_thread_for_prompt(history)
    assert "Alice" in result
    assert "Bob" in result
    assert "CONVERSATION THREAD" in result
    return True

def test_format_thread_empty():
    from agents.context_builder import format_thread_for_prompt
    assert format_thread_for_prompt([]) == ""
    return True

def test_thread_manager_intent_detection():
    from agents.thread_manager import detect_intent_evolution
    assert detect_intent_evolution([]) == "new_conversation"
    assert detect_intent_evolution([{"subject": "Hi"}]) == "new_conversation"
    
    msgs = [
        {"subject": "Hi", "body_preview": "Hello"},
        {"subject": "Re: Hi", "body_preview": "I have another question additionally"}
    ]
    assert detect_intent_evolution(msgs) == "follow_up_with_new_topics"
    
    msgs2 = [
        {"subject": "Hi", "body_preview": "Hello"},
        {"subject": "Re: Hi", "body_preview": "Still waiting, this is urgent please escalate to manager"}
    ]
    assert detect_intent_evolution(msgs2) == "escalation"
    return True

def test_personalization_presets():
    from agents.personalization import TONE_PRESETS, INDUSTRY_PRESETS
    assert "professional" in TONE_PRESETS
    assert "friendly" in TONE_PRESETS
    assert "concise" in TONE_PRESETS
    assert "technical" in TONE_PRESETS
    assert "tech" in INDUSTRY_PRESETS
    assert "healthcare" in INDUSTRY_PRESETS
    assert "ecommerce" in INDUSTRY_PRESETS
    assert "default" in INDUSTRY_PRESETS
    return True

def test_personalization_cold_start():
    from agents.personalization import _cold_start_profile
    profile = _cold_start_profile("tech")
    assert profile["is_cold_start"] == True
    assert profile["tone_preset"] == "professional"
    assert profile["industry"] == "tech"
    assert "response_style" in profile
    return True

def test_monitoring_logger():
    from monitoring.logger import get_logger
    log = get_logger("test_module")
    log.info("Test message", extra={"user_id": 1, "email_id": "test123"})
    return True

def test_monitoring_metrics():
    from monitoring.metrics import emails_processed_total, ai_calls_total, ai_call_latency_seconds
    emails_processed_total.labels(user_id="test", path="test").inc()
    ai_calls_total.labels(service="test", status="success").inc()
    ai_call_latency_seconds.labels(service="test").observe(0.5)
    return True

def test_celery_config():
    from celery_app import celery
    assert celery.conf.task_serializer == "json"
    assert celery.conf.task_acks_late == True
    assert celery.conf.worker_prefetch_multiplier == 1
    assert "queue_worker.tasks" in celery.conf.include
    return True

def test_webhook_route_exists():
    from routes.webhook_routes import router
    paths = [r.path for r in router.routes]
    path_strs = [str(p) for p in paths]
    assert any("/gmail" in p for p in path_strs), f"Gmail webhook route not found. Routes: {path_strs}"
    assert any("/zoho" in p for p in path_strs), f"Zoho webhook route not found. Routes: {path_strs}"
    return True

def test_metrics_route_exists():
    from monitoring.metrics import router
    paths = [r.path for r in router.routes]
    assert "/metrics" in paths, f"Metrics route not found. Routes: {paths}"
    return True

def test_hallucination_checker():
    from agents.validator import _check_hallucination
    # Grounded text (trigger words in context)
    score1 = _check_hallucination(
        "I can confirm the delivery date.",
        {"knowledge_context": "We confirm delivery within 5 days"}
    )
    # Ungrounded text (trigger words NOT in context)
    score2 = _check_hallucination(
        "I guarantee a full refund and free delivery.",
        {"knowledge_context": "We sell widgets"}
    )
    assert score2 > score1, f"Ungrounded should score higher. grounded={score1}, ungrounded={score2}"
    return True

def test_pii_patterns():
    from agents.validator import _check_pii
    found = _check_pii("My SSN is 123-45-6789 and card 4111-2222-3333-4444")
    assert "ssn" in found, "Should detect SSN"
    assert "credit_card" in found, "Should detect credit card"
    return True

def test_ai_router_constants():
    from ai_router import SKIP_DRAFT_CATEGORIES, LARGE_EMAIL_THRESHOLD, GENERIC_DOMAINS
    assert "Newsletter" in SKIP_DRAFT_CATEGORIES
    assert "Promotion" in SKIP_DRAFT_CATEGORIES
    assert "Notification" in SKIP_DRAFT_CATEGORIES
    assert LARGE_EMAIL_THRESHOLD == 4000
    assert "gmail.com" in GENERIC_DOMAINS
    return True

test("Classifier returns valid categories", test_classifier_returns_valid_categories)
test("Classifier priority detection", test_classifier_priority_detection)
test("Validator: clean text passes", test_validator_clean_text)
test("Validator: toxic text detected", test_validator_toxic_text)
test("Validator: PII detection", test_validator_pii_detection)
test("Validator: empty text rejected", test_validator_empty_text)
test("Reply utils: style variants", test_reply_utils_style_variants)
test("Context builder: format_thread_for_prompt", test_format_thread_for_prompt)
test("Context builder: empty thread", test_format_thread_empty)
test("Thread manager: intent evolution", test_thread_manager_intent_detection)
test("Personalization: tone/industry presets", test_personalization_presets)
test("Personalization: cold start profile", test_personalization_cold_start)
test("Monitoring: structured logger", test_monitoring_logger)
test("Monitoring: Prometheus metrics", test_monitoring_metrics)
test("Celery: configuration", test_celery_config)
test("Webhook: routes exist", test_webhook_route_exists)
test("Metrics: route exists", test_metrics_route_exists)
test("Validator: hallucination checker", test_hallucination_checker)
test("Validator: PII patterns", test_pii_patterns)
test("AI Router: constants", test_ai_router_constants)


# ═══════════════════════════════════════════════════════════════════
# SECTION 4: EDGE CASE & SECURITY TESTING
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("SECTION 4: EDGE CASES & SECURITY")
print("="*70)

def test_validator_long_text():
    from agents.validator import validate_reply
    long_text = "A" * 3000
    result = validate_reply(long_text, {})
    assert result["confidence"] < 1.0, "Excessively long text should reduce confidence"
    return True

def test_reply_utils_empty_input():
    from ai_services.reply_utils import make_short, make_friendly, make_detailed
    assert make_short("") == ""
    result_f = make_friendly("", "John")
    assert isinstance(result_f, str)
    result_d = make_detailed("", "John", "Test")
    assert isinstance(result_d, str)
    return True

def test_user_multitenancy_fk():
    """Verify all new models have user_id foreign key for tenant isolation."""
    from models.email_thread import EmailThread
    from models.reply_history import ReplyHistory
    from models.processed_email import ProcessedEmail
    from models.api_usage import APIUsage
    
    for Model in [EmailThread, ReplyHistory, ProcessedEmail, APIUsage]:
        cols = {c.name: c for c in Model.__table__.columns}
        assert 'user_id' in cols, f"{Model.__tablename__} missing user_id"
        fks = list(cols['user_id'].foreign_keys)
        assert len(fks) > 0, f"{Model.__tablename__}.user_id has no foreign key"
    return True

def test_classifier_special_chars():
    from agents.classifier import classify_email
    result = classify_email("", "")
    assert isinstance(result, str)
    result2 = classify_email("🎯 URGENT 📧", "Special chars: <script>alert()</script>")
    assert isinstance(result2, str)
    return True

test("Validator: excessively long text", test_validator_long_text)
test("Reply utils: empty input handling", test_reply_utils_empty_input)
test("Multi-tenant isolation: user_id FK on all new models", test_user_multitenancy_fk)
test("Classifier: special characters handling", test_classifier_special_chars)


# ═══════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print(f"FINAL RESULTS: {PASSED} PASSED, {FAILED} FAILED")
print("="*70)

if ISSUES:
    print("\nFAILED TESTS:")
    for i, issue in enumerate(ISSUES, 1):
        print(f"\n--- Issue {i} ---")
        print(issue)

# Write results to file for parsing
with open("test_results.txt", "w") as f:
    f.write(f"PASSED={PASSED}\n")
    f.write(f"FAILED={FAILED}\n")
    for issue in ISSUES:
        f.write(f"ISSUE: {issue}\n---\n")
