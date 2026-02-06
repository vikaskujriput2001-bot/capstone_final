"""
Role Service: compute mock demand scores, starter topics, and full topic lists
Provides a simple heuristic-based role information response for the frontend
and ties into the NewsService to return related articles.
"""
import asyncio
import logging
from typing import List, Dict, Any
from app.services.news_service import NewsService

logger = logging.getLogger(__name__)


class RoleService:
    """Mock RoleService that returns demand scores and topic lists for roles."""

    def __init__(self, news_service: NewsService = None):
        self.news_service = news_service or NewsService()

        # Very small mock taxonomy and simple job counts to simulate demand
        self.role_taxonomy = {
            "backend engineer": {
                "topics": ["APIs", "Databases", "System Design", "Caching", "Security", "Kubernetes"],
                "job_count": 12000,
                "trend": 0.8
            },
            "machine learning engineer": {
                "topics": ["Machine Learning", "Deep Learning", "Model Deployment", "Feature Engineering", "MLOps"],
                "job_count": 8500,
                "trend": 0.9
            },
            "data scientist": {
                "topics": ["Data Cleaning", "Statistics", "Feature Engineering", "Visualization", "ML"],
                "job_count": 9000,
                "trend": 0.7
            },
            "ai engineer": {
                "topics": ["Prompt Engineering", "LLMs", "Evaluation", "Fine-tuning", "Embeddings"],
                "job_count": 7200,
                "trend": 0.95
            },
            "product manager": {
                "topics": ["Roadmapping", "Stakeholder Management", "Metrics", "User Research"],
                "job_count": 6000,
                "trend": 0.6
            }
        }

    async def get_role_info(self, role_name: str) -> Dict[str, Any]:
        """Return demand metrics, starter topics and related news for a role.

        Args:
            role_name: human role string (case-insensitive)

        Returns:
            dict with demand_score (0-100), demand_level, starter_topics, full_topic_list, related_news
        """
        try:
            key = role_name.strip().lower()

            # Simple matching: exact or substring match
            taxonomy_entry = None
            if key in self.role_taxonomy:
                taxonomy_entry = self.role_taxonomy[key]
            else:
                for k in self.role_taxonomy.keys():
                    if k in key or key in k:
                        taxonomy_entry = self.role_taxonomy[k]
                        break

            if taxonomy_entry is None:
                # Default fallback
                taxonomy_entry = {
                    "topics": ["Foundations", "Research", "Domain Knowledge"],
                    "job_count": 1500,
                    "trend": 0.5
                }

            job_count = taxonomy_entry.get("job_count", 1000)
            trend = taxonomy_entry.get("trend", 0.5)
            topics = taxonomy_entry.get("topics", [])

            # Heuristic demand score: normalize job_count and combine with trend
            # job_count scaled against an expected ceiling (e.g., 15000)
            ceiling = 15000.0
            count_score = min(1.0, job_count / ceiling)
            demand_score = int(min(100, round((0.7 * count_score + 0.3 * trend) * 100)))

            if demand_score >= 75:
                demand_level = "High"
            elif demand_score >= 45:
                demand_level = "Medium"
            else:
                demand_level = "Low"

            # Starter topics: first 3 prioritized topics
            starter_topics = topics[:3]

            # Get related news via NewsService (by top topics - using goal-based approach)
            related_news = []
            try:
                if self.news_service:
                    goal = f"Master {role_name} role by learning: {', '.join(topics[:3])}"
                    related_news = await self.news_service.get_news_for_goal(goal, {"interests": topics[:3]})
            except Exception as e:
                logger.warning(f"Failed to fetch related news for role {role_name}: {e}")

            return {
                "demand_score": demand_score,
                "demand_level": demand_level,
                "starter_topics": starter_topics,
                "full_topic_list": topics,
                "related_news": related_news
            }

        except Exception as e:
            logger.error(f"RoleService.get_role_info error: {e}")
            return {
                "demand_score": 50,
                "demand_level": "Medium",
                "starter_topics": [],
                "full_topic_list": [],
                "related_news": []
            }
