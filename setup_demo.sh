#!/bin/bash

# FieldSense - One-Command Demo Setup
# Run this script to set up everything automatically

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}"
cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    ⚡ FieldSense - Auto Setup ⚡                            ║
║                                                              ║
║    This will set up everything you need for the demo        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${GREEN}✅ Python $PYTHON_VERSION found${NC}\n"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}\n"
else
    echo -e "${GREEN}✅ Virtual environment already exists${NC}\n"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}\n"

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}\n"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating demo configuration...${NC}"
    cat > .env << 'ENVFILE'
# Demo Configuration
OPENAI_API_KEY=demo-api-key-12345
MODEL_SERVING_ENDPOINT=demo-model
EMBEDDING_MODEL_ENDPOINT=demo-embeddings
VECTOR_SEARCH_ENDPOINT=demo-search
VECTOR_SEARCH_INDEX=demo.index
API_SECRET_KEY=demo-secret-key-for-testing
ENVIRONMENT=demo
LOG_LEVEL=INFO
ENVFILE
    echo -e "${GREEN}✅ Configuration created${NC}\n"
else
    echo -e "${GREEN}✅ Configuration already exists${NC}\n"
fi

# Make demo script executable
if [ -f "run_demo.sh" ]; then
    chmod +x run_demo.sh
fi

echo -e "${GREEN}"
cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║                    ✅ Setup Complete! ✅                     ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

echo -e "${BLUE}Next steps:${NC}\n"
echo -e "${GREEN}1. Start the server:${NC}"
echo -e "   ${YELLOW}python main.py${NC}\n"

echo -e "${GREEN}2. Choose your demo style:${NC}"
echo -e "   ${YELLOW}open demo_ui.html${NC}           (Beautiful web interface)"
echo -e "   ${YELLOW}./run_demo.sh${NC}               (Scripted demo)"
echo -e "   ${YELLOW}open http://localhost:8000/docs${NC}  (API explorer)\n"

echo -e "${BLUE}Quick test:${NC}"
echo -e "   ${YELLOW}curl http://localhost:8000/health${NC}\n"

# Offer to start the server
echo -e "${YELLOW}Would you like to start the server now? (y/n)${NC}"
read -r response
if [[ "$response" =~ ^[Yy]$ ]]; then
    echo -e "\n${GREEN}Starting server...${NC}\n"
    python main.py
fi

