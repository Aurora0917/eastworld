#!/bin/bash

# Deploy Elite Miner on Testnet with OpenAI Integration
# Usage: export OPENAI_API_KEY="your_key" && ./deploy_testnet.sh

echo "🚀 ELITE MINER TESTNET DEPLOYMENT"
echo "=================================="

# Check if OpenAI API key is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  WARNING: OPENAI_API_KEY not set!"
    echo "💡 For optimal performance, set your OpenAI API key:"
    echo "   export OPENAI_API_KEY=\"your_api_key_here\""
    echo ""
    echo "🔄 Continuing with fallback mode in 3 seconds..."
    sleep 3
else
    echo "✅ OpenAI API key detected - Premium AI mode enabled"
fi

# Stop any existing elite miner
pm2 stop elite_miner 2>/dev/null || true
pm2 delete elite_miner 2>/dev/null || true

# Start elite miner on testnet
echo "🚀 Starting Elite Miner on testnet..."
pm2 start neurons/elite_miner_pro.py \
  --name "elite_miner_testnet" \
  --interpreter python3 \
  -- \
  --netuid 288 \
  --subtensor.network test \
  --wallet.name testnet_miner \
  --wallet.hotkey eastworld1

echo ""
echo "✅ Elite Miner deployed on testnet!"
echo ""
echo "📊 Monitor with:"
echo "   pm2 logs elite_miner_testnet"
echo ""
echo "🔍 Check status:"
echo "   pm2 list"
echo ""
echo "🛑 Stop if needed:"
echo "   pm2 stop elite_miner_testnet"
echo ""

# Show initial logs
echo "📝 Initial logs:"
sleep 2
pm2 logs elite_miner_testnet --lines 10