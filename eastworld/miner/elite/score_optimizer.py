# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import json
import time
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from enum import Enum

@dataclass
class ScoreComponent:
    name: str
    current_value: float
    max_possible: float
    decay_rate: float
    decay_type: str  # "fixed", "exponential"
    optimization_priority: int
    last_updated: datetime

@dataclass
class ActionScoreImpact:
    action_name: str
    action_score_gain: float
    explorer_score_gain: float
    quest_score_gain: float
    time_cost: float
    success_probability: float
    risk_level: float

class ScoreOptimizationStrategy(Enum):
    QUEST_FOCUSED = "quest_focused"        # 70% weight optimization
    BALANCED = "balanced"                  # Even optimization
    RAPID_RECOVERY = "rapid_recovery"      # Recovery from outages
    EXPLORATION_BOOST = "exploration_boost" # Area reset optimization
    COMPETITIVE_EDGE = "competitive_edge"  # Beat competitors

class ScoreOptimizer:
    """
    Advanced score optimization system that maximizes the weighted score formula:
    Weighted Score = 0.15 × Action Score + 0.15 × Explorer Score + 0.7 × Quest Score
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # Score tracking
        self.score_components = {
            "action": ScoreComponent(
                name="action",
                current_value=0.0,
                max_possible=float('inf'),
                decay_rate=100.0,  # Fixed hourly deduction
                decay_type="fixed",
                optimization_priority=3,  # 15% weight
                last_updated=datetime.now()
            ),
            "explorer": ScoreComponent(
                name="explorer",
                current_value=0.0,
                max_possible=float('inf'),
                decay_rate=100.0,  # Fixed hourly deduction
                decay_type="fixed", 
                optimization_priority=3,  # 15% weight
                last_updated=datetime.now()
            ),
            "quest": ScoreComponent(
                name="quest",
                current_value=0.0,
                max_possible=float('inf'),
                decay_rate=0.9,  # Exponential hourly decay
                decay_type="exponential",
                optimization_priority=10,  # 70% weight - HIGHEST PRIORITY
                last_updated=datetime.now()
            )
        }
        
        # Optimization intelligence
        self.action_impact_models = {}  # action -> ActionScoreImpact
        self.score_history = deque(maxlen=1000)
        self.optimization_strategies = {}
        
        # Performance tracking
        self.hourly_performance = defaultdict(list)
        self.score_predictions = {}
        self.optimization_effectiveness = defaultdict(list)
        
        # Competitive benchmarks
        self.market_score_percentiles = {"25": 0, "50": 0, "75": 0, "90": 0, "99": 0}
        self.competitive_positioning = {"rank": 0, "percentile": 0}
        
        # Initialize optimization models
        self._initialize_action_impact_models()
        self._initialize_optimization_strategies()
        
    def _initialize_action_impact_models(self) -> None:
        """Initialize models for predicting action impact on scores"""
        
        # High-value quest completion actions
        self.action_impact_models.update({
            "collect_ship_components_complete": ActionScoreImpact(
                action_name="collect_ship_components_complete",
                action_score_gain=5.0,
                explorer_score_gain=10.0,
                quest_score_gain=100.0,  # HIGH QUEST SCORE - 70% weight!
                time_cost=15.0,  # minutes
                success_probability=0.8,
                risk_level=0.3
            ),
            
            "collect_battery_complete": ActionScoreImpact(
                action_name="collect_battery_complete", 
                action_score_gain=8.0,
                explorer_score_gain=15.0,
                quest_score_gain=120.0,  # HIGHEST QUEST SCORE
                time_cost=18.0,
                success_probability=0.75,
                risk_level=0.4
            ),
            
            "bunker_key_complete": ActionScoreImpact(
                action_name="bunker_key_complete",
                action_score_gain=10.0,
                explorer_score_gain=20.0,
                quest_score_gain=200.0,  # MAXIMUM QUEST SCORE
                time_cost=25.0,
                success_probability=0.7,
                risk_level=0.5
            ),
            
            "daily_social_report_complete": ActionScoreImpact(
                action_name="daily_social_report_complete",
                action_score_gain=3.0,
                explorer_score_gain=5.0,
                quest_score_gain=60.0,
                time_cost=5.0,
                success_probability=0.9,
                risk_level=0.1
            ),
            
            # Individual actions with smaller but consistent gains
            "move_to_target": ActionScoreImpact(
                action_name="move_to_target",
                action_score_gain=2.0,
                explorer_score_gain=3.0,
                quest_score_gain=0.0,
                time_cost=1.0,
                success_probability=0.95,
                risk_level=0.1
            ),
            
            "collect_item": ActionScoreImpact(
                action_name="collect_item",
                action_score_gain=3.0,
                explorer_score_gain=2.0,
                quest_score_gain=5.0,  # Contributes to quest completion
                time_cost=1.0,
                success_probability=0.85,
                risk_level=0.2
            ),
            
            "talk_to_npc": ActionScoreImpact(
                action_name="talk_to_npc",
                action_score_gain=4.0,
                explorer_score_gain=1.0,
                quest_score_gain=15.0,  # Key for quest completion
                time_cost=2.0,
                success_probability=0.8,
                risk_level=0.2
            ),
            
            "explore_new_area": ActionScoreImpact(
                action_name="explore_new_area",
                action_score_gain=3.0,  # BOOSTED for competitive edge
                explorer_score_gain=10.0,  # INCREASED HIGH EXPLORATION GAIN
                quest_score_gain=2.0,
                time_cost=2.0,  # REDUCED time cost for speed
                success_probability=0.95,  # IMPROVED success rate
                risk_level=0.05  # REDUCED risk
            )
        })
    
    def _initialize_optimization_strategies(self) -> None:
        """Initialize different optimization strategies"""
        
        self.optimization_strategies = {
            ScoreOptimizationStrategy.QUEST_FOCUSED: {
                "description": "BALANCED optimization targeting ALL score components for maximum rewards",
                "priorities": {"quest": 12, "action": 6, "explorer": 4},  # Balanced but quest-weighted
                "risk_tolerance": 0.7,
                "time_horizon": "balanced_optimization",
                "focus_actions": [
                    # HIGH QUEST SCORE actions
                    "collect_battery_complete", "bunker_key_complete", "collect_ship_components_complete", 
                    # HIGH ACTION SCORE actions  
                    "talk_to_npc", "collect_item",
                    # HIGH EXPLORER SCORE actions
                    "explore_new_area", "move_in_direction"
                ]
            },
            
            ScoreOptimizationStrategy.BALANCED: {
                "description": "Balanced optimization across all score components",
                "priorities": {"quest": 7, "action": 4, "explorer": 4},
                "risk_tolerance": 0.4,
                "time_horizon": "medium_term",
                "focus_actions": ["mixed_optimization"]
            },
            
            ScoreOptimizationStrategy.RAPID_RECOVERY: {
                "description": "Rapid score recovery after downtime",
                "priorities": {"quest": 10, "action": 8, "explorer": 6},
                "risk_tolerance": 0.8,
                "time_horizon": "short_term",
                "focus_actions": ["quick_wins", "high_probability_actions"]
            },
            
            ScoreOptimizationStrategy.EXPLORATION_BOOST: {
                "description": "Maximize exploration before daily reset",
                "priorities": {"explorer": 10, "quest": 6, "action": 4},
                "risk_tolerance": 0.3,
                "time_horizon": "daily_cycle",
                "focus_actions": ["area_exploration", "new_location_discovery"]
            },
            
            ScoreOptimizationStrategy.COMPETITIVE_EDGE: {
                "description": "Beat competitors through superior timing",
                "priorities": {"quest": 10, "action": 6, "explorer": 3},
                "risk_tolerance": 0.7,
                "time_horizon": "competitive_window",
                "focus_actions": ["high_value_quests", "competitive_advantages"]
            }
        }
    
    def calculate_optimal_action_sequence(self, current_context: Dict[str, Any], 
                                        time_horizon_minutes: int = 30) -> List[Dict[str, Any]]:
        """Calculate optimal action sequence to maximize score gain"""
        
        # Analyze current score situation
        current_scores = self._estimate_current_scores()
        score_trends = self._analyze_score_trends()
        
        # Select optimization strategy
        strategy = self._select_optimization_strategy(current_context, current_scores)
        
        # Generate action candidates
        action_candidates = self._generate_action_candidates(current_context)
        
        # Score each action sequence
        optimal_sequence = self._optimize_action_sequence(
            action_candidates, current_scores, strategy, time_horizon_minutes
        )
        
        return optimal_sequence
    
    def _estimate_current_scores(self) -> Dict[str, float]:
        """Estimate current score values accounting for decay"""
        
        current_time = datetime.now()
        estimated_scores = {}
        
        for component_name, component in self.score_components.items():
            time_elapsed = (current_time - component.last_updated).total_seconds() / 3600  # hours
            
            if component.decay_type == "fixed":
                # Fixed hourly deduction: Score - (decay_rate * hours)
                estimated_score = max(0, component.current_value - (component.decay_rate * time_elapsed))
            elif component.decay_type == "exponential":
                # Exponential decay: Score * (decay_rate ^ hours)
                estimated_score = component.current_value * (component.decay_rate ** time_elapsed)
            else:
                estimated_score = component.current_value
                
            estimated_scores[component_name] = estimated_score
        
        return estimated_scores
    
    def _analyze_score_trends(self) -> Dict[str, Any]:
        """Analyze recent score trends and performance"""
        
        if len(self.score_history) < 10:
            return {"trend": "insufficient_data", "velocity": 0.0, "acceleration": 0.0}
        
        recent_scores = list(self.score_history)[-10:]
        
        # Calculate trend
        timestamps = [score["timestamp"] for score in recent_scores]
        total_scores = [score["total_score"] for score in recent_scores]
        
        # Simple linear trend
        if len(total_scores) >= 2:
            trend = "increasing" if total_scores[-1] > total_scores[0] else "decreasing"
            velocity = (total_scores[-1] - total_scores[-5]) / 5 if len(total_scores) >= 5 else 0
        else:
            trend = "stable"
            velocity = 0.0
        
        return {
            "trend": trend,
            "velocity": velocity,
            "recent_performance": total_scores[-5:],
            "performance_consistency": self._calculate_performance_consistency(total_scores)
        }
    
    def _calculate_performance_consistency(self, scores: List[float]) -> float:
        """Calculate performance consistency (lower variance = more consistent)"""
        if len(scores) < 2:
            return 0.0
            
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        
        # Return consistency score (0.0 = inconsistent, 1.0 = perfectly consistent)
        return 1.0 / (1.0 + variance)
    
    def _select_optimization_strategy(self, context: Dict[str, Any], 
                                    current_scores: Dict[str, float]) -> ScoreOptimizationStrategy:
        """Select optimal strategy based on current situation"""
        
        # Emergency recovery if scores are very low
        total_score = sum(current_scores.values())
        if total_score < 100:
            return ScoreOptimizationStrategy.RAPID_RECOVERY
        
        # Exploration boost if it's near daily reset time
        current_hour = datetime.now().hour
        if 22 <= current_hour <= 23:  # Near daily reset
            return ScoreOptimizationStrategy.EXPLORATION_BOOST
        
        # Competitive strategy if high competition detected
        if context.get("competitors_detected", 0) > 3:
            return ScoreOptimizationStrategy.COMPETITIVE_EDGE
        
        # Quest-focused by default (optimal for 70% weight)
        return ScoreOptimizationStrategy.QUEST_FOCUSED
    
    def _generate_action_candidates(self, context: Dict[str, Any]) -> List[str]:
        """Generate candidate actions based on current context"""
        
        candidates = []
        
        # Quest-related actions (highest priority)
        available_quests = context.get("available_quests", [])
        for quest in available_quests:
            candidates.append(f"{quest}_complete")
        
        # Resource collection actions (ACTION SCORE boost)
        if context.get("resources_nearby", []):
            candidates.append("collect_item")
            
        # HIGH ACTION SCORE: NPC interactions
        if context.get("npcs_nearby", []):
            candidates.append("talk_to_npc")
        
        # HIGH EXPLORER SCORE: Movement and exploration actions
        if context.get("unexplored_areas", []):
            candidates.append("explore_new_area")
            
        # BALANCED APPROACH: Always include basic actions for consistent scoring
        candidates.extend([
            "move_to_target",      # Small explorer gains
            "talk_to_npc",         # Action score gains  
            "collect_item",        # Action score gains
            "explore_new_area"     # Explorer score gains
        ])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_candidates = []
        for candidate in candidates:
            if candidate not in seen:
                seen.add(candidate)
                unique_candidates.append(candidate)
        
        return unique_candidates
    
    def _optimize_action_sequence(self, action_candidates: List[str], 
                                current_scores: Dict[str, float],
                                strategy: ScoreOptimizationStrategy,
                                time_horizon: int) -> List[Dict[str, Any]]:
        """Optimize action sequence using dynamic programming approach"""
        
        strategy_config = self.optimization_strategies[strategy]
        optimal_sequence = []
        
        # Sort actions by expected value considering strategy priorities
        scored_actions = []
        
        for action in action_candidates:
            if action in self.action_impact_models:
                impact = self.action_impact_models[action]
                
                # Calculate expected value using weighted score formula
                expected_action_score = impact.action_score_gain * 0.15
                expected_explorer_score = impact.explorer_score_gain * 0.15  
                expected_quest_score = impact.quest_score_gain * 0.7
                
                total_expected_value = (
                    expected_action_score + expected_explorer_score + expected_quest_score
                ) * impact.success_probability
                
                # Adjust for strategy priorities
                quest_priority = strategy_config["priorities"]["quest"]
                action_priority = strategy_config["priorities"]["action"]
                explorer_priority = strategy_config["priorities"]["explorer"]
                
                strategic_value = (
                    (impact.quest_score_gain * quest_priority) +
                    (impact.action_score_gain * action_priority) +
                    (impact.explorer_score_gain * explorer_priority)
                ) / (quest_priority + action_priority + explorer_priority)
                
                # Risk adjustment
                risk_adjusted_value = strategic_value * (1 - impact.risk_level * (1 - strategy_config["risk_tolerance"]))
                
                # Time efficiency
                time_efficiency = risk_adjusted_value / max(1, impact.time_cost)
                
                scored_actions.append({
                    "action": action,
                    "expected_value": total_expected_value,
                    "strategic_value": strategic_value,
                    "risk_adjusted_value": risk_adjusted_value,
                    "time_efficiency": time_efficiency,
                    "time_cost": impact.time_cost
                })
        
        # Sort by time efficiency (value per minute)
        scored_actions.sort(key=lambda x: x["time_efficiency"], reverse=True)
        
        # Build sequence within time horizon
        total_time_used = 0
        
        for action_data in scored_actions:
            if total_time_used + action_data["time_cost"] <= time_horizon:
                optimal_sequence.append({
                    "action": action_data["action"],
                    "expected_value": action_data["expected_value"],
                    "strategic_priority": action_data["strategic_value"],
                    "time_cost": action_data["time_cost"],
                    "cumulative_time": total_time_used + action_data["time_cost"]
                })
                total_time_used += action_data["time_cost"]
        
        return optimal_sequence
    
    def predict_score_trajectory(self, action_sequence: List[Dict[str, Any]], 
                                hours_ahead: int = 24) -> Dict[str, Any]:
        """Predict score trajectory given an action sequence"""
        
        current_scores = self._estimate_current_scores()
        trajectory = {
            "timestamps": [],
            "action_scores": [],
            "explorer_scores": [],
            "quest_scores": [],
            "total_scores": []
        }
        
        # Simulate score evolution
        simulated_scores = current_scores.copy()
        current_time = datetime.now()
        
        for hour in range(hours_ahead):
            future_time = current_time + timedelta(hours=hour)
            
            # Apply decay
            simulated_scores["action"] = max(0, simulated_scores["action"] - 100)  # Fixed hourly
            simulated_scores["explorer"] = max(0, simulated_scores["explorer"] - 100)  # Fixed hourly
            simulated_scores["quest"] = simulated_scores["quest"] * 0.9  # Exponential decay
            
            # Apply action gains (spread across hours)
            for action_data in action_sequence:
                action_name = action_data["action"]
                if action_name in self.action_impact_models:
                    impact = self.action_impact_models[action_name]
                    
                    # Distribute gains across time horizon
                    hourly_action_gain = impact.action_score_gain / hours_ahead
                    hourly_explorer_gain = impact.explorer_score_gain / hours_ahead
                    hourly_quest_gain = impact.quest_score_gain / hours_ahead
                    
                    simulated_scores["action"] += hourly_action_gain
                    simulated_scores["explorer"] += hourly_explorer_gain
                    simulated_scores["quest"] += hourly_quest_gain
            
            # Calculate total weighted score
            total_score = (
                simulated_scores["action"] * 0.15 +
                simulated_scores["explorer"] * 0.15 +
                simulated_scores["quest"] * 0.7
            )
            
            # Record trajectory
            trajectory["timestamps"].append(future_time.isoformat())
            trajectory["action_scores"].append(simulated_scores["action"])
            trajectory["explorer_scores"].append(simulated_scores["explorer"])
            trajectory["quest_scores"].append(simulated_scores["quest"])
            trajectory["total_scores"].append(total_score)
        
        return trajectory
    
    def update_score_tracking(self, action_taken: str, outcome: Dict[str, Any]) -> None:
        """Update score tracking with action results"""
        
        current_time = datetime.now()
        
        # Update actual score components if provided
        if "score_gains" in outcome:
            gains = outcome["score_gains"]
            
            if "action" in gains:
                self.score_components["action"].current_value += gains["action"]
                self.score_components["action"].last_updated = current_time
            
            if "explorer" in gains:
                self.score_components["explorer"].current_value += gains["explorer"]
                self.score_components["explorer"].last_updated = current_time
                
            if "quest" in gains:
                self.score_components["quest"].current_value += gains["quest"]
                self.score_components["quest"].last_updated = current_time
        
        # Update action impact models with actual results
        if action_taken in self.action_impact_models:
            impact = self.action_impact_models[action_taken]
            
            # Update success probability (moving average)
            success = outcome.get("success", False)
            new_success_prob = (impact.success_probability + (1.0 if success else 0.0)) / 2
            impact.success_probability = new_success_prob
            
            # Update actual gains if provided
            if "score_gains" in outcome:
                gains = outcome["score_gains"]
                impact.action_score_gain = (impact.action_score_gain + gains.get("action", 0)) / 2
                impact.explorer_score_gain = (impact.explorer_score_gain + gains.get("explorer", 0)) / 2
                impact.quest_score_gain = (impact.quest_score_gain + gains.get("quest", 0)) / 2
        
        # Record score history
        current_scores = self._estimate_current_scores()
        total_score = (
            current_scores["action"] * 0.15 +
            current_scores["explorer"] * 0.15 +
            current_scores["quest"] * 0.7
        )
        
        self.score_history.append({
            "timestamp": current_time.isoformat(),
            "action": action_taken,
            "action_score": current_scores["action"],
            "explorer_score": current_scores["explorer"],
            "quest_score": current_scores["quest"],
            "total_score": total_score,
            "outcome": outcome
        })
    
    def get_competitive_positioning(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate competitive positioning based on market data"""
        
        current_scores = self._estimate_current_scores()
        our_total_score = (
            current_scores["action"] * 0.15 +
            current_scores["explorer"] * 0.15 +
            current_scores["quest"] * 0.7
        )
        
        # Update market benchmarks if provided
        if "score_percentiles" in market_data:
            self.market_score_percentiles.update(market_data["score_percentiles"])
        
        # Calculate percentile ranking
        percentile = 50  # Default assumption
        for p, score in self.market_score_percentiles.items():
            if our_total_score >= score:
                percentile = max(percentile, int(p))
        
        # Calculate competitive gaps
        gap_to_75th = max(0, self.market_score_percentiles["75"] - our_total_score)
        gap_to_90th = max(0, self.market_score_percentiles["90"] - our_total_score)
        gap_to_99th = max(0, self.market_score_percentiles["99"] - our_total_score)
        
        return {
            "current_total_score": our_total_score,
            "estimated_percentile": percentile,
            "competitive_gaps": {
                "75th_percentile": gap_to_75th,
                "90th_percentile": gap_to_90th, 
                "99th_percentile": gap_to_99th
            },
            "score_breakdown": current_scores,
            "optimization_recommendations": self._generate_competitive_recommendations(
                current_scores, gap_to_90th
            )
        }
    
    def _generate_competitive_recommendations(self, current_scores: Dict[str, float], 
                                           gap_to_90th: float) -> List[Dict[str, Any]]:
        """Generate recommendations to improve competitive position"""
        
        recommendations = []
        
        # Quest score recommendations (70% weight - most important!)
        if current_scores["quest"] < 500:
            recommendations.append({
                "priority": "critical",
                "category": "quest_optimization",
                "recommendation": "Focus on high-value quest completion - quest score has 70% weight",
                "expected_impact": gap_to_90th * 0.7,
                "actions": ["prioritize_bunker_key_quest", "complete_battery_quest", "daily_reports"]
            })
        
        # Action score recommendations (15% weight)  
        if current_scores["action"] < 200:
            recommendations.append({
                "priority": "medium",
                "category": "action_optimization",
                "recommendation": "Increase action frequency and success rate",
                "expected_impact": gap_to_90th * 0.15,
                "actions": ["optimize_movement", "improve_success_rate", "reduce_failed_actions"]
            })
        
        # Explorer score recommendations (15% weight)
        if current_scores["explorer"] < 200:
            recommendations.append({
                "priority": "medium", 
                "category": "exploration_optimization",
                "recommendation": "Explore new areas before daily reset",
                "expected_impact": gap_to_90th * 0.15,
                "actions": ["systematic_exploration", "discover_new_locations", "area_coverage"]
            })
        
        return sorted(recommendations, key=lambda x: x["expected_impact"], reverse=True)
    
    def get_score_optimization_summary(self) -> Dict[str, Any]:
        """Get comprehensive score optimization summary"""
        
        current_scores = self._estimate_current_scores()
        score_trends = self._analyze_score_trends()
        
        return {
            "current_scores": current_scores,
            "weighted_total": (
                current_scores["action"] * 0.15 +
                current_scores["explorer"] * 0.15 +
                current_scores["quest"] * 0.7
            ),
            "score_trends": score_trends,
            "optimization_effectiveness": {
                strategy.name: sum(self.optimization_effectiveness[strategy.name][-10:]) / 
                              max(1, len(self.optimization_effectiveness[strategy.name][-10:]))
                for strategy in ScoreOptimizationStrategy
                if self.optimization_effectiveness[strategy.name]
            },
            "top_performing_actions": sorted([
                {
                    "action": action,
                    "expected_weighted_value": (
                        impact.action_score_gain * 0.15 +
                        impact.explorer_score_gain * 0.15 +
                        impact.quest_score_gain * 0.7
                    ) * impact.success_probability,
                    "time_efficiency": (
                        impact.action_score_gain * 0.15 +
                        impact.explorer_score_gain * 0.15 +
                        impact.quest_score_gain * 0.7
                    ) * impact.success_probability / impact.time_cost
                }
                for action, impact in self.action_impact_models.items()
            ], key=lambda x: x["time_efficiency"], reverse=True)[:5],
            "decay_projections": {
                component: {
                    "current": current_scores[component],
                    "in_1_hour": self._project_score_after_decay(component, 1),
                    "in_6_hours": self._project_score_after_decay(component, 6),
                    "in_24_hours": self._project_score_after_decay(component, 24)
                }
                for component in self.score_components.keys()
            }
        }
    
    def _project_score_after_decay(self, component_name: str, hours: float) -> float:
        """Project score after decay period"""
        
        component = self.score_components[component_name]
        current_score = component.current_value
        
        if component.decay_type == "fixed":
            return max(0, current_score - (component.decay_rate * hours))
        elif component.decay_type == "exponential":
            return current_score * (component.decay_rate ** hours)
        
        return current_score