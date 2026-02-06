"""
News Service for fetching and summarizing news relevant to user goals.
Uses Ollama LLM to generate personalized relevance summaries based on user goals.
"""
import asyncio
import logging
import httpx
from typing import List, Optional
from app.core.config import settings
from app.models.goal_schema import NewsItem
from app.models.user_schema import UserRole

logger = logging.getLogger(__name__)


class NewsService:
    """Service for fetching personalized news and bulletins using LLM."""
    
    def __init__(self):
        """Initialize the news service with Ollama configuration."""
        self.ollama_base_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL
        self.api_key = settings.NEWS_API_KEY
        self.use_real_api = bool(self.api_key)
        
        print(f"\n[*] NewsService Initialized")
        print(f"   Ollama URL: {self.ollama_base_url}")
        print(f"   Ollama Model: {self.ollama_model}")
        print(f"   NewsAPI Available: {self.use_real_api}\n")
        
        # Mock news data for demonstration
        self.mock_news_database = {
            "AI": [
                {
                    "headline": "Gemini 1.5 Pro Achieves New Reasoning Milestone",
                    "source": "Google AI Blog",
                    "url": "https://blog.google/technology/ai/gemini-1.5-pro/",
                    "category": "AI"
                },
                {
                    "headline": "OpenAI Releases GPT-5 with Multi-Modal Capabilities",
                    "source": "OpenAI",
                    "url": "https://openai.com/gpt-5/",
                    "category": "AI"
                },
                {
                    "headline": "Researchers Develop New Efficient AI Training Methods",
                    "source": "ArXiv",
                    "url": "https://arxiv.org/",
                    "category": "AI"
                }
            ],
            "Backend Development": [
                {
                    "headline": "FastAPI 0.105 Released with Performance Improvements",
                    "source": "FastAPI Docs",
                    "url": "https://fastapi.tiangolo.com/",
                    "category": "Backend Development"
                },
                {
                    "headline": "Rust for Backend Services: Production-Ready Guide",
                    "source": "Dev.to",
                    "url": "https://dev.to/",
                    "category": "Backend Development"
                },
                {
                    "headline": "Kubernetes 1.30 Brings Native AI Workload Support",
                    "source": "Kubernetes Blog",
                    "url": "https://kubernetes.io/",
                    "category": "Backend Development"
                }
            ],
            "Machine Learning": [
                {
                    "headline": "Transfer Learning Advances in 2026",
                    "source": "Medium",
                    "url": "https://medium.com/",
                    "category": "Machine Learning"
                },
                {
                    "headline": "AutoML Tools for Every Engineer",
                    "source": "Google Cloud",
                    "url": "https://cloud.google.com/",
                    "category": "Machine Learning"
                },
                {
                    "headline": "Fine-Tuning LLMs with Limited Data",
                    "source": "Papers with Code",
                    "url": "https://paperswithcode.com/",
                    "category": "Machine Learning"
                }
            ],
            "Finance": [
                {
                    "headline": "AI in Financial Forecasting: New Approaches",
                    "source": "FinTech News",
                    "url": "https://fintechnews.io/",
                    "category": "Finance"
                },
                {
                    "headline": "Algorithmic Trading Gets Smarter",
                    "source": "Bloomberg",
                    "url": "https://www.bloomberg.com/",
                    "category": "Finance"
                },
                {
                    "headline": "Blockchain in Enterprise Finance",
                    "source": "Crypto News",
                    "url": "https://cryptonews.com/",
                    "category": "Finance"
                }
            ],
            "Data Science": [
                {
                    "headline": "Data Privacy Regulations Impact 2026 Analytics",
                    "source": "Data Skeptic",
                    "url": "https://dataskeptic.com/",
                    "category": "Data Science"
                },
                {
                    "headline": "New Tools for Real-Time Data Pipelines",
                    "source": "Toward Data Science",
                    "url": "https://towardsdatascience.com/",
                    "category": "Data Science"
                },
                {
                    "headline": "Ethics in ML: Best Practices",
                    "source": "MIT CSAIL",
                    "url": "https://csail.mit.edu/",
                    "category": "Data Science"
                }
            ]
        }
    
    async def get_news_for_goal(self, user_goal: str, user_context: Optional[dict] = None) -> List[NewsItem]:
        """
        Fetch and summarize news items relevant to user's goal using LLM.
        
        Args:
            user_goal: User's career goal or objective
            user_context: Optional dict with user info (seniority, skills, interests)
            
        Returns:
            List of NewsItem objects with LLM-generated relevance summaries
        """
        try:
            print(f"\n📰 NewsService.get_news_for_goal() called")
            print(f"   Goal: {user_goal}")
            if user_context:
                print(f"   Context: {user_context}")
            
            # Fetch articles from available source
            articles = await self._fetch_articles(user_goal)
            
            if not articles:
                logger.warning(f"No articles found for goal: {user_goal}")
                return []
            
            # Generate LLM-based relevance summaries for each article
            news_items = []
            for article in articles:
                relevance_summary = await self._generate_llm_relevance_summary(
                    user_goal=user_goal,
                    headline=article.get("headline", ""),
                    article_context=user_context
                )
                
                news_item = NewsItem(
                    headline=article.get("headline", ""),
                    source=article.get("source", "Unknown"),
                    url=article.get("url", ""),
                    relevance_summary=relevance_summary,
                    category=article.get("category", "General")
                )
                news_items.append(news_item)
            
            logger.info(f"Generated {len(news_items)} news items for goal: {user_goal}")
            return news_items
            
        except Exception as e:
            logger.error(f"Error in get_news_for_goal: {e}")
            print(f"   ❌ Error: {str(e)}")
            return []
    
    async def get_news_for_interests(self, user_interests: List[str]) -> List[NewsItem]:
        """
        DEPRECATED: Use get_news_for_goal() instead.
        Fetch news items for backward compatibility.
        
        Args:
            user_interests: List of user's career interests/categories
            
        Returns:
            List of NewsItem objects
        """
        logger.warning("get_news_for_interests() is deprecated. Use get_news_for_goal() instead.")
        # Combine interests into a goal statement
        goal = f"Develop expertise in: {', '.join(user_interests)}"
        return await self.get_news_for_goal(goal, {"interests": user_interests})
    
    async def _fetch_articles(self, user_goal: str, limit: int = 3) -> List[dict]:
        """
        Fetch articles from available source (NewsAPI or mock).
        
        Args:
            user_goal: User's goal to search for
            limit: Maximum articles to return
            
        Returns:
            List of article dictionaries
        """
        try:
            if self.use_real_api:
                articles = await self._fetch_from_newsapi(user_goal, limit)
                if articles:
                    return articles
                logger.warning("NewsAPI returned no articles, falling back to mock data")
            
            return await self._fetch_from_mock_db(user_goal, limit)
            
        except Exception as e:
            logger.error(f"Error fetching articles: {e}")
            return await self._fetch_from_mock_db(user_goal, limit)
    
    async def _fetch_from_newsapi(self, user_goal: str, limit: int = 3) -> List[dict]:
        """
        Fetch articles from real NewsAPI.org.
        Uses async httpx for non-blocking requests.
        
        Args:
            user_goal: Goal to search for
            limit: Max articles
            
        Returns:
            List of article dicts
        """
        try:
            print(f"\n🌐 NewsAPI Call (Real)")
            print(f"   Searching for: '{user_goal}'")
            
            async with httpx.AsyncClient(timeout=10) as client:
                url = "https://newsapi.org/v2/everything"
                params = {
                    "q": user_goal,
                    "sortBy": "publishedAt",
                    "language": "en",
                    "apiKey": self.api_key,
                    "pageSize": limit
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    articles = response.json().get("articles", [])
                    print(f"   ✅ Found {len(articles)} articles")
                    return [
                        {
                            "headline": article.get("title", ""),
                            "source": article.get("source", {}).get("name", "Unknown"),
                            "url": article.get("url", ""),
                            "published_date": article.get("publishedAt", ""),
                            "category": user_goal
                        }
                        for article in articles
                    ]
                else:
                    logger.error(f"NewsAPI error: {response.status_code}")
                    print(f"   ❌ API Error: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"NewsAPI fetch error: {e}")
            print(f"   ❌ Error: {str(e)}")
            return []
    
    async def _fetch_from_mock_db(self, user_goal: str, limit: int = 3) -> List[dict]:
        """
        Fetch articles from mock database based on goal keywords.
        
        Args:
            user_goal: User's goal to match against categories
            limit: Max articles
            
        Returns:
            List of article dicts
        """
        print(f"\n📚 Mock Database (Local)")
        print(f"   Searching for: '{user_goal}'")
        
        articles = []
        goal_lower = user_goal.lower()
        
        # Try to match goal to categories
        for category, category_articles in self.mock_news_database.items():
            if category.lower() in goal_lower or any(word in goal_lower for word in category.lower().split()):
                articles.extend([{**article, "category": category} for article in category_articles])
        
        # If no specific match, include all articles
        if not articles:
            for category, category_articles in self.mock_news_database.items():
                articles.extend([{**article, "category": category} for article in category_articles])
        
        articles = articles[:limit]
        print(f"   ✅ Found {len(articles)} articles")
        return articles
    
    async def _generate_llm_relevance_summary(
        self, 
        user_goal: str, 
        headline: str,
        article_context: Optional[dict] = None
    ) -> str:
        """
        Generate LLM-based relevance summary using Ollama.
        
        Args:
            user_goal: User's career goal
            headline: News article headline
            article_context: Optional user context (seniority, skills, etc.)
            
        Returns:
            LLM-generated relevance summary
        """
        try:
            print(f"\n🤖 Ollama LLM Call (News Relevance)")
            print(f"   Model: {self.ollama_model}")
            print(f"   Goal: {user_goal}")
            print(f"   Headline: {headline[:60]}...")
            
            # Build context string
            context_str = ""
            if article_context:
                if "seniority" in article_context:
                    context_str += f"User seniority level: {article_context['seniority']}. "
                if "interests" in article_context:
                    context_str += f"User interests: {', '.join(article_context['interests'])}. "
                if "skills" in article_context:
                    context_str += f"User skills: {', '.join(article_context['skills'])}. "
            
            # Construct the prompt for Ollama
            prompt = f"""Given the user's career goal and a news headline, explain in 1-2 sentences why this news is relevant to achieving that goal.

User's Career Goal: {user_goal}
{context_str}
News Headline: {headline}

Generate a concise, personalized relevance summary (under 150 characters):"""
            
            # Call Ollama via HTTP
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{self.ollama_base_url}/api/generate",
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    summary = result.get("response", "").strip()
                    print(f"   ✅ LLM Generated Summary: {summary[:80]}...")
                    return summary if summary else self._fallback_summary(user_goal, headline)
                else:
                    logger.error(f"Ollama error: {response.status_code}")
                    print(f"   ❌ Ollama Error: {response.status_code}")
                    return self._fallback_summary(user_goal, headline)
                    
        except Exception as e:
            logger.error(f"LLM relevance generation error: {e}")
            print(f"   ❌ LLM Error: {str(e)}")
            return self._fallback_summary(user_goal, headline)
    
    def _fallback_summary(self, user_goal: str, headline: str) -> str:
        """
        Fallback summary when LLM fails.
        
        Args:
            user_goal: User's goal
            headline: Article headline
            
        Returns:
            Basic relevance summary
        """
        return f"This article about '{headline[:40]}...' relates to your goal of {user_goal}."
