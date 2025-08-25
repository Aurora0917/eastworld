# The MIT License (MIT) 
# Copyright © 2025 Elite Miner Implementation

import json
import time
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, asdict
from enum import Enum
from collections import defaultdict, deque
import asyncio

@dataclass
class QuestObjective:
    name: str
    description: str
    priority: int  # 1-10, higher is more important
    estimated_steps: int
    required_items: List[str]
    required_locations: List[str]
    required_npcs: List[str]
    dependencies: List[str]  # Other objectives that must be completed first
    completion_patterns: List[str]
    reward_estimate: float

@dataclass
class NPCProfile:
    name: str
    location: str
    dialogue_patterns: List[str]
    quest_relationships: List[str]
    interaction_frequency: int
    success_keywords: List[str]
    failure_keywords: List[str]

class QuestStatus(Enum):
    UNKNOWN = "unknown"
    AVAILABLE = "available" 
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class QuestIntelligenceEngine:
    """
    Advanced quest intelligence system that learns optimal strategies,
    predicts quest availability, and optimizes completion sequences.
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # Quest knowledge base
        self.quest_objectives = self._initialize_quest_objectives()
        self.npc_profiles = self._initialize_npc_profiles()
        self.quest_status = defaultdict(lambda: QuestStatus.UNKNOWN)
        
        # Learning systems
        self.quest_completion_history = defaultdict(list)
        self.resource_spawn_patterns = defaultdict(list)
        self.npc_availability_patterns = defaultdict(list)
        
        # Strategic planning
        self.active_quest_plan = []
        self.resource_priority_map = {}
        self.location_efficiency_scores = defaultdict(float)
        
        # Competition intelligence
        self.competitor_quest_patterns = defaultdict(list)
        self.resource_competition_scores = defaultdict(float)
        
    def _initialize_quest_objectives(self) -> Dict[str, QuestObjective]:
        """Initialize known quest objectives with optimal strategies"""
        return {
            "collect_ship_components": QuestObjective(
                name="collect_ship_components",
                description="Search canyon for ship components and return to Quinn",
                priority=8,
                estimated_steps=15,
                required_items=["gear", "ship_component"],
                required_locations=["canyon", "quinn_location"],
                required_npcs=["Quinn"],
                dependencies=[],
                completion_patterns=[
                    "efficient_spiral_search",
                    "memory_guided_collection", 
                    "proximity_optimization"
                ],
                reward_estimate=100.0
            ),
            
            "collect_anomalous_plant": QuestObjective(
                name="collect_anomalous_plant",
                description="Locate anomalous plant and return to Quinn",
                priority=7,
                estimated_steps=12,
                required_items=["anomalous_plant"],
                required_locations=["canyon", "quinn_location"],
                required_npcs=["Quinn"],
                dependencies=[],
                completion_patterns=[
                    "pattern_recognition_search",
                    "anomaly_detection_focus",
                    "systematic_grid_search"
                ],
                reward_estimate=80.0
            ),
            
            "collect_battery_from_generator": QuestObjective(
                name="collect_battery_from_generator", 
                description="Find generator and retrieve battery for Omar",
                priority=9,
                estimated_steps=18,
                required_items=["battery"],
                required_locations=["canyon", "generator_location", "omar_location"],
                required_npcs=["Omar"],
                dependencies=[],
                completion_patterns=[
                    "generator_identification",
                    "environmental_cue_following",
                    "charging_cycle_optimization"
                ],
                reward_estimate=120.0
            ),
            
            "daily_social_report": QuestObjective(
                name="daily_social_report",
                description="Report agent behavior observations to Mira",
                priority=6,
                estimated_steps=5,
                required_items=[],
                required_locations=["mira_location"],
                required_npcs=["Mira"],
                dependencies=[],
                completion_patterns=[
                    "behavior_observation_summary",
                    "social_dynamics_analysis",
                    "interaction_tracking"
                ],
                reward_estimate=60.0
            ),
            
            "daily_personal_report": QuestObjective(
                name="daily_personal_report",
                description="Self-reflection report to Mira",
                priority=5,
                estimated_steps=3,
                required_items=[],
                required_locations=["mira_location"],
                required_npcs=["Mira"],
                dependencies=[],
                completion_patterns=[
                    "self_evaluation",
                    "activity_summary",
                    "behavioral_reflection"
                ],
                reward_estimate=40.0
            ),
            
            "bunker_key_quest": QuestObjective(
                name="bunker_key_quest",
                description="Multi-stage collaboration between Kade and Quinn for bunker access",
                priority=10,
                estimated_steps=25,
                required_items=["key_fragment"],
                required_locations=["canyon_depths", "kade_location", "quinn_location"],
                required_npcs=["Kade", "Quinn"],
                dependencies=[],
                completion_patterns=[
                    "multi_stage_coordination",
                    "fragment_collection_optimization",
                    "npc_shuttling_efficiency"
                ],
                reward_estimate=200.0
            )
        }
    
    def _initialize_npc_profiles(self) -> Dict[str, NPCProfile]:
        """Initialize NPC interaction profiles"""
        return {
            "Quinn": NPCProfile(
                name="Quinn",
                location="crash_site",
                dialogue_patterns=[
                    "component analysis requests",
                    "technical specifications",
                    "progress inquiries"
                ],
                quest_relationships=["collect_ship_components", "collect_anomalous_plant", "bunker_key_quest"],
                interaction_frequency=0,
                success_keywords=["delivered", "excellent", "perfect"],
                failure_keywords=["insufficient", "wrong", "incomplete"]
            ),
            
            "Omar": NPCProfile(
                name="Omar",
                location="engineering_bay",
                dialogue_patterns=[
                    "power system discussions",
                    "battery status updates",
                    "energy efficiency"
                ],
                quest_relationships=["collect_battery_from_generator"],
                interaction_frequency=0,
                success_keywords=["operational", "restored", "functional"],
                failure_keywords=["depleted", "failure", "malfunction"]
            ),
            
            "Mira": NPCProfile(
                name="Mira",
                location="assessment_area",
                dialogue_patterns=[
                    "psychological evaluations",
                    "behavioral assessments", 
                    "crew dynamics"
                ],
                quest_relationships=["daily_social_report", "daily_personal_report"],
                interaction_frequency=0,
                success_keywords=["insightful", "comprehensive", "valuable"],
                failure_keywords=["superficial", "inadequate", "unclear"]
            ),
            
            "Kade": NPCProfile(
                name="Kade",
                location="canyon_depths",
                dialogue_patterns=[
                    "security protocols",
                    "investigation updates",
                    "access procedures"
                ],
                quest_relationships=["bunker_key_quest"],
                interaction_frequency=0,
                success_keywords=["authorized", "cleared", "proceed"],
                failure_keywords=["denied", "insufficient", "restricted"]
            )
        }
    
    def analyze_current_situation(self, observation) -> Dict[str, Any]:
        """Analyze current situation and identify optimal quest strategy"""
        
        # Extract current context
        current_items = [item.name for item in observation.items]
        current_perception = observation.perception.environment + " " + observation.perception.objects
        action_feedback = " ".join(observation.action_log) if observation.action_log else ""
        
        # Identify available quests
        available_quests = self._identify_available_quests(current_items, current_perception, action_feedback)
        
        # Calculate quest priorities with dynamic adjustments
        quest_priorities = self._calculate_dynamic_priorities(available_quests, current_items)
        
        # Analyze competition for resources
        competition_analysis = self._analyze_resource_competition(current_perception)
        
        # Generate optimal quest sequence
        optimal_sequence = self._generate_optimal_quest_sequence(quest_priorities, competition_analysis)
        
        return {
            "available_quests": available_quests,
            "quest_priorities": quest_priorities,
            "optimal_sequence": optimal_sequence,
            "competition_analysis": competition_analysis,
            "recommended_action": self._recommend_next_action(optimal_sequence, current_items, current_perception)
        }
    
    def _identify_available_quests(self, current_items: List[str], perception: str, feedback: str) -> List[str]:
        """Aggressively identify ALL potentially available quests for maximum quest score"""
        available = []
        
        # Check for quest-related keywords in perception and feedback
        perception_lower = perception.lower()
        feedback_lower = feedback.lower()
        combined_context = perception_lower + " " + feedback_lower
        
        # SMART quest detection based on actual game environment analysis
        
        # Ship components quest - look for mechanical items
        if any(keyword in perception_lower for keyword in ["gear", "component", "mechanical", "debris", "wreckage", "scrap", "metal"]):
            available.append("collect_ship_components")
            
        # Anomalous plant quest - ENHANCED detection for berries/plants  
        if any(keyword in perception_lower for keyword in ["plant", "vegetation", "biological", "anomaly", "berries", "shrub", "flora", "thorny", "clusters"]):
            available.append("collect_anomalous_plant")
            
        # Battery quest - ENHANCED detection for power sources
        if any(keyword in perception_lower for keyword in ["generator", "battery", "power", "energy", "electrical", "charging"]):
            available.append("collect_battery_from_generator")
            
        # Daily reports - NPC interaction opportunities
        if any(keyword in perception_lower for keyword in ["mira", "assessor", "report", "agent", "character", "person"]):
            available.extend(["daily_social_report", "daily_personal_report"])
            
        # Bunker key quest - collaboration opportunities  
        if any(keyword in perception_lower for keyword in ["kade", "bunker", "key", "fragment", "quinn", "collaboration"]):
            available.append("bunker_key_quest")
        
        # SMART ADDITION: Always add easy daily quests for consistent points
        if not available:  # If no specific quests detected, assume daily reports are possible
            available.extend(["daily_social_report", "daily_personal_report"])
            
        # Remove duplicates and check dependencies
        available = list(set(available))
        return self._filter_by_dependencies(available, current_items)
    
    def _filter_by_dependencies(self, available_quests: List[str], current_items: List[str]) -> List[str]:
        """Filter quests based on dependencies and current items"""
        filtered = []
        
        for quest_name in available_quests:
            quest = self.quest_objectives.get(quest_name)
            if not quest:
                continue
                
            # Check if all dependencies are met
            dependencies_met = True
            for dep in quest.dependencies:
                if self.quest_status[dep] != QuestStatus.COMPLETED:
                    dependencies_met = False
                    break
                    
            if dependencies_met:
                filtered.append(quest_name)
                
        return filtered
    
    def _calculate_dynamic_priorities(self, available_quests: List[str], current_items: List[str]) -> Dict[str, float]:
        """Calculate dynamic quest priorities based on current situation"""
        priorities = {}
        
        for quest_name in available_quests:
            quest = self.quest_objectives.get(quest_name)
            if not quest:
                continue
                
            base_priority = quest.priority
            
            # Boost priority if we already have required items
            item_boost = 0
            for item in quest.required_items:
                if any(item.lower() in current_item.lower() for current_item in current_items):
                    item_boost += 2
                    
            # Boost based on historical success rate
            success_rate = self.memory.get_action_success_rate(f"complete_{quest_name}")
            success_boost = success_rate * 2
            
            # Penalty for recent failures
            failure_penalty = 0
            recent_attempts = self.quest_completion_history[quest_name][-5:]
            if recent_attempts:
                failure_rate = sum(1 for attempt in recent_attempts if not attempt.get("success", False)) / len(recent_attempts)
                failure_penalty = failure_rate * 3
                
            # Competition penalty
            competition_penalty = self.resource_competition_scores.get(quest_name, 0) * 1.5
            
            # Time sensitivity boost
            time_boost = 0
            if "daily" in quest_name:
                # Boost daily quests based on time of day
                current_hour = datetime.now().hour
                if 8 <= current_hour <= 18:  # Business hours
                    time_boost = 1.5
                    
            final_priority = base_priority + item_boost + success_boost - failure_penalty - competition_penalty + time_boost
            priorities[quest_name] = max(0.1, final_priority)  # Ensure minimum priority
            
        return priorities
    
    def _analyze_resource_competition(self, perception: str) -> Dict[str, float]:
        """Analyze competition for resources based on other agents in perception"""
        competition_scores = {}
        perception_lower = perception.lower()
        
        # Count mentions of other agents or competition indicators
        competition_indicators = ["agent", "miner", "competitor", "busy", "crowded", "occupied"]
        competition_count = sum(1 for indicator in competition_indicators if indicator in perception_lower)
        
        # Update competition scores for resources
        for quest_name, quest in self.quest_objectives.items():
            for item in quest.required_items:
                if item.lower() in perception_lower:
                    competition_scores[quest_name] = competition_count * 0.5
                    
        return competition_scores
    
    def _generate_optimal_quest_sequence(self, quest_priorities: Dict[str, float], competition_analysis: Dict[str, float]) -> List[str]:
        """Generate optimal quest completion sequence"""
        
        # Sort quests by adjusted priority (accounting for competition)
        adjusted_priorities = {}
        for quest_name, priority in quest_priorities.items():
            competition_penalty = competition_analysis.get(quest_name, 0)
            adjusted_priorities[quest_name] = priority - competition_penalty
            
        # Sort by adjusted priority
        sorted_quests = sorted(adjusted_priorities.items(), key=lambda x: x[1], reverse=True)
        
        # Apply quest sequencing logic
        optimal_sequence = []
        for quest_name, _ in sorted_quests:
            quest = self.quest_objectives.get(quest_name)
            if quest:
                # Check if this quest should be done in sequence with others
                if quest_name == "bunker_key_quest":
                    # Multi-stage quest should be prioritized when available
                    optimal_sequence.insert(0, quest_name)
                elif "daily" in quest_name:
                    # Daily quests should be done early
                    optimal_sequence.append(quest_name)
                else:
                    # Regular quests by priority
                    optimal_sequence.append(quest_name)
                    
        return optimal_sequence
    
    def _recommend_next_action(self, optimal_sequence: List[str], current_items: List[str], perception: str) -> Dict[str, Any]:
        """Recommend the next optimal action"""
        
        if not optimal_sequence:
            return {"action": "explore", "reason": "No quests identified, exploring for opportunities"}
            
        target_quest = optimal_sequence[0]
        quest = self.quest_objectives.get(target_quest)
        
        if not quest:
            return {"action": "explore", "reason": "Quest data unavailable"}
        
        # Check if we have required items
        missing_items = []
        for item in quest.required_items:
            if not any(item.lower() in current_item.lower() for current_item in current_items):
                missing_items.append(item)
                
        # CRITICAL FIX: Use ACTUAL game actions, not generic action names
        
        # If items are nearby in environment, COLLECT them immediately
        perception_text = perception.lower()
        if any(item_hint in perception_text for item_hint in ["berries", "generator", "gear", "component", "plant", "battery"]):
            return {
                "action": "collect",
                "parameters": {"target": "nearest_quest_item"},
                "quest": target_quest,
                "reason": f"COLLECTING quest items for {target_quest}"
            }
        
        # If NPCs are mentioned in environment, TALK to them  
        if any(npc in perception_text for npc in ["mira", "kade", "quinn", "omar", "agent"]):
            return {
                "action": "talk_to", 
                "parameters": {"target": "nearby_npc"},
                "quest": target_quest,
                "reason": f"TALKING to NPC for {target_quest}"
            }
        
        # If specific quest locations mentioned, MOVE toward them
        if any(loc in perception_text for loc in ["generator", "bunker", "crash", "engineering"]):
            direction = "north" if "north" in perception_text else "south" if "south" in perception_text else "north"
            return {
                "action": "move_in_direction",
                "parameters": {"direction": direction, "distance": 10},
                "quest": target_quest,
                "reason": f"MOVING toward quest objective for {target_quest}"
            }
        
        # Default to exploring for quest objectives
        return {
            "action": "explore_for_quest",
            "quest": target_quest,
            "reason": f"Exploring to advance {target_quest}"
        }
    
    def get_quest_strategy(self, quest_name: str) -> Optional[str]:
        """Get optimal strategy for a specific quest"""
        quest = self.quest_objectives.get(quest_name)
        if not quest:
            return None
            
        # Use memory system to get learned strategy
        learned_strategy = self.memory.get_quest_strategy(quest_name)
        if learned_strategy:
            return learned_strategy
            
        # Use best known pattern
        if quest.completion_patterns:
            return quest.completion_patterns[0]
            
        return None
    
    def update_quest_completion(self, quest_name: str, success: bool, steps_taken: int, strategy_used: str) -> None:
        """Update quest completion statistics"""
        completion_record = {
            "timestamp": datetime.now().isoformat(),
            "success": success,
            "steps_taken": steps_taken,
            "strategy_used": strategy_used,
            "quest_name": quest_name
        }
        
        self.quest_completion_history[quest_name].append(completion_record)
        
        # Update memory system
        self.memory.update_quest_knowledge(quest_name, {
            "success": success,
            "steps": steps_taken,
            "strategy": strategy_used
        })
        
        # Update quest status
        if success:
            self.quest_status[quest_name] = QuestStatus.COMPLETED
        else:
            self.quest_status[quest_name] = QuestStatus.FAILED
    
    def get_npc_interaction_strategy(self, npc_name: str, quest_context: str) -> Dict[str, Any]:
        """Get optimal NPC interaction strategy"""
        npc = self.npc_profiles.get(npc_name)
        if not npc:
            return {"strategy": "generic_interaction", "keywords": []}
        
        # Get dialogue patterns from memory
        learned_patterns = self.memory.get_npc_dialogue_patterns(npc_name)
        
        # Combine with known success keywords
        success_keywords = npc.success_keywords.copy()
        if learned_patterns:
            # Extract successful keywords from learned patterns
            for pattern in learned_patterns[-5:]:  # Recent patterns
                words = pattern.lower().split()
                success_keywords.extend([w for w in words if len(w) > 3])
        
        return {
            "strategy": "targeted_dialogue",
            "success_keywords": list(set(success_keywords)),
            "avoid_keywords": npc.failure_keywords,
            "dialogue_style": "professional" if npc_name in ["Quinn", "Omar"] else "friendly",
            "quest_context": quest_context
        }
    
    def predict_resource_locations(self, resource_name: str) -> List[Tuple[str, float]]:
        """Predict likely locations for resources based on historical data"""
        if resource_name not in self.resource_spawn_patterns:
            # Default predictions based on quest knowledge
            default_locations = {
                "gear": [("canyon_west", 0.7), ("canyon_north", 0.5), ("debris_field", 0.8)],
                "anomalous_plant": [("canyon_east", 0.6), ("biological_area", 0.9), ("strange_vegetation", 0.7)],
                "battery": [("generator_site", 0.9), ("power_station", 0.8), ("electrical_area", 0.6)],
                "key_fragment": [("canyon_depths", 0.8), ("hidden_area", 0.6), ("secure_location", 0.7)]
            }
            return default_locations.get(resource_name, [("unknown", 0.1)])
        
        # Use historical spawn data
        spawn_data = self.resource_spawn_patterns[resource_name]
        location_counts = defaultdict(int)
        
        for spawn in spawn_data[-20:]:  # Recent spawns
            location_counts[spawn["location"]] += 1
            
        total_spawns = sum(location_counts.values())
        if total_spawns == 0:
            return [("unknown", 0.1)]
        
        predictions = [(location, count/total_spawns) for location, count in location_counts.items()]
        return sorted(predictions, key=lambda x: x[1], reverse=True)
    
    def get_quest_intelligence_summary(self) -> Dict[str, Any]:
        """Get comprehensive quest intelligence summary"""
        return {
            "total_quests_known": len(self.quest_objectives),
            "quest_completion_rates": {
                quest_name: {
                    "total_attempts": len(history),
                    "success_rate": sum(1 for attempt in history if attempt.get("success", False)) / len(history) if history else 0,
                    "average_steps": sum(attempt.get("steps_taken", 0) for attempt in history) / len(history) if history else 0
                }
                for quest_name, history in self.quest_completion_history.items()
            },
            "npc_interaction_counts": {
                npc_name: profile.interaction_frequency 
                for npc_name, profile in self.npc_profiles.items()
            },
            "top_performing_strategies": self._get_top_strategies(),
            "current_quest_priorities": self.active_quest_plan
        }
    
    def _get_top_strategies(self) -> List[Dict[str, Any]]:
        """Get top performing quest strategies"""
        top_strategies = []
        
        for quest_name, history in self.quest_completion_history.items():
            successful_attempts = [attempt for attempt in history if attempt.get("success", False)]
            if not successful_attempts:
                continue
                
            # Find most successful strategy
            strategy_performance = defaultdict(list)
            for attempt in successful_attempts:
                strategy = attempt.get("strategy_used", "unknown")
                steps = attempt.get("steps_taken", 999)
                strategy_performance[strategy].append(steps)
                
            best_strategy = min(strategy_performance.items(), 
                              key=lambda x: sum(x[1])/len(x[1]) if x[1] else 999)
            
            top_strategies.append({
                "quest": quest_name,
                "strategy": best_strategy[0],
                "average_steps": sum(best_strategy[1]) / len(best_strategy[1]),
                "success_count": len(best_strategy[1])
            })
            
        return sorted(top_strategies, key=lambda x: x["success_count"], reverse=True)[:5]