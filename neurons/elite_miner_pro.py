#!/usr/bin/env python3
# The MIT License (MIT)
# Copyright © 2025 Eastworld AI

"""
ELITE EASTWORLD MINER - Advanced Competitive Implementation

This is an advanced competitive miner implementation for the Eastworld Subnet
featuring sophisticated AI architecture and strategic intelligence systems.

Usage:
    # Set OpenAI API key for optimal performance
    export OPENAI_API_KEY="your_api_key_here"
    
    # Deploy to mainnet
    python neurons/elite_miner_pro.py --netuid 94 --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY
    
    # Or testnet for testing
    python neurons/elite_miner_pro.py --netuid 288 --subtensor.network test --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY

Key Features:
- Advanced AI Models: GPT-4o, o1-preview for strategic thinking
- Quest Intelligence: Optimized for 70% quest score weight
- Competitive Intelligence: Real-time competitor analysis
- Score Optimization: Advanced algorithms for maximum efficiency
- Elite Navigation: A* pathfinding with semantic mapping
- Advanced Memory: Episodic and semantic memory systems
- Reliability System: Circuit breakers and error recovery
- Performance: Sub-17s response times, high success rates
"""

import os
import sys
import time
from typing import Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bittensor as bt
from dotenv import load_dotenv

from eastworld.miner.elite import EliteAgent


def setup_elite_environment():
    """Setup elite environment with optimized performance configuration"""
    
    # Load environment variables
    load_dotenv()
    
    # OpenAI configuration
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        bt.logging.info("ℹ️ No OpenAI API key - using fallback mode")
    
    # Check optional configurations
    openai_base_url = os.getenv("OPENAI_BASE_URL")
    if openai_base_url:
        bt.logging.info(f"🔧 Using custom OpenAI endpoint: {openai_base_url}")
    
    debug_mode = os.getenv("ELITE_DEBUG", "false").lower() == "true"
        
    return {
        "openai_api_key": openai_api_key,
        "openai_base_url": openai_base_url,
        "debug_mode": debug_mode,
        "memory_dir": os.getenv("ELITE_MEMORY_DIR", "ultra_elite_memory"),
        "max_cost_per_hour": float(os.getenv("MAX_COST_PER_HOUR", "50.0"))
    }


def create_elite_config(env_config: Dict[str, Any]) -> Dict[str, Any]:
    """Create competitive elite agent configuration"""
    
    return {
        "memory_dir": "elite_memory",
        "use_chromadb": True,
        "max_response_time": 18.0,  # Stay under 20s timeout
        "enable_competitive_mode": True,
        "score_optimization": "quest_focused", 
        "reliability_mode": "high_availability",
        "debug_mode": env_config["debug_mode"],
        "competitive_mode": True,
        "competitive_intelligence": "enabled",
        "quest_optimization": "advanced",
        "model_selection": "optimal",
        "openai_config": {
            "api_key": env_config["openai_api_key"],
            "base_url": env_config["openai_base_url"], 
            "max_cost_per_hour": env_config["max_cost_per_hour"]
        }
    }


def print_elite_banner():
    """Print elite miner banner"""
    
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║                🚀 ELITE EASTWORLD MINER 🚀                   ║
    ║                                                              ║  
    ║                  ADVANCED COMPETITIVE PERFORMANCE            ║
    ║                                                              ║
    ║  🧠 Advanced AI Models       🎯 Quest Intelligence          ║
    ║  🕵️  Competitive Analysis    📈 Score Optimization          ║  
    ║  🚀 Memory Systems          ⚡ High Performance            ║
    ║  💰 Premium Model Support    🏆 Competitive Excellence      ║
    ║                                                              ║
    ║                  READY FOR COMPETITION                      ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    
    print(banner)


def print_performance_summary(elite_agent):
    """Print elite performance summary"""
    
    try:
        status = elite_agent.get_elite_status()
        metrics = status['performance_metrics']
        
        bt.logging.info("📊 ELITE PERFORMANCE SUMMARY:")
        bt.logging.info(f"   ⏰ Uptime: {metrics['uptime_hours']:.1f} hours")
        bt.logging.info(f"   🎯 Requests Processed: {metrics['requests_processed']}")
        bt.logging.info(f"   ⚡ Success Rate: {metrics['success_rate']:.2%}")
        bt.logging.info(f"   🚀 Avg Response Time: {metrics['average_response_time']:.2f}s")
        bt.logging.info(f"   📈 Requests/Hour: {metrics['requests_per_hour']:.1f}")
        bt.logging.info(f"   🏆 Competitive Score: {metrics.get('competitive_score', 0.0):.2f}")
        
        health = status['system_health']['overall_health']
        bt.logging.info(f"   🛡️  System Health: {health}")
        
        # Show competitive intelligence
        competitive_info = status.get('competitive_intelligence', {})
        if competitive_info:
            bt.logging.info(f"   🕵️  Competitors Detected: {competitive_info.get('total_competitors', 0)}")
            bt.logging.info(f"   🎯 Market Position: {competitive_info.get('market_position', 'unknown')}")
        
    except Exception as e:
        bt.logging.error(f"❌ Performance summary error: {str(e)}")


def main():
    """Main entry point for Elite Eastworld Miner"""
    
    # Print elite banner
    print_elite_banner()
    
    try:
        # Setup elite environment
        bt.logging.info("🔧 Setting up elite environment...")
        env_config = setup_elite_environment()
        
        # Create elite configuration
        elite_config = create_elite_config(env_config)
        
        bt.logging.info("🚀 Initializing Elite Agent...")
        
        # Initialize Elite Agent with enhanced configuration
        if elite_config.get("openai_config", {}).get("api_key"):
            os.environ["OPENAI_API_KEY"] = elite_config["openai_config"]["api_key"]
            if elite_config["openai_config"].get("base_url"):
                os.environ["OPENAI_BASE_URL"] = elite_config["openai_config"]["base_url"]
            bt.logging.info("✅ OpenAI integration configured")
        else:
            bt.logging.info("ℹ️ Using fallback mode (no OpenAI key)")
        
        elite_agent = EliteAgent(elite_config=elite_config)
        
        bt.logging.success("✅ Elite Agent Ready")
        
        # Start the elite agent using proper BaseMinerNeuron pattern
        with elite_agent:
            bt.logging.info("🚀 Elite Agent Active")
            
            # Performance monitoring loop - EXACTLY like original miner
            last_status_time = time.time()
            status_interval = 180  # 3 minutes for more frequent monitoring
            
            while True:
                current_time = time.time()
                
                # Print enhanced status summary more frequently
                if current_time - last_status_time >= status_interval:
                    print_performance_summary(elite_agent)
                    last_status_time = current_time
                
                # Regular heartbeat
                bt.logging.info(f"🚀 Elite Miner running... {current_time}")
                
                # Sleep to prevent busy waiting
                time.sleep(30)
                
    except KeyboardInterrupt:
        bt.logging.info("🛑 Keyboard interrupt received - Elite miner shutdown...")
        
    except Exception as e:
        bt.logging.error(f"❌ Critical error in elite miner: {str(e)}")
        import traceback
        bt.logging.debug(f"Full traceback: {traceback.format_exc()}")
        sys.exit(1)
        
    finally:
        bt.logging.info("🏁 Elite Eastworld Miner shutdown complete")


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required for Elite Miner")
        sys.exit(1)
    
    
    # Run the elite miner
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Elite Miner terminated by user")
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        sys.exit(1)