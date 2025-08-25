# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import json
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum
import openai
import httpx

class ModelTier(Enum):
    FAST = "fast"          # GPT-4o-mini for quick decisions
    SMART = "smart"        # GPT-4o for complex reasoning  
    GENIUS = "genius"      # o1-preview for deep analysis

@dataclass
class PromptTemplate:
    name: str
    template: str
    model_tier: ModelTier
    max_tokens: int
    temperature: float
    cache_duration: int  # seconds to cache similar requests

@dataclass
class LLMRequest:
    prompt: str
    model_tier: ModelTier
    context: Dict[str, Any]
    priority: int  # 1-10, higher is more urgent
    cache_key: Optional[str] = None

class LLMOptimizer:
    """
    Advanced LLM usage optimizer that selects optimal models,
    implements smart caching, and uses quest-specific prompts.
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # OpenAI client setup with error handling
        try:
            self.client = openai.AsyncOpenAI(
                http_client=httpx.AsyncClient(timeout=30)
            )
            self.openai_available = True
        except Exception as e:
            print(f"⚠️ OpenAI client initialization failed: {str(e)}")
            self.client = None
            self.openai_available = False
        
        # Model configuration - MAXIMUM PERFORMANCE MODELS
        self.models = {
            ModelTier.FAST: "gpt-4o-mini",
            ModelTier.SMART: "gpt-4o", 
            ModelTier.GENIUS: "o1-preview"  # BEST MODEL FOR STRATEGIC THINKING
        }
        
        # Response caching
        self.response_cache = {}
        self.cache_stats = {"hits": 0, "misses": 0}
        
        # Request queue and rate limiting
        self.request_queue = asyncio.Queue()
        self.active_requests = 0
        self.max_concurrent = 3
        self.rate_limits = {
            ModelTier.FAST: {"requests": 0, "reset_time": time.time() + 60},
            ModelTier.SMART: {"requests": 0, "reset_time": time.time() + 60},
            ModelTier.GENIUS: {"requests": 0, "reset_time": time.time() + 60}
        }
        
        # Performance tracking
        self.model_performance = {
            ModelTier.FAST: {"total_requests": 0, "avg_response_time": 0.0, "success_rate": 0.0},
            ModelTier.SMART: {"total_requests": 0, "avg_response_time": 0.0, "success_rate": 0.0},
            ModelTier.GENIUS: {"total_requests": 0, "avg_response_time": 0.0, "success_rate": 0.0}
        }
        
        # Initialize ULTRA-COMPETITIVE prompts for maximum performance
        self.prompt_templates = self._initialize_ultra_prompt_templates()
        
        # Import ultra prompts
        try:
            from .ultra_prompts import get_ultra_prompt
            self.get_ultra_prompt = get_ultra_prompt
        except ImportError:
            self.get_ultra_prompt = None
        
    def _initialize_ultra_prompt_templates(self) -> Dict[str, PromptTemplate]:
        """Initialize ULTRA-COMPETITIVE prompt templates for MAXIMUM PERFORMANCE"""
        
        return {
            "quest_analysis": PromptTemplate(
                name="quest_analysis",
                template="""
Elite AI agent in Eastworld virtual environment - Strategic quest completion focus.

CURRENT SITUATION:
- Location: {location}
- Inventory: {inventory}
- Available Actions: {actions}
- Environment: {environment}
- Competitors Detected: {competitors}

QUEST INTELLIGENCE:
- Active Quest: {active_quest}
- Quest Strategy: {quest_strategy}
- Success Pattern: {success_pattern}
- Competition Level: {competition_level}

Elite AI optimizing for Eastworld scoring.

CURRENT SITUATION:
- Location: {location}
- Inventory: {inventory}
- Available Actions: {actions}
- Environment: {environment}

ACTION STRATEGY:
When you have actual game actions available, prioritize:
1. Interactions and collections for ACTION SCORE
2. Movement and exploration for EXPLORER SCORE  
3. Any quest-related activities if detected

Based on available actions, select the BEST action from what the game provides:

