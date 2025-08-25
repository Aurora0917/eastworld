# The MIT License (MIT)
# Copyright © 2025 Elite Miner Implementation

import json
import time
import asyncio
import traceback
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from enum import Enum
import logging

class ErrorSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RecoveryStrategy(Enum):
    RETRY = "retry"
    FALLBACK = "fallback"
    RESET = "reset"
    EMERGENCY = "emergency"

@dataclass
class ErrorRecord:
    timestamp: datetime
    error_type: str
    severity: ErrorSeverity
    context: Dict[str, Any]
    recovery_action: str
    success: bool
    recovery_time: float

@dataclass
class CircuitBreakerConfig:
    failure_threshold: int
    recovery_timeout: int
    half_open_max_calls: int

class CircuitBreakerState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class ReliabilitySystem:
    """
    Advanced reliability and error handling system that ensures maximum uptime
    and graceful recovery from failures.
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        
        # Error tracking
        self.error_history = deque(maxlen=1000)
        self.error_patterns = defaultdict(list)
        self.recovery_strategies = {}
        
        # Circuit breakers for external services
        self.circuit_breakers = {}
        self.circuit_breaker_configs = {
            "llm_service": CircuitBreakerConfig(5, 60, 3),
            "eastworld_api": CircuitBreakerConfig(3, 30, 2),
            "memory_system": CircuitBreakerConfig(10, 120, 5)
        }
        
        # Health monitoring
        self.health_metrics = {
            "uptime_start": datetime.now(),
            "total_requests": 0,
            "successful_requests": 0,
            "error_count": 0,
            "avg_response_time": 0.0,
            "memory_usage": 0.0,
            "last_health_check": datetime.now()
        }
        
        # Backup systems
        self.backup_strategies = {}
        self.fallback_responses = {}
        self.emergency_protocols = {}
        
        # Performance monitoring
        self.performance_thresholds = {
            "max_response_time": 20.0,  # seconds
            "max_memory_usage": 1024,   # MB
            "min_success_rate": 0.8,    # 80%
            "max_error_rate": 0.1       # 10%
        }
        
        # Initialize reliability components
        self._initialize_recovery_strategies()
        self._initialize_circuit_breakers()
        self._initialize_backup_systems()
        
    def _initialize_recovery_strategies(self) -> None:
        """Initialize recovery strategies for different error types"""
        
        self.recovery_strategies = {
            "llm_timeout": {
                "strategy": RecoveryStrategy.FALLBACK,
                "actions": ["use_cached_response", "use_simpler_model", "use_backup_logic"],
                "max_retries": 2,
                "timeout": 5.0
            },
            
            "llm_rate_limit": {
                "strategy": RecoveryStrategy.RETRY,
                "actions": ["exponential_backoff", "switch_model", "queue_request"],
                "max_retries": 5,
                "timeout": 60.0
            },
            
            "network_error": {
                "strategy": RecoveryStrategy.RETRY,
                "actions": ["retry_with_backoff", "check_connection", "use_cached_data"],
                "max_retries": 3,
                "timeout": 10.0
            },
            
            "memory_error": {
                "strategy": RecoveryStrategy.RESET,
                "actions": ["clear_cache", "garbage_collect", "restart_subsystem"],
                "max_retries": 1,
                "timeout": 30.0
            },
            
            "quest_failure": {
                "strategy": RecoveryStrategy.FALLBACK,
                "actions": ["alternative_quest", "exploration_mode", "resource_collection"],
                "max_retries": 2,
                "timeout": 15.0
            },
            
            "navigation_error": {
                "strategy": RecoveryStrategy.FALLBACK,
                "actions": ["random_walk", "wall_following", "return_to_known_location"],
                "max_retries": 3,
                "timeout": 10.0
            },
            
            "critical_failure": {
                "strategy": RecoveryStrategy.EMERGENCY,
                "actions": ["safe_mode", "minimal_functionality", "alert_monitoring"],
                "max_retries": 0,
                "timeout": 0.0
            }
        }
    
    def _initialize_circuit_breakers(self) -> None:
        """Initialize circuit breakers for external services"""
        
        for service, config in self.circuit_breaker_configs.items():
            self.circuit_breakers[service] = {
                "state": CircuitBreakerState.CLOSED,
                "failure_count": 0,
                "last_failure_time": None,
                "half_open_calls": 0,
                "config": config
            }
    
    def _initialize_backup_systems(self) -> None:
        """Initialize backup systems and fallback responses"""
        
        # Backup LLM responses
        self.fallback_responses = {
            "quest_analysis": {
                "action": "move_in_direction",
                "parameters": {"direction": "north", "distance": 15},
                "reasoning": "Fallback exploration strategy"
            },
            
            "navigation": {
                "action": "explore_wall_following",
                "parameters": {},
                "reasoning": "Backup navigation using wall following"
            },
            
            "npc_interaction": {
                "action": "talk_to",
                "parameters": {"message": "Hello, I'm here to help with any tasks."},
                "reasoning": "Generic NPC interaction"
            },
            
            "resource_collection": {
                "action": "collect",
                "parameters": {},
                "reasoning": "Collect available resources"
            }
        }
        
        # Emergency protocols
        self.emergency_protocols = {
            "total_system_failure": self._emergency_safe_mode,
            "memory_exhaustion": self._emergency_memory_cleanup,
            "network_isolation": self._emergency_offline_mode,
            "performance_degradation": self._emergency_performance_mode
        }
    
    async def execute_with_reliability(self, operation: Callable, 
                                     operation_type: str,
                                     context: Dict[str, Any],
                                     timeout: float = 20.0) -> Dict[str, Any]:
        """Execute operation with full reliability handling"""
        
        start_time = time.time()
        self.health_metrics["total_requests"] += 1
        
        # Check circuit breaker
        service = context.get("service", "unknown")
        if not self._check_circuit_breaker(service):
            return await self._execute_fallback(operation_type, context, "circuit_breaker_open")
        
        # Performance monitoring
        if self._should_throttle_request():
            return await self._execute_fallback(operation_type, context, "performance_throttling")
        
        # Execute with retries and error handling
        max_retries = self.recovery_strategies.get(operation_type, {}).get("max_retries", 2)
        
        for attempt in range(max_retries + 1):
            try:
                # Execute operation with timeout
                result = await asyncio.wait_for(operation(), timeout=timeout)
                
                # Success - update metrics and circuit breaker
                execution_time = time.time() - start_time
                self._record_success(service, execution_time)
                
                return result
                
            except asyncio.TimeoutError:
                error_type = f"{operation_type}_timeout"
                if attempt < max_retries:
                    await self._handle_retry(error_type, attempt, context)
                else:
                    return await self._handle_final_failure(error_type, context, "timeout")
                    
            except Exception as e:
                error_type = f"{operation_type}_error"
                if attempt < max_retries:
                    await self._handle_retry(error_type, attempt, context, str(e))
                else:
                    return await self._handle_final_failure(error_type, context, str(e))
        
        # Should not reach here
        return await self._execute_fallback(operation_type, context, "max_retries_exceeded")
    
    def _check_circuit_breaker(self, service: str) -> bool:
        """Check if circuit breaker allows request"""
        
        if service not in self.circuit_breakers:
            return True
            
        breaker = self.circuit_breakers[service]
        config = breaker["config"]
        current_time = time.time()
        
        if breaker["state"] == CircuitBreakerState.OPEN:
            # Check if recovery timeout has passed
            if (breaker["last_failure_time"] and 
                current_time - breaker["last_failure_time"] > config.recovery_timeout):
                breaker["state"] = CircuitBreakerState.HALF_OPEN
                breaker["half_open_calls"] = 0
                return True
            return False
            
        elif breaker["state"] == CircuitBreakerState.HALF_OPEN:
            # Allow limited calls in half-open state
            if breaker["half_open_calls"] < config.half_open_max_calls:
                breaker["half_open_calls"] += 1
                return True
            return False
            
        return True  # CLOSED state
    
    def _record_success(self, service: str, execution_time: float) -> None:
        """Record successful operation"""
        
        self.health_metrics["successful_requests"] += 1
        
        # Update average response time
        current_avg = self.health_metrics["avg_response_time"]
        total_requests = self.health_metrics["total_requests"]
        self.health_metrics["avg_response_time"] = (
            (current_avg * (total_requests - 1) + execution_time) / total_requests
        )
        
        # Update circuit breaker
        if service in self.circuit_breakers:
            breaker = self.circuit_breakers[service]
            
            if breaker["state"] == CircuitBreakerState.HALF_OPEN:
                # Success in half-open - return to closed
                breaker["state"] = CircuitBreakerState.CLOSED
                breaker["failure_count"] = 0
                breaker["half_open_calls"] = 0
            elif breaker["state"] == CircuitBreakerState.CLOSED:
                # Reset failure count on success
                breaker["failure_count"] = 0
    
    def _record_failure(self, service: str, error_type: str) -> None:
        """Record failed operation"""
        
        self.health_metrics["error_count"] += 1
        
        # Update circuit breaker
        if service in self.circuit_breakers:
            breaker = self.circuit_breakers[service]
            config = breaker["config"]
            
            breaker["failure_count"] += 1
            breaker["last_failure_time"] = time.time()
            
            # Open circuit breaker if threshold exceeded
            if breaker["failure_count"] >= config.failure_threshold:
                breaker["state"] = CircuitBreakerState.OPEN
    
    async def _handle_retry(self, error_type: str, attempt: int, 
                          context: Dict[str, Any], error_msg: str = "") -> None:
        """Handle retry with exponential backoff"""
        
        # Record error
        self._record_error(error_type, ErrorSeverity.MEDIUM, context, error_msg)
        
        # Exponential backoff
        backoff_time = min(2 ** attempt, 10)  # Max 10 seconds
        await asyncio.sleep(backoff_time)
        
        logging.warning(f"Retrying {error_type} (attempt {attempt + 2}) after {backoff_time}s backoff")
    
    async def _handle_final_failure(self, error_type: str, context: Dict[str, Any], 
                                  error_msg: str) -> Dict[str, Any]:
        """Handle final failure after all retries exhausted"""
        
        # Record critical error
        self._record_error(error_type, ErrorSeverity.HIGH, context, error_msg)
        
        # Update circuit breaker
        service = context.get("service", "unknown")
        self._record_failure(service, error_type)
        
        # Execute fallback
        return await self._execute_fallback(error_type, context, error_msg)
    
    async def _execute_fallback(self, operation_type: str, context: Dict[str, Any], 
                              reason: str) -> Dict[str, Any]:
        """Execute fallback strategy"""
        
        logging.warning(f"Executing fallback for {operation_type}: {reason}")
        
        # Try to find appropriate fallback response
        fallback_key = None
        for key in self.fallback_responses.keys():
            if key in operation_type:
                fallback_key = key
                break
        
        if fallback_key:
            fallback_response = self.fallback_responses[fallback_key].copy()
            fallback_response["fallback"] = True
            fallback_response["fallback_reason"] = reason
            return fallback_response
        
        # Generic fallback
        return {
            "action": "move_in_direction",
            "parameters": {"direction": "north", "distance": 10},
            "fallback": True,
            "fallback_reason": reason,
            "reasoning": f"Generic fallback due to {reason}"
        }
    
    def _record_error(self, error_type: str, severity: ErrorSeverity, 
                     context: Dict[str, Any], error_msg: str) -> None:
        """Record error for analysis and learning"""
        
        error_record = ErrorRecord(
            timestamp=datetime.now(),
            error_type=error_type,
            severity=severity,
            context=context,
            recovery_action="",  # To be filled by recovery
            success=False,      # To be updated by recovery
            recovery_time=0.0   # To be updated by recovery
        )
        
        self.error_history.append(error_record)
        self.error_patterns[error_type].append(error_record)
        
        # Keep only recent patterns
        if len(self.error_patterns[error_type]) > 50:
            self.error_patterns[error_type] = self.error_patterns[error_type][-25:]
        
        # Log error
        logging.error(f"Error recorded: {error_type} - {error_msg}")
    
    def _should_throttle_request(self) -> bool:
        """Check if request should be throttled due to performance issues"""
        
        # Check response time
        if self.health_metrics["avg_response_time"] > self.performance_thresholds["max_response_time"]:
            return True
        
        # Check success rate
        total_requests = self.health_metrics["total_requests"]
        if total_requests > 10:  # Only check after sufficient requests
            success_rate = self.health_metrics["successful_requests"] / total_requests
            if success_rate < self.performance_thresholds["min_success_rate"]:
                return True
        
        return False
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status"""
        
        current_time = datetime.now()
        uptime = (current_time - self.health_metrics["uptime_start"]).total_seconds()
        
        total_requests = self.health_metrics["total_requests"]
        success_rate = (self.health_metrics["successful_requests"] / max(1, total_requests))
        error_rate = (self.health_metrics["error_count"] / max(1, total_requests))
        
        return {
            "overall_health": self._calculate_overall_health(success_rate, error_rate),
            "uptime_seconds": uptime,
            "performance_metrics": {
                "total_requests": total_requests,
                "success_rate": success_rate,
                "error_rate": error_rate,
                "avg_response_time": self.health_metrics["avg_response_time"]
            },
            "circuit_breakers": {
                service: {
                    "state": breaker["state"].value,
                    "failure_count": breaker["failure_count"],
                    "last_failure": breaker["last_failure_time"]
                }
                for service, breaker in self.circuit_breakers.items()
            },
            "recent_errors": [
                {
                    "timestamp": error.timestamp.isoformat(),
                    "type": error.error_type,
                    "severity": error.severity.value
                }
                for error in list(self.error_history)[-10:]
            ],
            "error_patterns": {
                error_type: len(errors)
                for error_type, errors in self.error_patterns.items()
                if errors
            }
        }
    
    def _calculate_overall_health(self, success_rate: float, error_rate: float) -> str:
        """Calculate overall health status"""
        
        if success_rate >= 0.95 and error_rate <= 0.05:
            return "excellent"
        elif success_rate >= 0.9 and error_rate <= 0.1:
            return "good"
        elif success_rate >= 0.8 and error_rate <= 0.2:
            return "fair"
        elif success_rate >= 0.7 and error_rate <= 0.3:
            return "poor"
        else:
            return "critical"
    
    async def perform_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        
        health_results = {
            "timestamp": datetime.now().isoformat(),
            "basic_health": self.get_health_status(),
            "subsystem_health": {},
            "recommendations": []
        }
        
        # Check memory system
        try:
            memory_summary = self.memory.get_memory_summary()
            health_results["subsystem_health"]["memory"] = "healthy"
        except Exception as e:
            health_results["subsystem_health"]["memory"] = f"unhealthy: {str(e)}"
            health_results["recommendations"].append("Restart memory system")
        
        # Check circuit breakers
        for service, breaker in self.circuit_breakers.items():
            if breaker["state"] == CircuitBreakerState.OPEN:
                health_results["recommendations"].append(f"Service {service} circuit breaker is open")
        
        # Check error patterns
        recent_errors = list(self.error_history)[-20:]
        critical_errors = [e for e in recent_errors if e.severity == ErrorSeverity.CRITICAL]
        
        if len(critical_errors) > 3:
            health_results["recommendations"].append("High number of critical errors - investigate root cause")
        
        # Check performance thresholds
        if self.health_metrics["avg_response_time"] > self.performance_thresholds["max_response_time"]:
            health_results["recommendations"].append("Response time exceeds threshold - optimize performance")
        
        return health_results
    
    def _emergency_safe_mode(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Emergency safe mode protocol"""
        
        logging.critical("EMERGENCY: Entering safe mode")
        
        return {
            "action": "move_in_direction",
            "parameters": {"direction": "north", "distance": 5},
            "emergency_mode": True,
            "reasoning": "Emergency safe mode - minimal functionality"
        }
    
    def _emergency_memory_cleanup(self, context: Dict[str, Any]) -> None:
        """Emergency memory cleanup"""
        
        logging.critical("EMERGENCY: Memory cleanup initiated")
        
        try:
            # Clear caches
            if hasattr(self.memory, 'response_cache'):
                self.memory.response_cache.clear()
            
            # Trigger garbage collection
            import gc
            gc.collect()
            
            logging.info("Emergency memory cleanup completed")
            
        except Exception as e:
            logging.error(f"Emergency memory cleanup failed: {e}")
    
    def _emergency_offline_mode(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Emergency offline mode"""
        
        logging.critical("EMERGENCY: Entering offline mode")
        
        return {
            "action": "explore_wall_following",
            "parameters": {},
            "offline_mode": True,
            "reasoning": "Emergency offline mode - no external services"
        }
    
    def _emergency_performance_mode(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Emergency performance mode"""
        
        logging.critical("EMERGENCY: Entering performance mode")
        
        # Disable non-essential features
        return {
            "action": "move_in_direction",
            "parameters": {"direction": "north", "distance": 10},
            "performance_mode": True,
            "reasoning": "Emergency performance mode - essential functions only"
        }
    
    def get_reliability_summary(self) -> Dict[str, Any]:
        """Get comprehensive reliability summary"""
        
        return {
            "health_status": self.get_health_status(),
            "error_analysis": {
                "total_errors": len(self.error_history),
                "error_types": list(self.error_patterns.keys()),
                "most_common_errors": sorted(
                    [(error_type, len(errors)) for error_type, errors in self.error_patterns.items()],
                    key=lambda x: x[1], reverse=True
                )[:5]
            },
            "recovery_effectiveness": {
                strategy_name: {
                    "total_uses": len([e for e in self.error_history if e.recovery_action == strategy_name]),
                    "success_rate": len([e for e in self.error_history 
                                       if e.recovery_action == strategy_name and e.success]) / 
                                   max(1, len([e for e in self.error_history if e.recovery_action == strategy_name]))
                }
                for strategy_name in self.recovery_strategies.keys()
            },
            "circuit_breaker_stats": {
                service: {
                    "current_state": breaker["state"].value,
                    "total_failures": breaker["failure_count"],
                    "uptime_percentage": self._calculate_service_uptime(service)
                }
                for service, breaker in self.circuit_breakers.items()
            }
        }
    
    def _calculate_service_uptime(self, service: str) -> float:
        """Calculate uptime percentage for a service"""
        
        # Simple uptime calculation based on circuit breaker state
        breaker = self.circuit_breakers.get(service, {})
        if breaker.get("state") == CircuitBreakerState.OPEN:
            return 90.0  # Assume 90% uptime when open
        elif breaker.get("failure_count", 0) > 0:
            return 95.0  # Assume 95% uptime with some failures
        else:
            return 99.9  # Assume near-perfect uptime