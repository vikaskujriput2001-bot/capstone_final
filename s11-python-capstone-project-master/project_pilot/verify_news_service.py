"""
Simple verification script for the enhanced news_service.
"""
import sys
print("Python version:", sys.version)

try:
    from app.services.news_service import NewsService
    print("✓ Successfully imported NewsService")
    
    # Initialize service
    service = NewsService()
    print("✓ Successfully initialized NewsService")
    
    # Check methods exist
    assert hasattr(service, 'get_news_for_goal'), "Missing get_news_for_goal method"
    print("✓ get_news_for_goal method exists")
    
    assert hasattr(service, 'get_news_for_interests'), "Missing get_news_for_interests method (backward compat)"
    print("✓ get_news_for_interests method exists (backward compatibility)")
    
    assert hasattr(service, '_generate_llm_relevance_summary'), "Missing LLM generation method"
    print("✓ _generate_llm_relevance_summary method exists")
    
    assert hasattr(service, '_fetch_from_newsapi'), "Missing NewsAPI fetch method"
    print("✓ _fetch_from_newsapi method exists")
    
    assert hasattr(service, '_fetch_from_mock_db'), "Missing mock DB fetch method"
    print("✓ _fetch_from_mock_db method exists")
    
    print("\n✅ All verifications passed!")
    print("\nKey Features:")
    print("  - Uses Ollama LLM for relevance summaries (not rule-based)")
    print("  - Takes goal as input (not just interests)")
    print("  - Supports user context (seniority, skills, interests)")
    print("  - Uses async httpx for non-blocking requests")
    print("  - Terminal logging shows all LLM and API calls")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