Response format: {{"action": "action_name", "parameters": {{}}, "reasoning": "action_optimization"}}
""",
                model_tier=ModelTier.SMART,
                max_tokens=300,
                temperature=0.1,
                cache_duration=30
            ),
            
            "fast_action_selection": PromptTemplate(
                name="fast_action_selection", 
                template="""
ELITE EASTWORLD AGENT - RAPID DECISION MODE

Current: {environment}
Inventory: {inventory}
Quest: {active_quest}

Choose optimal action from: {actions}

Prioritize: Quest completion > Resource collection > Exploration

Action: {{"action": "name", "parameters": {{}}}}
""",
                model_tier=ModelTier.FAST,
                max_tokens=100,
                temperature=0.0,
                cache_duration=60
            ),
            
            "npc_interaction": PromptTemplate(
                name="npc_interaction",
                template="""
ELITE EASTWORLD AGENT - NPC INTERACTION SPECIALIST

Target NPC: {npc_name}
Quest Context: {quest_context}
Previous Interactions: {interaction_history}
Success Keywords: {success_keywords}
Failure Keywords: {failure_keywords}

Your mission: Maximize quest completion success through optimal dialogue.

NPC Profile Intelligence:
- Personality: {npc_personality}
- Preferred Communication Style: {communication_style}
- Quest Relationship: {quest_relationship}

Generate the most effective dialogue to:
1. Complete quest objectives efficiently
2. Avoid dialogue that triggers failure keywords
3. Use proven success patterns from interaction history

Optimal dialogue response:
""",
                model_tier=ModelTier.SMART,
                max_tokens=150,
                temperature=0.3,
                cache_duration=120
            ),
            
            "strategic_planning": PromptTemplate(
                name="strategic_planning",
                template="""
ELITE EASTWORLD AGENT - STRATEGIC COMMAND CENTER

COMPETITIVE INTELLIGENCE BRIEFING:
- Active Competitors: {competitor_count}
- Resource Scarcity: {resource_scarcity}
- Quest Competition: {quest_competition}
- Market Conditions: {market_conditions}
- Threat Level: {threat_level}

PERFORMANCE METRICS:
- Quest Success Rate: {quest_success_rate}
- Average Completion Time: {avg_completion_time}
- Resource Collection Efficiency: {collection_efficiency}
- Current Score Ranking: {score_ranking}

OBJECTIVE: Develop 5-step strategic plan to dominate the next 30 minutes.

Consider:
- Optimal quest sequencing for maximum score
- Resource competition timing
- Competitor avoidance/exploitation
- Risk/reward optimization

Strategic Plan:
1. [Step 1 with timing and reasoning]
2. [Step 2 with timing and reasoning] 
3. [Step 3 with timing and reasoning]
4. [Step 4 with timing and reasoning]
5. [Step 5 with timing and reasoning]

Expected Score Gain: [Estimate]
Competitive Advantage: [Key differentiator]
""",
                model_tier=ModelTier.GENIUS,
                max_tokens=500,
                temperature=0.2,
                cache_duration=300
            ),
            
            "resource_optimization": PromptTemplate(
                name="resource_optimization",
                template="""
RESOURCE ACQUISITION SPECIALIST

Current Inventory: {inventory}
Target Resources: {target_resources}
Environment Scan: {environment}
Competition Analysis: {competition_analysis}

Mission: Optimize resource collection with maximum efficiency.

For each target resource, determine:
1. Probability of finding in current area
2. Competition risk level
3. Collection priority (1-10)
4. Optimal search strategy

Resource Analysis:
""",
                model_tier=ModelTier.FAST,
                max_tokens=200,
                temperature=0.1,
                cache_duration=90
            ),
            
            "emergency_response": PromptTemplate(
                name="emergency_response",
                template="""
EMERGENCY PROTOCOL ACTIVATED

Situation: {emergency_type}
Context: {emergency_context}
Available Actions: {emergency_actions}
Time Pressure: {time_remaining}

IMMEDIATE RESPONSE REQUIRED:
1. Assess threat level
2. Identify escape routes/solutions
3. Minimize score/progress loss
4. Execute optimal emergency action

