# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import json
import time
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
import numpy as np

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    import warnings
    warnings.warn("ChromaDB not available, using fallback memory system")

@dataclass
class MemoryEntry:
    timestamp: datetime
    content: str
    memory_type: str  # episodic, semantic, working
    importance: float
    tags: List[str]
    quest_context: Optional[str] = None
    location_context: Optional[str] = None
    success_rate: float = 0.0

@dataclass  
class QuestKnowledge:
    quest_name: str
    completion_count: int
    average_steps: float
    success_patterns: List[str]
    failure_patterns: List[str]
    optimal_strategy: str
    npc_dialogue_patterns: Dict[str, List[str]]
    resource_locations: List[Tuple[str, float]]  # location, confidence
    last_updated: datetime

class AdvancedMemorySystem:
    """
    Sophisticated memory system with episodic, semantic, and working memory.
    Uses ChromaDB for vector storage and retrieval when available.
    """
    
    def __init__(self, memory_dir: str = "elite_memory", use_chromadb: bool = True):
        self.memory_dir = memory_dir
        self.use_chromadb = use_chromadb and CHROMADB_AVAILABLE
        
        # Core memory stores
        self.episodic_memory = deque(maxlen=2000)  # Recent experiences
        self.semantic_memory = {}  # Learned knowledge
        self.working_memory = {}  # Active context
        self.quest_knowledge = {}  # Quest-specific insights
        
        # Performance tracking
        self.action_success_rates = defaultdict(lambda: {"success": 0, "total": 0})
        self.location_visit_counts = defaultdict(int)
        self.npc_interaction_history = defaultdict(list)
        
        # Initialize ChromaDB if available
        if self.use_chromadb:
            try:
                self.chroma_client = chromadb.PersistentClient(path=f"./{memory_dir}/chroma")
                self.episodic_collection = self._get_or_create_collection("episodic")
                self.semantic_collection = self._get_or_create_collection("semantic")
            except Exception as e:
                print(f"ChromaDB initialization failed: {e}, falling back to basic memory")
                self.use_chromadb = False
        
        # Load existing memory
        self._load_memory()
    
    def _get_or_create_collection(self, name: str):
        """Get or create ChromaDB collection"""
        try:
            return self.chroma_client.get_collection(name)
        except:
            return self.chroma_client.create_collection(name)
    
    def store_episodic_memory(self, content: str, tags: List[str], 
                            quest_context: Optional[str] = None,
                            location_context: Optional[str] = None,
                            importance: float = 0.5) -> None:
        """Store episodic memory with context"""
        entry = MemoryEntry(
            timestamp=datetime.now(),
            content=content,
            memory_type="episodic",
            importance=importance,
            tags=tags,
            quest_context=quest_context,
            location_context=location_context
        )
        
        self.episodic_memory.append(entry)
        
        if self.use_chromadb:
            try:
                self.episodic_collection.add(
                    documents=[content],
                    metadatas=[{
                        "timestamp": entry.timestamp.isoformat(),
                        "tags": ",".join(tags),
                        "quest_context": quest_context or "",
                        "location_context": location_context or "",
                        "importance": importance
                    }],
                    ids=[f"episodic_{int(time.time())}_{hash(content) % 10000}"]
                )
            except Exception as e:
                print(f"ChromaDB storage error: {e}")
    
    def store_semantic_knowledge(self, key: str, knowledge: Dict[str, Any]) -> None:
        """Store semantic knowledge"""
        self.semantic_memory[key] = {
            "content": knowledge,
            "last_updated": datetime.now(),
            "access_count": self.semantic_memory.get(key, {}).get("access_count", 0) + 1
        }
        
        if self.use_chromadb:
            try:
                content = json.dumps(knowledge)
                self.semantic_collection.upsert(
                    documents=[content],
                    metadatas=[{
                        "key": key,
                        "last_updated": datetime.now().isoformat(),
                        "knowledge_type": "semantic"
                    }],
                    ids=[f"semantic_{key}"]
                )
            except Exception as e:
                print(f"ChromaDB semantic storage error: {e}")
    
    def update_quest_knowledge(self, quest_name: str, completion_result: Dict[str, Any]) -> None:
        """Update quest-specific knowledge"""
        if quest_name not in self.quest_knowledge:
            self.quest_knowledge[quest_name] = QuestKnowledge(
                quest_name=quest_name,
                completion_count=0,
                average_steps=0.0,
                success_patterns=[],
                failure_patterns=[],
                optimal_strategy="",
                npc_dialogue_patterns={},
                resource_locations=[],
                last_updated=datetime.now()
            )
        
        quest_data = self.quest_knowledge[quest_name]
        quest_data.completion_count += 1
        quest_data.last_updated = datetime.now()
        
        # Update average steps
        if completion_result.get("success", False):
            steps = completion_result.get("steps", 0)
            if quest_data.average_steps == 0:
                quest_data.average_steps = steps
            else:
                quest_data.average_steps = (quest_data.average_steps + steps) / 2
        
        # Store patterns
        if completion_result.get("success", False):
            pattern = completion_result.get("strategy", "")
            if pattern and pattern not in quest_data.success_patterns:
                quest_data.success_patterns.append(pattern)
                quest_data.optimal_strategy = pattern  # Use latest successful strategy
        else:
            pattern = completion_result.get("strategy", "")
            if pattern and pattern not in quest_data.failure_patterns:
                quest_data.failure_patterns.append(pattern)
    
    def update_action_performance(self, action: str, success: bool) -> None:
        """Track action success rates"""
        self.action_success_rates[action]["total"] += 1
        if success:
            self.action_success_rates[action]["success"] += 1
    
    def get_action_success_rate(self, action: str) -> float:
        """Get success rate for an action"""
        stats = self.action_success_rates[action]
        if stats["total"] == 0:
            return 0.5  # Default assumption
        return stats["success"] / stats["total"]
    
    def record_location_visit(self, location: str) -> None:
        """Record location visit"""
        self.location_visit_counts[location] += 1
    
    def get_location_familiarity(self, location: str) -> int:
        """Get how familiar we are with a location"""
        return self.location_visit_counts[location]
    
    def store_npc_interaction(self, npc_name: str, dialogue: str, response: str) -> None:
        """Store NPC interaction patterns"""
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "dialogue": dialogue,
            "response": response
        }
        self.npc_interaction_history[npc_name].append(interaction)
        
        # Keep only recent interactions
        if len(self.npc_interaction_history[npc_name]) > 50:
            self.npc_interaction_history[npc_name] = self.npc_interaction_history[npc_name][-25:]
    
    def retrieve_relevant_memories(self, query: str, memory_type: str = "all", 
                                 limit: int = 10) -> List[MemoryEntry]:
        """Retrieve relevant memories using semantic search"""
        if self.use_chromadb and memory_type in ["episodic", "all"]:
            try:
                results = self.episodic_collection.query(
                    query_texts=[query],
                    n_results=min(limit, len(self.episodic_memory))
                )
                
                # Convert ChromaDB results to MemoryEntry objects
                memories = []
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results["metadatas"][0][i]
                    memories.append(MemoryEntry(
                        timestamp=datetime.fromisoformat(metadata["timestamp"]),
                        content=doc,
                        memory_type="episodic",
                        importance=metadata.get("importance", 0.5),
                        tags=metadata.get("tags", "").split(",") if metadata.get("tags") else [],
                        quest_context=metadata.get("quest_context") or None,
                        location_context=metadata.get("location_context") or None
                    ))
                return memories
            except Exception as e:
                print(f"ChromaDB retrieval error: {e}")
        
        # Fallback to simple text matching
        relevant = []
        query_lower = query.lower()
        
        for entry in list(self.episodic_memory):
            if query_lower in entry.content.lower():
                relevant.append(entry)
                if len(relevant) >= limit:
                    break
        
        return relevant
    
    def get_quest_strategy(self, quest_name: str) -> Optional[str]:
        """Get optimal strategy for a quest"""
        quest_data = self.quest_knowledge.get(quest_name)
        if quest_data and quest_data.optimal_strategy:
            return quest_data.optimal_strategy
        return None
    
    def get_npc_dialogue_patterns(self, npc_name: str) -> List[str]:
        """Get common dialogue patterns for an NPC"""
        interactions = self.npc_interaction_history.get(npc_name, [])
        if not interactions:
            return []
        
        # Extract common response patterns
        responses = [interaction["response"] for interaction in interactions[-10:]]
        return responses
    
    def get_working_context(self, key: str) -> Any:
        """Get working memory context"""
        return self.working_memory.get(key)
    
    def set_working_context(self, key: str, value: Any) -> None:
        """Set working memory context"""
        self.working_memory[key] = value
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get comprehensive memory summary"""
        return {
            "episodic_count": len(self.episodic_memory),
            "semantic_count": len(self.semantic_memory),
            "quest_knowledge_count": len(self.quest_knowledge),
            "action_types_tracked": len(self.action_success_rates),
            "locations_visited": len(self.location_visit_counts),
            "npcs_interacted": len(self.npc_interaction_history),
            "top_actions": sorted(
                [(action, stats["success"]/stats["total"] if stats["total"] > 0 else 0) 
                 for action, stats in self.action_success_rates.items()],
                key=lambda x: x[1], reverse=True
            )[:5],
            "most_visited_locations": sorted(
                self.location_visit_counts.items(),
                key=lambda x: x[1], reverse=True
            )[:5]
        }
    
    def _load_memory(self) -> None:
        """Load existing memory from disk"""
        try:
            import os
            os.makedirs(self.memory_dir, exist_ok=True)
            
            # Load quest knowledge
            quest_file = f"{self.memory_dir}/quest_knowledge.json"
            if os.path.exists(quest_file):
                with open(quest_file, 'r') as f:
                    data = json.load(f)
                    for quest_name, quest_data in data.items():
                        self.quest_knowledge[quest_name] = QuestKnowledge(**quest_data)
            
            # Load action performance
            action_file = f"{self.memory_dir}/action_performance.json"
            if os.path.exists(action_file):
                with open(action_file, 'r') as f:
                    self.action_success_rates.update(json.load(f))
            
            # Load location data
            location_file = f"{self.memory_dir}/locations.json"
            if os.path.exists(location_file):
                with open(location_file, 'r') as f:
                    self.location_visit_counts.update(json.load(f))
                    
        except Exception as e:
            print(f"Memory loading error: {e}")
    
    def save_memory(self) -> None:
        """Save memory to disk"""
        try:
            import os
            os.makedirs(self.memory_dir, exist_ok=True)
            
            # Save quest knowledge
            quest_file = f"{self.memory_dir}/quest_knowledge.json"
            with open(quest_file, 'w') as f:
                quest_data = {}
                for quest_name, quest_obj in self.quest_knowledge.items():
                    quest_dict = asdict(quest_obj)
                    quest_dict['last_updated'] = quest_dict['last_updated'].isoformat()
                    quest_data[quest_name] = quest_dict
                json.dump(quest_data, f, indent=2)
            
            # Save action performance
            action_file = f"{self.memory_dir}/action_performance.json"
            with open(action_file, 'w') as f:
                json.dump(dict(self.action_success_rates), f, indent=2)
            
            # Save location data
            location_file = f"{self.memory_dir}/locations.json"
            with open(location_file, 'w') as f:
                json.dump(dict(self.location_visit_counts), f, indent=2)
                
        except Exception as e:
            print(f"Memory saving error: {e}")
    
    def cleanup_old_memories(self, days_old: int = 7) -> None:
        """Clean up old memories to maintain performance"""
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        # Clean episodic memory
        self.episodic_memory = deque([
            entry for entry in self.episodic_memory 
            if entry.timestamp > cutoff_date or entry.importance > 0.8
        ], maxlen=2000)
        
        # Clean NPC interactions
        for npc_name in list(self.npc_interaction_history.keys()):
            interactions = self.npc_interaction_history[npc_name]
            recent_interactions = [
                interaction for interaction in interactions
                if datetime.fromisoformat(interaction["timestamp"]) > cutoff_date
            ]
            if recent_interactions:
                self.npc_interaction_history[npc_name] = recent_interactions
            else:
                del self.npc_interaction_history[npc_name]