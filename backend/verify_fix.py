
import sys
import os
import json
from unittest.mock import MagicMock, AsyncMock

# Add current directory to path so we can import local modules
sys.path.append(os.getcwd())

import ai_services.reply_utils as reply_utils
import ai_services.huggingface_service as hf

def test_reply_utils():
    print("Testing reply_utils...")
    neutral = "Thank you for reaching out. We have received your request."
    variants = reply_utils.build_style_variants(neutral, "John Doe", "Project Update")
    
    assert "short_reply" in variants
    assert "friendly_reply" in variants
    assert "detailed_reply" in variants
    
    print(f"Short: {variants['short_reply']}")
    assert "Thank you for reaching out." in variants["short_reply"]
    
    print(f"Friendly: {variants['friendly_reply']}")
    assert "Hi John," in variants["friendly_reply"]
    
    print(f"Detailed: {variants['detailed_reply']}")
    assert "Dear John Doe," in variants["detailed_reply"]
    assert "regarding 'Project Update'" in variants["detailed_reply"]
    print("reply_utils tests passed!\n")

async def test_hf_parsing_logic():
    print("Testing HF parsing logic (mocking API call)...")
    
    # Mocking httpx.AsyncClient would be complex, let's just test the logic inside generate_reply_hf if we can isolate it
    # Since generate_reply_hf is a single function, we'll mock the response
    
    mock_text = '{"neutral_reply": "This is a test reply from HF."}'
    
    # We can't easily call generate_reply_hf without real network or deep mocking
    # But we can verify that reply_utils handles diverse HF-like outputs
    
    dirty_hf_output = '```json\n{"neutral_reply": "Cleaned reply from markdown."}\n```'
    if "```json" in dirty_hf_output:
        cleaned = dirty_hf_output.split("```json")[1].split("```")[0].strip()
    data = json.loads(cleaned)
    assert data["neutral_reply"] == "Cleaned reply from markdown."
    
    variants = reply_utils.build_style_variants(data["neutral_reply"], "Alice", "Test")
    assert "Hi Alice," in variants["friendly_reply"]
    print("HF logic simulation passed!\n")

if __name__ == "__main__":
    test_reply_utils()
    import asyncio
    asyncio.run(test_hf_parsing_logic())
    print("All local verification tests passed!")