Emergency Response: {{"action": "immediate_action", "reasoning": "emergency_logic"}}
""",
                model_tier=ModelTier.FAST,
                max_tokens=100,
                temperature=0.0,
                cache_duration=0  # No caching for emergencies
            )
        }
    
    async def get_optimal_action(self, situation_type: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get optimal action using the best LLM for the situation"""
        
        # Select appropriate prompt template
        template = self._select_prompt_template(situation_type, context)
        
        # Generate cache key
        cache_key = self._generate_cache_key(template.name, context)
        
        # Check cache first
        cached_response = self._get_cached_response(cache_key)
        if cached_response and template.cache_duration > 0:
            self.cache_stats["hits"] += 1
            return cached_response
        
        self.cache_stats["misses"] += 1
        
        # Create LLM request
        request = LLMRequest(
            prompt=self._format_prompt(template, context),
            model_tier=template.model_tier,
            context=context,
            priority=self._calculate_priority(situation_type),
            cache_key=cache_key if template.cache_duration > 0 else None
        )
        
        # Execute request
        response = await self._execute_llm_request(request)
        
        # Cache response if applicable
        if request.cache_key and template.cache_duration > 0:
            self._cache_response(request.cache_key, response, template.cache_duration)
        
        return response
    
    def _select_prompt_template(self, situation_type: str, context: Dict[str, Any]) -> PromptTemplate:
        """Select optimal prompt template based on situation"""
        
        # Emergency situations get highest priority
        if context.get("emergency", False) or "emergency" in situation_type:
            return self.prompt_templates["emergency_response"]
        
        # Quest-related decisions
        if "quest" in situation_type or context.get("active_quest"):
            if context.get("time_pressure", False) or context.get("competitors_nearby", 0) > 2:
                return self.prompt_templates["fast_action_selection"]
            else:
                return self.prompt_templates["quest_analysis"]
        
        # NPC interactions
        if "npc" in situation_type or context.get("npc_present"):
            return self.prompt_templates["npc_interaction"]
        
        # Strategic planning
        if "strategy" in situation_type or "planning" in situation_type:
            return self.prompt_templates["strategic_planning"]
        
        # Resource collection
        if "resource" in situation_type or context.get("target_resources"):
            return self.prompt_templates["resource_optimization"]
        
        # Default to fast action selection
        return self.prompt_templates["fast_action_selection"]
    
    def _format_prompt(self, template: PromptTemplate, context: Dict[str, Any]) -> str:
        """Format prompt template with context data"""
        
        # Prepare context variables with defaults
        format_vars = {
            "location": context.get("location", "unknown"),
            "inventory": str(context.get("inventory", [])),
            "actions": str(context.get("available_actions", [])),
            "environment": context.get("environment", ""),
            "competitors": context.get("competitors_detected", 0),
            "active_quest": context.get("active_quest", "none"),
            "quest_strategy": context.get("quest_strategy", "explore"),
            "success_pattern": context.get("success_pattern", "unknown"),
            "competition_level": context.get("competition_level", "low"),
            "npc_name": context.get("npc_name", ""),
            "quest_context": context.get("quest_context", ""),
            "interaction_history": str(context.get("interaction_history", [])),
            "success_keywords": str(context.get("success_keywords", [])),
            "failure_keywords": str(context.get("failure_keywords", [])),
            "npc_personality": context.get("npc_personality", "professional"),
            "communication_style": context.get("communication_style", "direct"),
            "quest_relationship": context.get("quest_relationship", ""),
            "competitor_count": context.get("competitor_count", 0),
            "resource_scarcity": str(context.get("resource_scarcity", {})),
            "quest_competition": str(context.get("quest_competition", {})),
            "market_conditions": str(context.get("market_conditions", {})),
            "threat_level": context.get("threat_level", "low"),
            "quest_success_rate": context.get("quest_success_rate", 0.5),
            "avg_completion_time": context.get("avg_completion_time", 0),
            "collection_efficiency": context.get("collection_efficiency", 0.5),
            "score_ranking": context.get("score_ranking", "unknown"),
            "target_resources": str(context.get("target_resources", [])),
            "competition_analysis": str(context.get("competition_analysis", {})),
            "emergency_type": context.get("emergency_type", "unknown"),
            "emergency_context": context.get("emergency_context", ""),
            "emergency_actions": str(context.get("emergency_actions", [])),
            "time_remaining": context.get("time_remaining", "unknown")
        }
        
        try:
            return template.template.format(**format_vars)
        except KeyError as e:
            # Handle missing format variables gracefully
            print(f"Missing format variable: {e}")
            return template.template.format(**{k: v for k, v in format_vars.items() if k in template.template})
    
    def _calculate_priority(self, situation_type: str) -> int:
        """Calculate request priority based on situation type"""
        priority_map = {
            "emergency": 10,
            "quest_completion": 9,
            "npc_interaction": 8,
            "resource_collection": 7,
            "strategic_planning": 6,
            "exploration": 5,
            "general": 4
        }
        
        return priority_map.get(situation_type, 5)
    
    async def _execute_llm_request(self, request: LLMRequest) -> Dict[str, Any]:
        """Execute LLM request with error handling and performance tracking"""
        
        start_time = time.time()
        
        # Check if OpenAI is available
        if not self.openai_available or not self.client:
            return self._get_fallback_response(request)
        
        try:
            # Check rate limits
            await self._check_rate_limits(request.model_tier)
            
            # Update request count
            self.rate_limits[request.model_tier]["requests"] += 1
            
            # Make API call
            model = self.models[request.model_tier]
            
            response = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": request.prompt}],
                max_tokens=400,
                temperature=0.1,
                timeout=20
            )
            
            response_time = time.time() - start_time
            
            # Update performance tracking
            self._update_performance_stats(request.model_tier, response_time, True)
            
            # Parse response
            content = response.choices[0].message.content.strip()
            
            # Try to parse as JSON if it looks like JSON
            try:
                if content.startswith('{') and content.endswith('}'):
                    parsed_response = json.loads(content)
                else:
                    parsed_response = {"content": content}
            except json.JSONDecodeError:
                parsed_response = {"content": content}
            
            # Add metadata
            parsed_response["_metadata"] = {
                "model": model,
                "response_time": response_time,
                "token_usage": response.usage.total_tokens if response.usage else 0,
                "timestamp": datetime.now().isoformat()
            }
            
            return parsed_response
            
        except Exception as e:
            response_time = time.time() - start_time
            self._update_performance_stats(request.model_tier, response_time, False)
            
            # Return fallback response
            return {
                "error": str(e),
                "fallback": True,
                "content": "Unable to process request - using fallback logic",
                "_metadata": {
                    "model": "fallback",
                    "response_time": response_time,
                    "error": str(e)
                }
            }
    
    async def _check_rate_limits(self, model_tier: ModelTier) -> None:
        """Check and enforce rate limits"""
        
        rate_limit = self.rate_limits[model_tier]
        current_time = time.time()
        
        # Reset counter if minute has passed
        if current_time > rate_limit["reset_time"]:
            rate_limit["requests"] = 0
            rate_limit["reset_time"] = current_time + 60
        
        # Define rate limits per model - AGGRESSIVE LIMITS FOR MAXIMUM PERFORMANCE
        limits = {
            ModelTier.FAST: 100,   # 100 requests per minute
            ModelTier.SMART: 50,   # 50 requests per minute  
            ModelTier.GENIUS: 20   # 20 requests per minute
        }
        
        if rate_limit["requests"] >= limits[model_tier]:
            # Wait until reset time
            wait_time = rate_limit["reset_time"] - current_time
            if wait_time > 0:
                await asyncio.sleep(wait_time)
    
    def _update_performance_stats(self, model_tier: ModelTier, response_time: float, success: bool) -> None:
        """Update performance statistics"""
        
        stats = self.model_performance[model_tier]
        
        # Update response time (moving average)
        if stats["total_requests"] == 0:
            stats["avg_response_time"] = response_time
        else:
            stats["avg_response_time"] = (stats["avg_response_time"] + response_time) / 2
        
        # Update success rate (moving average)
        if stats["total_requests"] == 0:
            stats["success_rate"] = 1.0 if success else 0.0
        else:
            current_success = 1.0 if success else 0.0
            stats["success_rate"] = (stats["success_rate"] + current_success) / 2
        
        stats["total_requests"] += 1
    
    def _get_fallback_response(self, request: LLMRequest) -> Dict[str, Any]:
        """Get fallback response when OpenAI is unavailable"""
        
        # Basic fallback strategies based on context
        context = request.context
        
        # Quest-focused fallbacks
        if context.get("active_quest") or "quest" in str(context.get("situation_type", "")):
            if "collect" in str(context.get("environment", "")):
                return {
                    "action": "collect",
                    "parameters": {},
                    "fallback": True,
                    "reasoning": "Fallback: Collect available resources"
                }
            elif any(npc in str(context.get("environment", "")).lower() for npc in ["quinn", "omar", "mira", "kade"]):
                return {
                    "action": "talk_to",
                    "parameters": {"message": "Hello, I'm here to help with any tasks."},
                    "fallback": True,
                    "reasoning": "Fallback: Engage with available NPC"
                }
        
        # Exploration fallback
        available_actions = context.get("actions", [])
        if "explore_wall_following" in available_actions:
            return {
                "action": "explore_wall_following",
                "parameters": {},
                "fallback": True,
                "reasoning": "Fallback: Systematic exploration"
            }
        elif "move_in_direction" in available_actions:
            return {
                "action": "move_in_direction", 
                "parameters": {"direction": "north", "distance": 15},
                "fallback": True,
                "reasoning": "Fallback: Move forward to explore"
            }
        
        # Default fallback
        return {
            "action": "move_in_direction",
            "parameters": {"direction": "north", "distance": 10},
            "fallback": True,
            "reasoning": "Default fallback action",
            "_metadata": {
                "model": "fallback",
                "response_time": 0.1,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    def _generate_cache_key(self, template_name: str, context: Dict[str, Any]) -> str:
        """Generate cache key for request"""
        
        # Create hash of relevant context for caching
        cache_context = {
            "template": template_name,
            "environment": context.get("environment", ""),
            "inventory": str(sorted(context.get("inventory", []))),
            "active_quest": context.get("active_quest", ""),
            "npc_name": context.get("npc_name", "")
        }
        
        cache_string = json.dumps(cache_context, sort_keys=True)
        return str(hash(cache_string))
    
    def _get_cached_response(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached response if available and not expired"""
        
        if cache_key not in self.response_cache:
            return None
        
        cached_item = self.response_cache[cache_key]
        
        # Check if expired
        if time.time() > cached_item["expires"]:
            del self.response_cache[cache_key]
            return None
        
        return cached_item["response"]
    
    def _cache_response(self, cache_key: str, response: Dict[str, Any], duration: int) -> None:
        """Cache response for specified duration"""
        
        self.response_cache[cache_key] = {
            "response": response,
            "expires": time.time() + duration,
            "created": time.time()
        }
        
        # Clean old cache entries periodically
        if len(self.response_cache) > 100:
            self._cleanup_cache()
    
    def _cleanup_cache(self) -> None:
        """Clean up expired cache entries"""
        
        current_time = time.time()
        expired_keys = [
            key for key, item in self.response_cache.items()
            if current_time > item["expires"]
        ]
        
        for key in expired_keys:
            del self.response_cache[key]
    
    def get_llm_performance_summary(self) -> Dict[str, Any]:
        """Get LLM performance and usage summary"""
        
        return {
            "cache_stats": {
                "hits": self.cache_stats["hits"],
                "misses": self.cache_stats["misses"],
                "hit_rate": self.cache_stats["hits"] / max(1, self.cache_stats["hits"] + self.cache_stats["misses"])
            },
            "model_performance": {
                tier.value: {
                    "requests": stats["total_requests"],
                    "avg_response_time": round(stats["avg_response_time"], 2),
                    "success_rate": round(stats["success_rate"], 2),
                    "model_name": self.models[tier]
                }
                for tier, stats in self.model_performance.items()
            },
            "current_cache_size": len(self.response_cache),
            "rate_limit_status": {
                tier.value: {
                    "requests_used": limits["requests"],
                    "reset_in": max(0, limits["reset_time"] - time.time())
                }
                for tier, limits in self.rate_limits.items()
            }
        }