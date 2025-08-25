#!/bin/bash

# Deploy Elite Miner on Mainnet with OpenAI Integration
# Usage: 
#   1. Set your OpenAI API key: export OPENAI_API_KEY="your_real_api_key_here"
#   2. Run: ./deploy_mainnet.sh

echo "🚀 ELITE MINER MAINNET DEPLOYMENT"
echo "=================================="

# Check if OpenAI API key is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "❌ ERROR: OPENAI_API_KEY not set!"
    echo ""
    echo "🔑 Please set your OpenAI API key first:"
    echo "   export OPENAI_API_KEY=\"your_real_api_key_here\""
    echo ""
    echo "💡 Then run: ./deploy_mainnet.sh"
    echo ""
    echo "⚠️  Note: Without OpenAI key, miner will run in fallback mode with reduced performance"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ OpenAI API key detected - Premium AI mode enabled"
    echo "🔥 Key length: $(echo $OPENAI_API_KEY | wc -c) characters"
fi

echo ""
echo "🛡️  WALLET CONFIGURATION:"
echo "Available wallets:"
echo "  Aurora wallet options:"
echo "    --wallet.name Aurora --wallet.hotkey dojo1"
echo "    --wallet.name Aurora --wallet.hotkey dojobot1" 
echo "    --wallet.name Aurora --wallet.hotkey infinite-main1"
echo "    --wallet.name Aurora --wallet.hotkey sturdy1"
echo "    --wallet.name Aurora --wallet.hotkey tpn1"
echo ""
read -p "Enter wallet name (default: Aurora): " wallet_name
wallet_name=${wallet_name:-Aurora}

read -p "Enter hotkey name (default: dojo1): " hotkey_name
hotkey_name=${hotkey_name:-dojo1}

echo ""
echo "📋 DEPLOYMENT SUMMARY:"
echo "  Network: MAINNET (Subnet 94)"
echo "  Wallet: $wallet_name"
echo "  Hotkey: $hotkey_name"
echo "  OpenAI: $([ -n "$OPENAI_API_KEY" ] && echo "ENABLED" || echo "DISABLED (Fallback mode)")"
echo ""
read -p "Proceed with mainnet deployment? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Deployment cancelled."
    exit 1
fi

# Stop any existing elite miner instances
echo "🛑 Stopping existing miners..."
pm2 stop elite_miner_testnet 2>/dev/null || true
pm2 stop elite_miner_mainnet 2>/dev/null || true
pm2 stop elite_miner 2>/dev/null || true
pm2 delete elite_miner_testnet 2>/dev/null || true
pm2 delete elite_miner_mainnet 2>/dev/null || true  
pm2 delete elite_miner 2>/dev/null || true

# Create environment file for PM2
echo "🔧 Configuring environment..."
cat > elite_miner.env << EOF
OPENAI_API_KEY=$OPENAI_API_KEY
ELITE_DEBUG=false
EOF

# Start elite miner on mainnet
echo "🚀 Starting Elite Miner on MAINNET..."
pm2 start neurons/elite_miner_pro.py \
  --name "elite_miner_mainnet" \
  --interpreter python3 \
  --env-file elite_miner.env \
  -- \
  --netuid 94 \
  --wallet.name "$wallet_name" \
  --wallet.hotkey "$hotkey_name"

# Clean up env file
rm -f elite_miner.env

echo ""
echo "✅ Elite Miner deployed on MAINNET!"
echo ""
echo "📊 Monitor with:"
echo "   pm2 logs elite_miner_mainnet"
echo ""  
echo "🔍 Check status:"
echo "   pm2 list"
echo ""
echo "🛑 Stop if needed:"
echo "   pm2 stop elite_miner_mainnet"
echo ""
echo "💰 Expected performance with OpenAI:"
echo "   - Premium AI decision making"
echo "   - Advanced quest optimization" 
echo "   - Superior competitive intelligence"
echo "   - Estimated cost: $5-50/day depending on usage"
echo ""

# Show initial logs
echo "📝 Initial logs (will show OpenAI integration status):"
sleep 3
pm2 logs elite_miner_mainnet --lines 15