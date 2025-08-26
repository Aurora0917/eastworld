# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import math
import json
import time
from typing import Dict, List, Optional, Tuple, Set, Any
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from enum import Enum
import numpy as np

@dataclass
class Position:
    x: float
    y: float
    
    def distance_to(self, other: 'Position') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def angle_to(self, other: 'Position') -> float:
        return math.atan2(other.y - self.y, other.x - self.x)

@dataclass
class NavigationNode:
    position: Position
    node_id: str
    landmark_type: str  # "resource", "npc", "structure", "waypoint"
    confidence: float
    last_visited: float
    visit_count: int
    success_rate: float  # How often actions here succeed
    
@dataclass
class PathSegment:
    start: Position
    end: Position
    estimated_time: float
    difficulty: float  # 0.0 = easy, 1.0 = very difficult
    obstacles: List[str]
    last_traversed: float

class MovementStrategy(Enum):
    DIRECT = "direct"
    WALL_FOLLOW = "wall_follow"
    SPIRAL_SEARCH = "spiral_search"
    GRID_SEARCH = "grid_search"
    MEMORY_GUIDED = "memory_guided"
    A_STAR = "a_star"

class EliteNavigationSystem:
    """
    Advanced navigation system with semantic mapping, A* pathfinding,
    and predictive movement optimization.
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # Spatial mapping
        self.landmarks = {}  # node_id -> NavigationNode
        self.semantic_map = {}  # semantic_name -> node_id
        self.path_network = defaultdict(list)  # node_id -> List[PathSegment]
        
        # Current state
        self.current_position = Position(0.0, 0.0)
        self.current_direction = "north"
        self.movement_history = deque(maxlen=100)
        
        # Navigation intelligence
        self.obstacle_memory = defaultdict(list)  # location -> obstacles
        self.movement_success_rates = defaultdict(lambda: {"success": 0, "total": 0})
        self.optimal_paths = {}  # (start, end) -> List[Position]
        
        # Exploration state
        self.unexplored_regions = set()
        self.exploration_frontier = []
        self.last_exploration_update = 0
        
        # Performance optimization
        self.direction_weights = {
            "north": 1.0, "northeast": 1.0, "east": 1.0, "southeast": 1.0,
            "south": 1.0, "southwest": 1.0, "west": 1.0, "northwest": 1.0
        }
        self.movement_patterns = defaultdict(int)
        
    def update_position_from_observation(self, observation) -> Position:
        """Update current position based on sensor data"""
        
        # Extract odometry data
        if observation.sensor and observation.sensor.odometry:
            direction, distance_str = observation.sensor.odometry[:2]
            try:
                distance = float(distance_str.replace('m', ''))
                
                # Calculate new position based on movement
                direction_angles = {
                    "north": math.pi/2, "northeast": math.pi/4, "east": 0, "southeast": -math.pi/4,
                    "south": -math.pi/2, "southwest": -3*math.pi/4, "west": math.pi, "northwest": 3*math.pi/4
                }
                
                if direction in direction_angles:
                    angle = direction_angles[direction]
                    self.current_position.x += distance * math.cos(angle)
                    self.current_position.y += distance * math.sin(angle)
                    self.current_direction = direction
                    
                    # Record movement
                    self.movement_history.append({
                        "timestamp": time.time(),
                        "from_position": Position(self.current_position.x - distance * math.cos(angle),
                                                self.current_position.y - distance * math.sin(angle)),
                        "to_position": Position(self.current_position.x, self.current_position.y),
                        "direction": direction,
                        "distance": distance
                    })
                    
            except (ValueError, IndexError):
                pass
                
        # Update landmarks based on perception
        self._update_landmarks_from_perception(observation)
        
        return self.current_position
    
    def _update_landmarks_from_perception(self, observation) -> None:
        """Update landmark database from current perception"""
        if not observation.perception:
            return
            
        perception_text = observation.perception.environment + " " + observation.perception.objects
        perception_lower = perception_text.lower()
        
        # Detect landmarks
        landmark_indicators = {
            "quinn": ("npc", 0.9),
            "omar": ("npc", 0.9), 
            "mira": ("npc", 0.9),
            "kade": ("npc", 0.9),
            "gear": ("resource", 0.7),
            "component": ("resource", 0.7),
            "plant": ("resource", 0.6),
            "generator": ("structure", 0.8),
            "bunker": ("structure", 0.9),
            "canyon": ("location", 0.5),
            "crash": ("structure", 0.8)
        }
        
        current_time = time.time()
        
        for indicator, (landmark_type, base_confidence) in landmark_indicators.items():
            if indicator in perception_lower:
                # Create or update landmark
                landmark_id = f"{indicator}_{int(self.current_position.x)}_{int(self.current_position.y)}"
                
                if landmark_id in self.landmarks:
                    # Update existing landmark
                    landmark = self.landmarks[landmark_id]
                    landmark.last_visited = current_time
                    landmark.visit_count += 1
                    landmark.confidence = min(1.0, landmark.confidence + 0.1)
                else:
                    # Create new landmark
                    self.landmarks[landmark_id] = NavigationNode(
                        position=Position(self.current_position.x, self.current_position.y),
                        node_id=landmark_id,
                        landmark_type=landmark_type,
                        confidence=base_confidence,
                        last_visited=current_time,
                        visit_count=1,
                        success_rate=0.5
                    )
                    
                # Update semantic mapping
                self.semantic_map[indicator] = landmark_id
    
    def plan_optimal_path(self, target: str, current_items: List[str] = None) -> Dict[str, Any]:
        """Plan optimal path to target using A* algorithm with semantic understanding"""
        
        # Find target landmark
        target_landmark_id = self.semantic_map.get(target.lower())
        target_position = None
        
        if target_landmark_id and target_landmark_id in self.landmarks:
            target_position = self.landmarks[target_landmark_id].position
        else:
            # Predict target location based on quest intelligence
            predicted_locations = self._predict_target_location(target)
            if predicted_locations:
                target_position = predicted_locations[0][0]  # Best prediction
        
        if not target_position:
            return {
                "strategy": MovementStrategy.SPIRAL_SEARCH,
                "reason": f"Target '{target}' location unknown, using spiral search",
                "estimated_steps": 15
            }
        
        # Calculate optimal path using A*
        path = self._calculate_astar_path(self.current_position, target_position)
        
        if not path:
            return {
                "strategy": MovementStrategy.DIRECT,
                "direction": self._calculate_direction_to_position(target_position),
                "distance": min(30, max(10, int(self.current_position.distance_to(target_position)))),
                "reason": f"Direct path to {target}",
                "estimated_steps": int(self.current_position.distance_to(target_position) / 15) + 1
            }
        
        # Convert path to movement commands
        next_position = path[1] if len(path) > 1 else path[0]
        direction = self._calculate_direction_to_position(next_position)
        distance = min(30, max(5, int(self.current_position.distance_to(next_position))))
        
        return {
            "strategy": MovementStrategy.A_STAR,
            "direction": direction,
            "distance": distance,
            "full_path": path,
            "reason": f"A* path to {target} ({len(path)} waypoints)",
            "estimated_steps": len(path)
        }
    
    def _calculate_astar_path(self, start: Position, goal: Position) -> List[Position]:
        """A* pathfinding algorithm with obstacle avoidance"""
        
        # Simple A* implementation for navigation
        open_set = [(0, start)]
        came_from = {}
        g_score = {self._position_key(start): 0}
        f_score = {self._position_key(start): start.distance_to(goal)}
        
        max_iterations = 100
        iteration = 0
        
        while open_set and iteration < max_iterations:
            iteration += 1
            current_f, current_pos = min(open_set, key=lambda x: x[0])
            open_set.remove((current_f, current_pos))
            
            if current_pos.distance_to(goal) < 5.0:  # Close enough to goal
                # Reconstruct path
                path = [current_pos]
                while self._position_key(current_pos) in came_from:
                    current_pos = came_from[self._position_key(current_pos)]
                    path.append(current_pos)
                return list(reversed(path))
            
            # Check neighbors (8-directional)
            neighbors = self._get_neighbors(current_pos)
            
            for neighbor_pos in neighbors:
                tentative_g = g_score.get(self._position_key(current_pos), float('inf')) + current_pos.distance_to(neighbor_pos)
                
                if tentative_g < g_score.get(self._position_key(neighbor_pos), float('inf')):
                    came_from[self._position_key(neighbor_pos)] = current_pos
                    g_score[self._position_key(neighbor_pos)] = tentative_g
                    f_score[self._position_key(neighbor_pos)] = tentative_g + neighbor_pos.distance_to(goal)
                    
                    if (f_score[self._position_key(neighbor_pos)], neighbor_pos) not in open_set:
                        open_set.append((f_score[self._position_key(neighbor_pos)], neighbor_pos))
        
        return []  # No path found
    
    def _get_neighbors(self, position: Position, step_size: float = 10.0) -> List[Position]:
        """Get neighboring positions for pathfinding"""
        neighbors = []
        directions = [
            (0, step_size), (step_size, step_size), (step_size, 0), (step_size, -step_size),
            (0, -step_size), (-step_size, -step_size), (-step_size, 0), (-step_size, step_size)
        ]
        
        for dx, dy in directions:
            neighbor = Position(position.x + dx, position.y + dy)
            
            # Check if position is traversable (simple obstacle avoidance)
            if self._is_position_traversable(neighbor):
                neighbors.append(neighbor)
                
        return neighbors
    
    def _is_position_traversable(self, position: Position) -> bool:
        """Check if a position is traversable (not blocked by known obstacles)"""
        
        # Check against known obstacles with more reasonable logic
        for obstacle_location, obstacles in self.obstacle_memory.items():
            if any("intense" in obs.lower() or "blocked" in obs.lower() for obs in obstacles):
                # Simple grid-based obstacle checking
                grid_x = int(position.x // 10) * 10
                grid_y = int(position.y // 10) * 10
                obstacle_key = f"{grid_x}_{grid_y}"
                
                if obstacle_location == obstacle_key:
                    return False
                    
        return True
    
    def _position_key(self, position: Position) -> str:
        """Generate hashable key for position"""
        return f"{int(position.x/5)*5}_{int(position.y/5)*5}"  # Grid-based positioning
    
    def _predict_target_location(self, target: str) -> List[Tuple[Position, float]]:
        """Predict target location based on historical data and quest intelligence"""
        
        # Use memory system to get location predictions
        predictions = []
        
        # Check memory for similar targets
        relevant_memories = self.memory.retrieve_relevant_memories(f"found {target}", limit=5)
        
        for memory_entry in relevant_memories:
            if memory_entry.location_context:
                # Extract approximate position from memory
                # This is simplified - in reality you'd parse coordinates from memory
                predicted_pos = Position(
                    self.current_position.x + np.random.normal(0, 20),
                    self.current_position.y + np.random.normal(0, 20)
                )
                confidence = memory_entry.importance
                predictions.append((predicted_pos, confidence))
        
        # Add default predictions based on target type
        default_predictions = {
            "quinn": [(Position(0, 0), 0.6)],  # Crash site
            "omar": [(Position(20, 0), 0.6)],  # Engineering bay
            "mira": [(Position(-10, 10), 0.6)],  # Assessment area
            "kade": [(Position(0, -30), 0.7)],  # Canyon depths
            "gear": [(Position(-15, -15), 0.5), (Position(15, -15), 0.5)],  # Canyon areas
            "generator": [(Position(25, -20), 0.7)]  # Power area
        }
        
        target_lower = target.lower()
        for key, pos_list in default_predictions.items():
            if key in target_lower:
                predictions.extend(pos_list)
                break
        
        return sorted(predictions, key=lambda x: x[1], reverse=True)
    
    def _calculate_direction_to_position(self, target_position: Position) -> str:
        """Calculate direction to move toward target position"""
        angle = self.current_position.angle_to(target_position)
        
        # Convert angle to direction
        angle_degrees = math.degrees(angle)
        
        # Normalize to 0-360
        if angle_degrees < 0:
            angle_degrees += 360
            
        # Map to 8 directions
        if 22.5 <= angle_degrees < 67.5:
            return "northeast"
        elif 67.5 <= angle_degrees < 112.5:
            return "north"
        elif 112.5 <= angle_degrees < 157.5:
            return "northwest"
        elif 157.5 <= angle_degrees < 202.5:
            return "west"
        elif 202.5 <= angle_degrees < 247.5:
            return "southwest"
        elif 247.5 <= angle_degrees < 292.5:
            return "south"
        elif 292.5 <= angle_degrees < 337.5:
            return "southeast"
        else:
            return "east"
    
    def optimize_exploration_strategy(self, observation) -> Dict[str, Any]:
        """Optimize exploration strategy based on current knowledge"""
        
        # Analyze LiDAR data for optimal exploration direction
        lidar_analysis = self._analyze_lidar_data(observation.sensor.lidar if observation.sensor else [])
        
        # Check if we're in unexplored territory
        current_grid = self._get_grid_cell(self.current_position)
        
        if current_grid not in self.unexplored_regions:
            # Add to explored regions
            self.unexplored_regions.add(current_grid)
        
        # Find best exploration direction
        exploration_candidates = []
        
        for direction, weight in lidar_analysis.items():
            if weight > 0.3:  # Passable direction
                # Calculate exploration value
                exploration_value = self._calculate_exploration_value(direction)
                exploration_candidates.append((direction, weight * exploration_value))
        
        if exploration_candidates:
            best_direction, score = max(exploration_candidates, key=lambda x: x[1])
            distance = self._calculate_optimal_movement_distance(best_direction, lidar_analysis[best_direction])
            
            return {
                "strategy": MovementStrategy.MEMORY_GUIDED,
                "direction": best_direction,
                "distance": distance,
                "reason": f"Memory-guided exploration (score: {score:.2f})",
                "estimated_steps": 1
            }
        
        # Fallback to wall following if no clear paths
        return {
            "strategy": MovementStrategy.WALL_FOLLOW,
            "direction": self._get_wall_follow_direction(lidar_analysis),
            "distance": 15,
            "reason": "Wall following exploration",
            "estimated_steps": 1
        }
    
    def _analyze_lidar_data(self, lidar_data: List[Tuple[str, ...]]) -> Dict[str, float]:
        """Analyze LiDAR data to determine movement weights"""
        weights = {
            "north": 0.0, "northeast": 0.0, "east": 0.0, "southeast": 0.0,
            "south": 0.0, "southwest": 0.0, "west": 0.0, "northwest": 0.0
        }
        
        for reading in lidar_data:
            if len(reading) >= 3:
                direction, distance_str, intensity = reading[:3]
                
                try:
                    distance = float(distance_str.replace('m', ''))
                    
                    # Calculate weight based on distance and intensity
                    weight = 0.0
                    if intensity == "weak":
                        weight = min(1.0, distance / 50.0)
                    elif intensity == "moderate": 
                        weight = min(0.7, distance / 50.0)
                    elif intensity == "strong":
                        weight = min(0.3, distance / 50.0)
                    elif intensity == "intense":
                        weight = 0.0  # Blocked
                        
                    if direction in weights:
                        weights[direction] = weight
                        
                except ValueError:
                    continue
        
        return weights
    
    def _calculate_exploration_value(self, direction: str) -> float:
        """Calculate exploration value for a direction"""
        
        # Base exploration value - BOOSTED for competitive edge
        base_value = 2.0  # INCREASED from 1.0 for higher Explorer scores
        
        # Reduce value for recently explored directions
        recent_movements = list(self.movement_history)[-10:]
        direction_frequency = sum(1 for move in recent_movements if move["direction"] == direction)
        frequency_penalty = direction_frequency * 0.2
        
        # Increase value for directions we haven't moved in - ENHANCED
        if direction not in [move["direction"] for move in recent_movements]:
            base_value += 0.5  # INCREASED bonus for new directions
            
        # Adjust based on historical success in this direction
        success_rate = self.movement_success_rates[direction]
        if success_rate["total"] > 0:
            success_bonus = (success_rate["success"] / success_rate["total"]) * 0.2
            base_value += success_bonus
        
        return max(0.1, base_value - frequency_penalty)
    
    def _calculate_optimal_movement_distance(self, direction: str, clearance: float) -> int:
        """Calculate optimal movement distance based on clearance and strategy"""
        
        base_distance = 15
        
        # Adjust based on clearance
        if clearance > 0.8:
            base_distance = 25  # Long moves in open areas
        elif clearance > 0.5:
            base_distance = 20  # Medium moves
        else:
            base_distance = 10  # Short moves in tight spaces
        
        # Add randomization to avoid predictable patterns
        import random
        variation = random.randint(-3, 3)
        
        return max(5, min(30, base_distance + variation))
    
    def _get_wall_follow_direction(self, lidar_weights: Dict[str, float]) -> str:
        """Get direction for wall following strategy"""
        
        # Simple wall following: try right turn, then forward, then left turn
        direction_order = ["east", "north", "west", "south"] if self.current_direction == "north" else \
                         ["south", "east", "north", "west"] if self.current_direction == "east" else \
                         ["west", "south", "east", "north"] if self.current_direction == "south" else \
                         ["north", "west", "south", "east"]
        
        for direction in direction_order:
            if lidar_weights.get(direction, 0) > 0.3:
                return direction
        
        # If no good options, try any passable direction
        for direction, weight in lidar_weights.items():
            if weight > 0.1:
                return direction
                
        return "north"  # Default fallback
    
    def _get_grid_cell(self, position: Position) -> str:
        """Get grid cell identifier for position"""
        grid_size = 25  # 25-unit grid cells
        grid_x = int(position.x // grid_size)
        grid_y = int(position.y // grid_size)
        return f"grid_{grid_x}_{grid_y}"
    
    def update_movement_success(self, direction: str, distance: int, success: bool) -> None:
        """Update movement success statistics"""
        self.movement_success_rates[direction]["total"] += 1
        if success:
            self.movement_success_rates[direction]["success"] += 1
            
        # Update direction weights based on success
        if success:
            self.direction_weights[direction] = min(2.0, self.direction_weights[direction] + 0.1)
        else:
            self.direction_weights[direction] = max(0.1, self.direction_weights[direction] - 0.2)
    
    def get_semantic_location(self, semantic_name: str) -> Optional[Position]:
        """Get position of a semantic location"""
        landmark_id = self.semantic_map.get(semantic_name.lower())
        if landmark_id and landmark_id in self.landmarks:
            return self.landmarks[landmark_id].position
        return None
    
    def add_semantic_location(self, semantic_name: str, position: Position) -> None:
        """Add a semantic location to the map"""
        landmark_id = f"semantic_{semantic_name}_{int(time.time())}"
        
        self.landmarks[landmark_id] = NavigationNode(
            position=position,
            node_id=landmark_id,
            landmark_type="semantic",
            confidence=0.8,
            last_visited=time.time(),
            visit_count=1,
            success_rate=0.5
        )
        
        self.semantic_map[semantic_name.lower()] = landmark_id
    
    def get_navigation_intelligence_summary(self) -> Dict[str, Any]:
        """Get comprehensive navigation intelligence summary"""
        return {
            "current_position": asdict(self.current_position),
            "landmarks_discovered": len(self.landmarks),
            "semantic_locations": len(self.semantic_map),
            "total_distance_traveled": sum(
                move.get("distance", 0) for move in self.movement_history
            ),
            "movement_success_rates": {
                direction: {
                    "success_rate": stats["success"] / stats["total"] if stats["total"] > 0 else 0,
                    "total_attempts": stats["total"]
                }
                for direction, stats in self.movement_success_rates.items()
                if stats["total"] > 0
            },
            "exploration_coverage": len(self.unexplored_regions),
            "optimal_paths_cached": len(self.optimal_paths)
        }