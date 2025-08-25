# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import json
import time
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from enum import Enum
import hashlib

@dataclass
class CompetitorProfile:
    agent_id: str
    last_seen: datetime
    behavior_patterns: List[str]
    quest_preferences: List[str]
    movement_patterns: List[str]
    success_indicators: List[str]
    resource_competition: Dict[str, float]  # resource -> competition_intensity
    interaction_style: str  # aggressive, cooperative, neutral
    estimated_skill_level: float  # 0.0 to 1.0

@dataclass
class MarketCondition:
    timestamp: datetime
    resource_scarcity: Dict[str, float]  # resource -> scarcity (0=abundant, 1=scarce)
    quest_competition: Dict[str, int]  # quest -> number_of_competitors
    optimal_timing: Dict[str, str]  # quest -> best_time_to_attempt
    congestion_areas: List[str]  # locations with high agent density

class CompetitorTracker:
    """
    Advanced competitive intelligence system that tracks other miners,
    analyzes market conditions, and optimizes timing strategies.
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # Competitor tracking
        self.competitors = {}  # agent_id -> CompetitorProfile
        self.interaction_history = defaultdict(list)
        self.behavior_patterns = defaultdict(list)
        
        # Market intelligence
        self.resource_market = defaultdict(lambda: {"supply": 0, "demand": 0, "last_update": 0})
        self.quest_market = defaultdict(lambda: {"active_competitors": 0, "completion_rate": 0.0})
        self.timing_intelligence = defaultdict(list)
        
        # Strategic analysis
        self.market_trends = deque(maxlen=100)
        self.competitive_advantages = {}
        self.threat_assessments = {}
        
        # Performance benchmarks
        self.performance_baselines = {
            "quest_completion_time": {},
            "resource_collection_efficiency": {},
            "npc_interaction_success": {}
        }
        
    def analyze_competitive_environment(self, observation) -> Dict[str, Any]:
        """Analyze current competitive environment and provide strategic insights"""
        
        # Extract competitive intelligence from observation
        competitive_indicators = self._extract_competitive_indicators(observation)
        
        # Update competitor profiles
        self._update_competitor_tracking(competitive_indicators)
        
        # Analyze market conditions
        market_analysis = self._analyze_market_conditions(observation)
        
        # Generate strategic recommendations
        strategic_recommendations = self._generate_strategic_recommendations(
            competitive_indicators, market_analysis
        )
        
        # Update threat assessment
        threat_level = self._assess_threat_level(competitive_indicators)
        
        return {
            "competitors_detected": len(competitive_indicators.get("competitors", [])),
            "market_conditions": market_analysis,
            "strategic_recommendations": strategic_recommendations,
            "threat_level": threat_level,
            "optimal_actions": self._recommend_optimal_actions(market_analysis, threat_level)
        }
    
    def _extract_competitive_indicators(self, observation) -> Dict[str, Any]:
        """Extract competitive intelligence from observation data"""
        indicators = {
            "competitors": [],
            "resource_competition": {},
            "quest_activity": {},
            "interaction_patterns": []
        }
        
        if not observation.perception:
            return indicators
            
        perception_text = observation.perception.environment + " " + observation.perception.objects
        
        # Detect other agents/miners
        agent_patterns = [
            r"agent\s+(\w+)",
            r"miner\s+(\w+)",
            r"player\s+(\w+)",
            r"competitor\s+(\w+)"
        ]
        
        for pattern in agent_patterns:
            matches = re.findall(pattern, perception_text.lower())
            for match in matches:
                competitor_id = f"agent_{match}"
                if competitor_id not in [comp["id"] for comp in indicators["competitors"]]:
                    indicators["competitors"].append({
                        "id": competitor_id,
                        "detected_at": datetime.now().isoformat(),
                        "context": perception_text[:200]  # Context snippet
                    })
        
        # Detect resource competition
        resource_keywords = ["gear", "component", "plant", "battery", "fragment", "key"]
        competition_keywords = ["busy", "occupied", "taken", "collected", "missing", "depleted"]
        
        for resource in resource_keywords:
            if resource in perception_text.lower():
                competition_score = 0.0
                for comp_keyword in competition_keywords:
                    if comp_keyword in perception_text.lower():
                        competition_score += 0.3
                        
                # Check for multiple agent indicators near resource
                agent_indicators = ["agent", "miner", "player", "competitor"]
                for indicator in agent_indicators:
                    if indicator in perception_text.lower():
                        competition_score += 0.2
                        
                indicators["resource_competition"][resource] = min(1.0, competition_score)
        
        # Analyze interaction patterns from action logs
        if observation.action_log:
            for log_entry in observation.action_log:
                if any(keyword in log_entry.lower() for keyword in ["talk", "interact", "speak"]):
                    indicators["interaction_patterns"].append({
                        "type": "npc_interaction",
                        "content": log_entry,
                        "timestamp": datetime.now().isoformat()
                    })
        
        return indicators
    
    def _update_competitor_tracking(self, competitive_indicators: Dict[str, Any]) -> None:
        """Update competitor profiles with new intelligence"""
        
        current_time = datetime.now()
        
        for competitor_data in competitive_indicators.get("competitors", []):
            competitor_id = competitor_data["id"]
            context = competitor_data.get("context", "")
            
            if competitor_id not in self.competitors:
                # Create new competitor profile
                self.competitors[competitor_id] = CompetitorProfile(
                    agent_id=competitor_id,
                    last_seen=current_time,
                    behavior_patterns=[],
                    quest_preferences=[],
                    movement_patterns=[],
                    success_indicators=[],
                    resource_competition={},
                    interaction_style="neutral",
                    estimated_skill_level=0.5
                )
            
            competitor = self.competitors[competitor_id]
            competitor.last_seen = current_time
            
            # Analyze behavior patterns from context
            behavior_indicators = self._analyze_competitor_behavior(context)
            for behavior in behavior_indicators:
                if behavior not in competitor.behavior_patterns:
                    competitor.behavior_patterns.append(behavior)
                    if len(competitor.behavior_patterns) > 10:
                        competitor.behavior_patterns = competitor.behavior_patterns[-10:]
            
            # Update resource competition data
            for resource, competition_score in competitive_indicators.get("resource_competition", {}).items():
                if resource in competitor.resource_competition:
                    # Moving average
                    competitor.resource_competition[resource] = (
                        competitor.resource_competition[resource] * 0.7 + competition_score * 0.3
                    )
                else:
                    competitor.resource_competition[resource] = competition_score
    
    def _analyze_competitor_behavior(self, context: str) -> List[str]:
        """Analyze competitor behavior from context"""
        behaviors = []
        context_lower = context.lower()
        
        # Movement behavior patterns
        if any(word in context_lower for word in ["moving", "exploring", "searching"]):
            behaviors.append("active_exploration")
        if any(word in context_lower for word in ["collecting", "gathering", "taking"]):
            behaviors.append("resource_collection")
        if any(word in context_lower for word in ["talking", "interacting", "speaking"]):
            behaviors.append("npc_interaction")
        if any(word in context_lower for word in ["waiting", "idle", "standing"]):
            behaviors.append("passive_behavior")
            
        # Strategic behavior patterns
        if any(word in context_lower for word in ["quest", "mission", "task"]):
            behaviors.append("quest_focused")
        if any(word in context_lower for word in ["efficient", "optimized", "strategic"]):
            behaviors.append("strategic_approach")
        if any(word in context_lower for word in ["random", "wandering", "aimless"]):
            behaviors.append("basic_behavior")
            
        return behaviors
    
    def _analyze_market_conditions(self, observation) -> MarketCondition:
        """Analyze current market conditions"""
        
        current_time = datetime.now()
        
        # Analyze resource scarcity
        resource_scarcity = {}
        items_in_inventory = [item.name for item in observation.items]
        
        # Base scarcity on what we're seeing vs what we need
        expected_resources = ["gear", "component", "plant", "battery", "fragment"]
        for resource in expected_resources:
            found_in_environment = resource in (observation.perception.environment + observation.perception.objects).lower()
            in_inventory = any(resource in item.lower() for item in items_in_inventory)
            
            if in_inventory:
                resource_scarcity[resource] = 0.2  # Low scarcity if we have it
            elif found_in_environment:
                resource_scarcity[resource] = 0.4  # Medium scarcity if visible
            else:
                resource_scarcity[resource] = 0.8  # High scarcity if not found
        
        # Analyze quest competition
        quest_competition = {}
        active_quests = ["collect_ship_components", "collect_anomalous_plant", 
                        "collect_battery_from_generator", "daily_social_report", 
                        "daily_personal_report", "bunker_key_quest"]
        
        for quest in active_quests:
            competitors_on_quest = 0
            for competitor in self.competitors.values():
                if any(quest_keyword in " ".join(competitor.quest_preferences) 
                      for quest_keyword in quest.split("_")):
                    competitors_on_quest += 1
            quest_competition[quest] = competitors_on_quest
        
        # Determine optimal timing
        optimal_timing = {}
        current_hour = current_time.hour
        
        for quest in active_quests:
            if "daily" in quest:
                optimal_timing[quest] = "morning" if 6 <= current_hour <= 12 else "evening"
            elif competition_level := quest_competition.get(quest, 0):
                if competition_level > 2:
                    optimal_timing[quest] = "avoid_peak_hours"
                else:
                    optimal_timing[quest] = "immediate"
            else:
                optimal_timing[quest] = "immediate"
        
        # Identify congestion areas
        congestion_areas = []
        perception = observation.perception.environment + observation.perception.objects
        if any(keyword in perception.lower() for keyword in ["crowded", "busy", "many", "multiple"]):
            congestion_areas.append("current_location")
        
        return MarketCondition(
            timestamp=current_time,
            resource_scarcity=resource_scarcity,
            quest_competition=quest_competition,
            optimal_timing=optimal_timing,
            congestion_areas=congestion_areas
        )
    
    def _generate_strategic_recommendations(self, competitive_indicators: Dict[str, Any], 
                                          market_conditions: MarketCondition) -> List[Dict[str, Any]]:
        """Generate strategic recommendations based on competitive analysis"""
        
        recommendations = []
        
        # Resource competition recommendations
        for resource, scarcity in market_conditions.resource_scarcity.items():
            if scarcity > 0.6:
                recommendations.append({
                    "type": "resource_strategy",
                    "priority": "high",
                    "recommendation": f"Prioritize {resource} collection - high scarcity detected",
                    "action": f"focus_resource_collection_{resource}",
                    "confidence": 0.8
                })
        
        # Quest timing recommendations
        for quest, timing in market_conditions.optimal_timing.items():
            if timing == "immediate":
                recommendations.append({
                    "type": "quest_timing",
                    "priority": "medium",
                    "recommendation": f"Optimal time for {quest} - low competition",
                    "action": f"prioritize_quest_{quest}",
                    "confidence": 0.7
                })
            elif timing == "avoid_peak_hours":
                recommendations.append({
                    "type": "quest_timing",
                    "priority": "low",
                    "recommendation": f"Delay {quest} - high competition detected",
                    "action": f"defer_quest_{quest}",
                    "confidence": 0.6
                })
        
        # Competitive positioning recommendations
        competitor_count = len(competitive_indicators.get("competitors", []))
        if competitor_count > 3:
            recommendations.append({
                "type": "competitive_positioning",
                "priority": "high", 
                "recommendation": "High competitor density - consider alternative areas",
                "action": "change_location_strategy",
                "confidence": 0.9
            })
        
        # Behavioral adaptation recommendations
        if self._detect_aggressive_competitors(competitive_indicators):
            recommendations.append({
                "type": "behavioral_adaptation",
                "priority": "high",
                "recommendation": "Aggressive competitors detected - adapt to defensive strategy",
                "action": "adopt_defensive_strategy",
                "confidence": 0.8
            })
        
        return recommendations
    
    def _assess_threat_level(self, competitive_indicators: Dict[str, Any]) -> Dict[str, float]:
        """Assess threat level from competitors"""
        
        threat_assessment = {
            "overall": 0.0,
            "resource_competition": 0.0,
            "quest_interference": 0.0,
            "behavioral_threat": 0.0
        }
        
        competitor_count = len(competitive_indicators.get("competitors", []))
        
        # Base threat on competitor density
        threat_assessment["overall"] = min(1.0, competitor_count * 0.2)
        
        # Resource competition threat
        resource_competition_scores = competitive_indicators.get("resource_competition", {})
        if resource_competition_scores:
            avg_competition = sum(resource_competition_scores.values()) / len(resource_competition_scores)
            threat_assessment["resource_competition"] = avg_competition
        
        # Quest interference threat
        active_competitors = sum(1 for comp in self.competitors.values() 
                               if (datetime.now() - comp.last_seen).total_seconds() < 300)  # 5 minutes
        threat_assessment["quest_interference"] = min(1.0, active_competitors * 0.15)
        
        # Behavioral threat (aggressive competitors)
        aggressive_count = sum(1 for comp in self.competitors.values() 
                             if comp.interaction_style == "aggressive")
        threat_assessment["behavioral_threat"] = min(1.0, aggressive_count * 0.3)
        
        return threat_assessment
    
    def _detect_aggressive_competitors(self, competitive_indicators: Dict[str, Any]) -> bool:
        """Detect if there are aggressive competitors in the area"""
        
        # Check for aggressive behavior patterns
        aggressive_patterns = ["resource_hoarding", "quest_blocking", "territorial_behavior"]
        
        for competitor in self.competitors.values():
            if any(pattern in competitor.behavior_patterns for pattern in aggressive_patterns):
                return True
                
        # Check recent interaction patterns
        recent_interactions = [
            interaction for interactions in self.interaction_history.values()
            for interaction in interactions[-5:]  # Recent interactions
        ]
        
        aggressive_keywords = ["blocked", "interference", "aggressive", "competitive", "hostile"]
        for interaction in recent_interactions:
            if any(keyword in interaction.get("content", "").lower() for keyword in aggressive_keywords):
                return True
                
        return False
    
    def _recommend_optimal_actions(self, market_conditions: MarketCondition, 
                                  threat_level: Dict[str, float]) -> List[Dict[str, Any]]:
        """Recommend optimal actions based on market conditions and threats"""
        
        actions = []
        
        # High-priority actions based on threat level
        if threat_level["overall"] > 0.7:
            actions.append({
                "action": "evasive_maneuvering",
                "priority": 10,
                "reason": "High threat environment - avoid competitors",
                "parameters": {"strategy": "stealth_mode"}
            })
        
        # Resource-based actions
        for resource, scarcity in market_conditions.resource_scarcity.items():
            if scarcity < 0.3:  # Abundant resource
                actions.append({
                    "action": "collect_resource",
                    "priority": 8,
                    "reason": f"{resource} is abundant - collect while available",
                    "parameters": {"resource": resource, "aggressive": False}
                })
            elif scarcity > 0.8:  # Scarce resource
                actions.append({
                    "action": "intensive_search",
                    "priority": 9,
                    "reason": f"{resource} is scarce - intensive search required",
                    "parameters": {"resource": resource, "search_radius": "extended"}
                })
        
        # Timing-based actions
        for quest, competition_count in market_conditions.quest_competition.items():
            if competition_count == 0:
                actions.append({
                    "action": "pursue_quest",
                    "priority": 9,
                    "reason": f"No competition for {quest} - pursue immediately",
                    "parameters": {"quest": quest, "urgency": "high"}
                })
            elif competition_count > 2:
                actions.append({
                    "action": "defer_quest",
                    "priority": 3,
                    "reason": f"High competition for {quest} - wait for better timing",
                    "parameters": {"quest": quest, "retry_after": "30_minutes"}
                })
        
        # Sort by priority
        return sorted(actions, key=lambda x: x["priority"], reverse=True)
    
    def update_performance_benchmark(self, category: str, metric: str, value: float) -> None:
        """Update performance benchmarks for competitive analysis"""
        
        if category not in self.performance_baselines:
            self.performance_baselines[category] = {}
            
        if metric not in self.performance_baselines[category]:
            self.performance_baselines[category][metric] = []
            
        self.performance_baselines[category][metric].append({
            "value": value,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only recent benchmarks
        if len(self.performance_baselines[category][metric]) > 50:
            self.performance_baselines[category][metric] = \
                self.performance_baselines[category][metric][-25:]
    
    def get_competitive_advantage_score(self) -> Dict[str, float]:
        """Calculate competitive advantage scores across different dimensions"""
        
        advantages = {
            "quest_efficiency": 0.0,
            "resource_collection": 0.0,
            "navigation_skill": 0.0,
            "npc_interaction": 0.0,
            "strategic_thinking": 0.0
        }
        
        # Calculate quest efficiency advantage
        if "quest_completion_time" in self.performance_baselines:
            our_quest_times = []
            for quest_type, times in self.performance_baselines["quest_completion_time"].items():
                if times:
                    avg_time = sum(t["value"] for t in times[-10:]) / len(times[-10:])
                    our_quest_times.append(avg_time)
            
            if our_quest_times:
                our_avg = sum(our_quest_times) / len(our_quest_times)
                # Assume market average is 20% slower (competitive advantage)
                market_avg = our_avg * 1.2
                advantages["quest_efficiency"] = max(0.0, (market_avg - our_avg) / market_avg)
        
        # Calculate resource collection advantage
        if "resource_collection_efficiency" in self.performance_baselines:
            collection_rates = self.performance_baselines["resource_collection_efficiency"]
            if collection_rates:
                recent_rates = [r["value"] for r in list(collection_rates.values())[-10:] if r]
                if recent_rates:
                    our_rate = sum(recent_rates) / len(recent_rates)
                    advantages["resource_collection"] = min(1.0, our_rate / 100)  # Normalize to 0-1
        
        return advantages
    
    def get_competitor_intelligence_summary(self) -> Dict[str, Any]:
        """Get comprehensive competitor intelligence summary"""
        
        active_competitors = [
            comp for comp in self.competitors.values()
            if (datetime.now() - comp.last_seen).total_seconds() < 600  # 10 minutes
        ]
        
        return {
            "total_competitors_tracked": len(self.competitors),
            "active_competitors": len(active_competitors),
            "competitor_profiles": {
                comp.agent_id: {
                    "skill_level": comp.estimated_skill_level,
                    "interaction_style": comp.interaction_style,
                    "primary_behaviors": comp.behavior_patterns[:3],
                    "resource_focus": max(comp.resource_competition.items(), 
                                        key=lambda x: x[1], default=("none", 0))[0]
                }
                for comp in active_competitors[:5]  # Top 5 active competitors
            },
            "market_trends": {
                "high_competition_resources": [
                    resource for resource, scarcity in 
                    (self.market_trends[-1].resource_scarcity.items() if self.market_trends else [])
                    if scarcity > 0.7
                ],
                "low_competition_quests": [
                    quest for quest, count in 
                    (self.market_trends[-1].quest_competition.items() if self.market_trends else [])
                    if count < 2
                ]
            },
            "competitive_advantages": self.get_competitive_advantage_score(),
            "threat_assessment": self._assess_threat_level({})
        }