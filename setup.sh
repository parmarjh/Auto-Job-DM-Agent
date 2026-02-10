#!/bin/bash

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🤖 Job Agent - Quick Setup${NC}\n"

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1)
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Found $python_version${NC}\n"

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
python3 -m venv venv
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment created${NC}\n"

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}\n"

# Copy .env file
echo -e "${YELLOW}Setting up environment...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created (edit it with your Slack credentials)${NC}\n"
else
    echo -e "${YELLOW}⚠ .env already exists${NC}\n"
fi

# Initialize database
echo -e "${YELLOW}Initializing database...${NC}"
python3 << EOF
from job_agent_system import JobDatabase
db = JobDatabase()
print("✓ Database initialized")
EOF
echo ""

# Show next steps
echo -e "${GREEN}✅ Setup Complete!${NC}\n"

echo -e "${BLUE}Next Steps:${NC}"
echo -e "1. ${YELLOW}Edit .env file with your Slack credentials:${NC}"
echo "   nano .env"
echo ""
echo -e "2. ${YELLOW}Get Slack credentials from:${NC}"
echo "   https://api.slack.com/apps"
echo ""
echo -e "3. ${YELLOW}Run the agent:${NC}"
echo "   # Terminal 1: Start ngrok"
echo "   ngrok http 3000"
echo ""
echo "   # Terminal 2: Start Slack bot"
echo "   python slack_bot.py"
echo ""
echo "   # Terminal 3: Start API server"
echo "   python api_server.py"
echo ""
echo -e "4. ${YELLOW}Test in Slack:${NC}"
echo "   /help"
echo ""

echo -e "${BLUE}Or use Docker Compose:${NC}"
echo "   docker-compose up -d"
echo ""

echo -e "${GREEN}For detailed setup, see SETUP_GUIDE.md${NC}"
