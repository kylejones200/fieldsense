#!/bin/bash

# Demo Health Check & Troubleshooting Tool

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

API_BASE="http://localhost:8000"

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════╗"
echo "║     FieldSense - Health Check                          ║"
echo "╚════════════════════════════════════════════════════════╝"
echo -e "${NC}\n"

# Check 1: Python version
echo -e "${YELLOW}[1/7] Checking Python...${NC}"
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version)
    echo -e "${GREEN}✅ $VERSION${NC}\n"
else
    echo -e "${RED}❌ Python 3 not found${NC}\n"
fi

# Check 2: Virtual environment
echo -e "${YELLOW}[2/7] Checking virtual environment...${NC}"
if [ -d "venv" ]; then
    echo -e "${GREEN}✅ Virtual environment exists${NC}\n"
else
    echo -e "${RED}❌ Virtual environment not found${NC}"
    echo -e "   Run: ${YELLOW}python3 -m venv venv${NC}\n"
fi

# Check 3: Dependencies
echo -e "${YELLOW}[3/7] Checking dependencies...${NC}"
if [ -f "venv/bin/python" ]; then
    if venv/bin/python -c "import fastapi, uvicorn" 2>/dev/null; then
        echo -e "${GREEN}✅ Dependencies installed${NC}\n"
    else
        echo -e "${RED}❌ Dependencies missing${NC}"
        echo -e "   Run: ${YELLOW}source venv/bin/activate && pip install -r requirements.txt${NC}\n"
    fi
else
    echo -e "${YELLOW}⚠️  Cannot check (activate venv first)${NC}\n"
fi

# Check 4: Configuration
echo -e "${YELLOW}[4/7] Checking configuration...${NC}"
if [ -f ".env" ]; then
    echo -e "${GREEN}✅ .env file exists${NC}\n"
else
    echo -e "${RED}❌ .env file not found${NC}"
    echo -e "   Run: ${YELLOW}cp env_template.txt .env${NC}\n"
fi

# Check 5: Server status
echo -e "${YELLOW}[5/7] Checking server...${NC}"
if curl -s -f "$API_BASE/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Server is running at $API_BASE${NC}\n"
    SERVER_RUNNING=true
else
    echo -e "${RED}❌ Server is not running${NC}"
    echo -e "   Run: ${YELLOW}python main.py${NC}\n"
    SERVER_RUNNING=false
fi

# Check 6: Demo UI
echo -e "${YELLOW}[6/7] Checking demo UI...${NC}"
if [ -f "demo_ui.html" ]; then
    echo -e "${GREEN}✅ demo_ui.html exists${NC}\n"
else
    echo -e "${RED}❌ demo_ui.html not found${NC}\n"
fi

# Check 7: Port availability
echo -e "${YELLOW}[7/7] Checking port 8000...${NC}"
if lsof -i :8000 > /dev/null 2>&1; then
    PID=$(lsof -ti :8000)
    echo -e "${GREEN}✅ Port 8000 is in use by process $PID${NC}\n"
else
    echo -e "${YELLOW}⚠️  Port 8000 is available (server not running)${NC}\n"
fi

# Summary
echo -e "${BLUE}════════════════════════════════════════════════════════${NC}\n"

if [ "$SERVER_RUNNING" = true ]; then
    echo -e "${GREEN}🎉 Demo is ready to run!${NC}\n"
    
    echo -e "${BLUE}Quick actions:${NC}"
    echo -e "  • Open UI:        ${YELLOW}open demo_ui.html${NC}"
    echo -e "  • Run demo:       ${YELLOW}./run_demo.sh${NC}"
    echo -e "  • API docs:       ${YELLOW}open $API_BASE/docs${NC}"
    echo -e "  • Test query:     ${YELLOW}curl $API_BASE/api/v1/stats | jq${NC}\n"
    
    # Show server stats if available
    echo -e "${BLUE}Current statistics:${NC}"
    curl -s "$API_BASE/api/v1/stats" | jq '.' 2>/dev/null || echo "  (Run a query first to see stats)"
    echo ""
else
    echo -e "${RED}Demo needs setup. Follow these steps:${NC}\n"
    
    if [ ! -d "venv" ]; then
        echo -e "  1. ${YELLOW}python3 -m venv venv${NC}"
    fi
    
    echo -e "  2. ${YELLOW}source venv/bin/activate${NC}"
    
    if [ ! -f ".env" ]; then
        echo -e "  3. ${YELLOW}cp env_template.txt .env${NC}"
    fi
    
    echo -e "  4. ${YELLOW}pip install -r requirements.txt${NC}"
    echo -e "  5. ${YELLOW}python main.py${NC}\n"
    
    echo -e "${BLUE}Or run the automated setup:${NC}"
    echo -e "  ${YELLOW}./setup_demo.sh${NC}\n"
fi

echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"

