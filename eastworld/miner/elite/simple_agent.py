# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

"""
PRODUCTION-READY ELITE AGENT - Simplified for reliability and performance
This version focuses on proven strategies with minimal dependencies.
"""

import json
import time
import random
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque

import bittensor as bt

from eastworld.base.miner import BaseMinerNeuron
from eastworld.protocol import Observation


class SimpleEliteAgent(BaseMinerNeuron):
    """
    Simplified Elite Agent - Production-ready implementation focusing on:
    1. Quest completion optimization (70% score weight)
    2. Reliable action selection
    3. Memory-based learning
    4. Competitive timing
    5. Error handling and fallbacks
    """
    
    def __init__(self, config=None):
        super(SimpleEliteAgent, self).__init__(config=config)
        
        bt.logging.info("🚀 INITIALIZING SIMPLE ELITE AGENT")
        
        # Core memory systems
        self.quest_memory = defaultdict(list)  # Quest success/failure tracking
        self.action_memory = defaultdict(lambda: {"success": 0, "total": 0})
        self.location_memory = defaultdict(int)  # Location visit counts
        self.npc_memory = defaultdict(list)  # NPC interaction patterns
        
        # Performance tracking
        self.stats = {
            "requests": 0,
            "successes": 0,
            "quest_completions": 0,
            "start_time": time.time()
        }
        
        # Quest prioritization (based on 70% quest weight)
        self.quest_priorities = {
            "bunker": 10,     # Bunker key quest - highest value
            "battery": 9,     # Battery collection
            "component": 8,   # Ship components  
            "gear": 8,        # Ship gears
            "plant": 7,       # Anomalous plant
            "social": 6,      # Daily social report
            "personal": 5     # Daily personal report
        }
        
        # Simple strategy state
        self.current_strategy = "quest_focused"
        self.last_action = None
        self.exploration_direction = "north"
        
        bt.logging.success("✅ Simple Elite Agent Ready!")
    
    async def forward(self, synapse: Observation) -> Observation:
        """Main decision-making function"""
        start_time = time.time()
        self.stats["requests"] += 1
        
        try:
            bt.logging.info(f"🎯 Processing request #{self.stats['requests']}")
            
            # Update memory with feedback
            self._update_memory_with_feedback(synapse)
            
            # Analyze current situation
            situation = self._analyze_situation(synapse)
            
            # Select optimal action
            action = self._select_optimal_action(situation, synapse)
            
            # Apply action to synapse
            synapse.action = [action]
            
            # Update statistics
            execution_time = time.time() - start_time
            self.stats["successes"] += 1
            
            bt.logging.info(f"✅ Action selected: {action['name']} in {execution_time:.2f}s")
            
            return synapse
            
        except Exception as e:
            bt.logging.error(f"❌ Error in simple elite agent: {str(e)}")
            
            # Emergency fallback
            synapse.action = [{
                "name": "move_in_direction",
                "arguments": {"direction": "north", "distance": 15}
            }]
            
            return synapse
    
    def _update_memory_with_feedback(self, synapse: Observation) -> None:
        """Update memory with action feedback"""
        
        if synapse.action_log and self.last_action:
            feedback = " ".join(synapse.action_log).lower()
            
            # Determine success
            success_indicators = ["success", "completed", "found", "collected", "delivered"]
            failure_indicators = ["failed", "error", "impossible", "blocked", "not found"]
            
            success = any(ind in feedback for ind in success_indicators)
            failure = any(ind in feedback for ind in failure_indicators)
            
            if success or failure:
                # Update action memory
                self.action_memory[self.last_action]["total"] += 1
                if success:
                    self.action_memory[self.last_action]["success"] += 1
                
                # Update quest memory if quest-related
                for quest_type in self.quest_priorities.keys():
                    if quest_type in feedback:
                        self.quest_memory[quest_type].append({
                            "timestamp": datetime.now().isoformat(),
                            "success": success,
                            "action": self.last_action,
                            "feedback": feedback[:200]
                        })
                        break
    
    def _analyze_situation(self, synapse: Observation) -> Dict[str, Any]:
        """Analyze current situation for decision making"""
        
        situation = {
            "inventory": [item.name for item in synapse.items],
            "available_actions": [act["function"]["name"] for act in synapse.action_space],
            "environment": "",
            "objects": "",
            "npcs_present": [],
            "resources_present": [],
            "quest_opportunities": []
        }
        
        if synapse.perception:
            situation["environment"] = synapse.perception.environment
            situation["objects"] = synapse.perception.objects
            
            perception_text = (situation["environment"] + " " + situation["objects"]).lower()
            
            # Detect NPCs
            npc_names = ["quinn", "omar", "mira", "kade"]
            situation["npcs_present"] = [npc for npc in npc_names if npc in perception_text]
            
            # Detect resources
            resource_names = ["gear", "component", "plant", "battery", "fragment", "key"]
            situation["resources_present"] = [res for res in resource_names if res in perception_text]
            
            # Identify quest opportunities
            situation["quest_opportunities"] = self._identify_quest_opportunities(
                situation["npcs_present"], 
                situation["resources_present"], 
                situation["inventory"]
            )
        
        return situation
    
    def _identify_quest_opportunities(self, npcs: List[str], resources: List[str], 
                                   inventory: List[str]) -> List[Dict[str, Any]]:
        """Identify available quest opportunities"""
        
        opportunities = []
        
        # Quest mapping based on game knowledge
        quest_mappings = {
            "bunker": {
                "npcs": ["kade", "quinn"],
                "resources": ["fragment", "key"],
                "priority": 10,
                "description": "Bunker key fragment quest"
            },
            "battery": {
                "npcs": ["omar"],
                "resources": ["battery", "generator"],
                "priority": 9,
                "description": "Battery collection quest"
            },
            "component": {
                "npcs": ["quinn"],
                "resources": ["gear", "component"],
                "priority": 8,
                "description": "Ship component collection"
            },
            "plant": {
                "npcs": ["quinn"],
                "resources": ["plant"],
                "priority": 7,
                "description": "Anomalous plant collection"
            },
            "social": {
                "npcs": ["mira"],
                "resources": [],
                "priority": 6,
                "description": "Daily social report"
            }
        }
        
        for quest_type, quest_data in quest_mappings.items():
            # Check if quest NPCs are present
            if any(npc in npcs for npc in quest_data["npcs"]):
                # Check if we have required resources or they're available
                has_resources = any(res in inventory for res in quest_data["resources"])
                sees_resources = any(res in resources for res in quest_data["resources"])
                
                if has_resources or sees_resources or not quest_data["resources"]:
                    opportunities.append({
                        "type": quest_type,
                        "priority": quest_data["priority"],
                        "description": quest_data["description"],
                        "can_complete": has_resources or not quest_data["resources"],
                        "needs_collection": sees_resources and not has_resources
                    })
        
        return sorted(opportunities, key=lambda x: x["priority"], reverse=True)
    
    def _select_optimal_action(self, situation: Dict[str, Any], synapse: Observation) -> Dict[str, str]:
        """Select the optimal action based on situation analysis"""
        
        available_actions = situation["available_actions"]
        
        # Priority 1: Complete quests if possible
        for opportunity in situation["quest_opportunities"]:
            if opportunity["can_complete"] and situation["npcs_present"]:
                if "talk_to" in available_actions:
                    self.last_action = "talk_to_npc"
                    return {
                        "name": "talk_to",
                        "arguments": {
                            "target": situation["npcs_present"][0],
                            "message": f"I'm here to help with {opportunity['description']}"
                        }
                    }
        
        # Priority 2: Collect resources for quests
        if situation["resources_present"]:
            if "collect" in available_actions:
                resource = situation["resources_present"][0]
                self.last_action = "collect_resource"
                return {
                    "name": "collect",
                    "arguments": {"target": resource}
                }
        
        # Priority 3: Move towards quest objectives
        if situation["quest_opportunities"]:
            target_quest = situation["quest_opportunities"][0]
            if target_quest["needs_collection"]:
                # Search for resources
                direction = self._get_search_direction(synapse)
                self.last_action = "search_for_resources"
                return {
                    "name": "move_in_direction",
                    "arguments": {"direction": direction, "distance": 20}
                }
        
        # Priority 4: Explore intelligently
        direction = self._get_exploration_direction(synapse)
        distance = random.randint(15, 25)  # Variable distance
        
        self.last_action = "explore"
        return {
            "name": "move_in_direction",
            "arguments": {"direction": direction, "distance": distance}
        }
    
    def _get_search_direction(self, synapse: Observation) -> str:
        """Get direction for resource searching"""
        
        # Use LiDAR data to avoid obstacles
        if synapse.sensor and synapse.sensor.lidar:
            directions = ["north", "northeast", "east", "southeast", 
                         "south", "southwest", "west", "northwest"]
            
            # Calculate weights based on LiDAR
            weights = {}
            for reading in synapse.sensor.lidar:
                if len(reading) >= 3:
                    direction, distance_str, intensity = reading[:3]
                    try:
                        distance = float(distance_str.replace('m', ''))
                        if intensity == "weak":
                            weights[direction] = distance / 50.0
                        elif intensity == "moderate":
                            weights[direction] = distance / 70.0
                        else:
                            weights[direction] = 0.1
                    except:
                        weights[direction] = 0.1
            
            # Choose direction with best clearance
            if weights:
                best_direction = max(weights.items(), key=lambda x: x[1])[0]
                return best_direction
        
        # Fallback to systematic exploration
        directions = ["north", "east", "south", "west"]
        return random.choice(directions)
    
    def _get_exploration_direction(self, synapse: Observation) -> str:
        """Get direction for general exploration"""
        
        # Simple strategy: avoid going backwards, prefer less visited areas
        directions = ["north", "northeast", "east", "southeast", 
                     "south", "southwest", "west", "northwest"]
        
        # Get current direction from odometry
        current_direction = "north"
        if synapse.sensor and synapse.sensor.odometry:
            current_direction = synapse.sensor.odometry[0]
        
        # Avoid opposite direction
        opposite_map = {
            "north": "south", "south": "north", "east": "west", "west": "east",
            "northeast": "southwest", "southwest": "northeast",
            "northwest": "southeast", "southeast": "northwest"
        }
        
        avoid_direction = opposite_map.get(current_direction, "south")
        preferred_directions = [d for d in directions if d != avoid_direction]
        
        # Use LiDAR if available
        if synapse.sensor and synapse.sensor.lidar:
            weights = {}
            for reading in synapse.sensor.lidar:
                if len(reading) >= 3:
                    direction, distance_str, intensity = reading[:3]
                    if direction in preferred_directions:
                        try:
                            distance = float(distance_str.replace('m', ''))
                            if intensity == "weak":
                                weights[direction] = 1.0
                            elif intensity == "moderate":
                                weights[direction] = 0.7
                            else:
                                weights[direction] = 0.2
                        except:
                            weights[direction] = 0.1
            
            if weights:
                # Weighted random selection
                choices = list(weights.keys())
                weight_values = list(weights.values())
                return random.choices(choices, weights=weight_values)[0]
        
        return random.choice(preferred_directions)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        
        uptime = time.time() - self.stats["start_time"]
        success_rate = self.stats["successes"] / max(1, self.stats["requests"])
        
        return {
            "uptime_minutes": uptime / 60,
            "total_requests": self.stats["requests"],
            "success_rate": success_rate,
            "quest_completions": self.stats["quest_completions"],
            "requests_per_minute": self.stats["requests"] / max(1, uptime / 60),
            "top_actions": [
                (action, data["success"] / max(1, data["total"]))
                for action, data in self.action_memory.items()
                if data["total"] > 0
            ][:5]
        }