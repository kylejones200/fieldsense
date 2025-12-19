#!/bin/bash

# FieldSense - Interactive Demo Runner
# Run this script after starting the server (python main.py)

set -e

API_BASE="http://localhost:8000"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║      ⚡ FieldSense - Demo Runner ⚡                      ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if server is running
echo -e "${YELLOW}Checking server status...${NC}"
if ! curl -s -f "$API_BASE/health" > /dev/null 2>&1; then
    echo -e "${RED}❌ Server not running!${NC}"
    echo -e "${YELLOW}Please start the server first:${NC}"
    echo "   python main.py"
    echo ""
    exit 1
fi
echo -e "${GREEN}✅ Server is running${NC}\n"

# Function to run a demo query
run_query() {
    local title=$1
    local payload=$2
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}🔧 Scenario: $title${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
    
    echo -e "${YELLOW}Querying AI...${NC}\n"
    
    response=$(curl -s -X POST "$API_BASE/api/v1/query" \
        -H "Content-Type: application/json" \
        -d "$payload")
    
    # Extract key fields
    response_text=$(echo "$response" | jq -r '.response_text')
    confidence=$(echo "$response" | jq -r '.confidence_score')
    session_id=$(echo "$response" | jq -r '.session_id')
    doc_count=$(echo "$response" | jq -r '.retrieved_documents | length')
    safety_warnings=$(echo "$response" | jq -r '.safety_warnings // [] | length')
    
    # Display response
    echo -e "${GREEN}✅ AI Response:${NC}"
    echo "$response_text" | sed 's/^/   /'
    echo ""
    
    echo -e "${BLUE}📊 Metadata:${NC}"
    echo -e "   Confidence Score: ${confidence}"
    echo -e "   Documents Retrieved: ${doc_count}"
    echo -e "   Safety Warnings: ${safety_warnings}"
    echo -e "   Session ID: ${session_id:0:16}..."
    echo ""
    
    # Show safety warnings if present
    if [ "$safety_warnings" != "0" ]; then
        echo -e "${YELLOW}⚠️  Safety Reminders:${NC}"
        echo "$response" | jq -r '.safety_warnings[]' | sed 's/^/   • /'
        echo ""
    fi
    
    # Show suggested actions if present
    actions=$(echo "$response" | jq -r '.suggested_actions // [] | length')
    if [ "$actions" != "0" ]; then
        echo -e "${GREEN}📋 Suggested Actions:${NC}"
        echo "$response" | jq -r '.suggested_actions[]' | sed 's/^/   /'
        echo ""
    fi
    
    # Show retrieved documents
    if [ "$doc_count" != "0" ]; then
        echo -e "${BLUE}📚 Referenced Documentation:${NC}"
        echo "$response" | jq -r '.retrieved_documents[] | "   • \(.source) (Relevance: \(.relevance_score * 100 | floor)%)"'
        echo ""
    fi
    
    echo -e "${YELLOW}Press Enter to continue to next scenario (or Ctrl+C to exit)...${NC}"
    read
    echo ""
}

# Main demo flow
echo -e "${YELLOW}This demo will walk through 4 realistic scenarios.${NC}"
echo -e "${YELLOW}Press Enter to start...${NC}"
read
echo ""

# Scenario 1: Generator Error
run_query "Generator Communication Fault (E-301)" '{
  "query_text": "Generator showing error code E-301, what should I check?",
  "query_type": "text",
  "technician_id": "demo_tech_john",
  "turbine_context": {
    "turbine_id": "WT-001",
    "turbine_model": "GE 2.5-120",
    "location": "Iowa Wind Farm",
    "error_codes": ["E-301"],
    "current_status": "offline"
  }
}'

# Scenario 2: Vibration Issue
run_query "High Vibration Warning" '{
  "query_text": "Main bearing vibration levels are higher than normal, what could be causing this?",
  "query_type": "text",
  "technician_id": "demo_tech_sarah",
  "turbine_context": {
    "turbine_id": "WT-005",
    "turbine_model": "Vestas V90",
    "location": "Texas Wind Site",
    "error_codes": ["W-405"],
    "current_status": "running_degraded"
  }
}'

# Scenario 3: Electrical Issue
run_query "Circuit Breaker Tripping" '{
  "query_text": "Circuit breaker keeps tripping when turbine reaches full load",
  "query_type": "text",
  "technician_id": "demo_tech_mike",
  "turbine_context": {
    "turbine_id": "WT-012",
    "turbine_model": "Siemens SWT-2.3-108",
    "location": "New York Wind Farm",
    "error_codes": ["E-201", "E-203"],
    "current_status": "offline"
  }
}'

# Scenario 4: Temperature Issue
run_query "Gearbox Temperature Anomaly" '{
  "query_text": "Gearbox oil temperature reading 15 degrees above normal operating range",
  "query_type": "text",
  "technician_id": "demo_tech_lisa",
  "turbine_context": {
    "turbine_id": "WT-008",
    "turbine_model": "GE 2.5-120",
    "location": "Oregon Wind Site",
    "current_status": "running_degraded"
  }
}'

# Show statistics
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📊 Demo Session Statistics${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

stats=$(curl -s "$API_BASE/api/v1/stats")

echo -e "${GREEN}Overall Performance:${NC}"
echo "$stats" | jq -r 'to_entries[] | "   \(.key): \(.value)"'
echo ""

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ Demo Complete!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

echo -e "${YELLOW}Next steps:${NC}"
echo "   • View all sessions: curl $API_BASE/api/v1/sessions | jq"
echo "   • Interactive UI: open demo_ui.html"
echo "   • API Documentation: open http://localhost:8000/docs"
echo ""
echo -e "${GREEN}Thank you for trying FieldSense! 🚀${NC}\n"

