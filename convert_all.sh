#!/bin/bash

# ============================================================
# HR Database CSV to RDF Conversion Script
# ============================================================
# Quick conversion script for all HR CSV files
# ============================================================

set -e  # Exit on error

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}HR Database CSV to RDF Converter${NC}"
echo -e "${BLUE}========================================${NC}"
echo

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is required${NC}"
    exit 1
fi

# Check dependencies
echo "Checking dependencies..."
python3 -c "import rdflib" 2>/dev/null || {
    echo -e "${RED}Error: rdflib not installed${NC}"
    echo "Install with: pip install rdflib"
    exit 1
}

# Configuration
CSV_DIR="${1:-examples/csv}"
OUTPUT_FILE="${2:-examples/output/hr_database_complete.ttl}"
SCHEMA_FILE="schema/hr_database_shacl.ttl"

echo -e "CSV directory: ${GREEN}${CSV_DIR}${NC}"
echo -e "Output file: ${GREEN}${OUTPUT_FILE}${NC}"
echo

# Run conversion
echo "Running conversion..."
python3 src/hr_converter.py

if [ $? -eq 0 ]; then
    echo
    echo -e "${GREEN}✓ Conversion successful!${NC}"
    echo
    
    # Validate if pyshacl is available
    if command -v pyshacl &> /dev/null && [ -f "$SCHEMA_FILE" ]; then
        echo "Running SHACL validation..."
        pyshacl -s "$SCHEMA_FILE" -d "$OUTPUT_FILE" -f human
    else
        echo "Skipping validation (pyshacl not installed or schema not found)"
    fi
    
    echo
    echo -e "${BLUE}========================================${NC}"
    echo -e "${GREEN}Done!${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo
    echo "Output: $OUTPUT_FILE"
    echo
    echo "To load into triple store:"
    echo "  Fuseki:   curl -X POST -H 'Content-Type: text/turtle' --data-binary @$OUTPUT_FILE http://localhost:3030/hr/data"
    echo "  GraphDB:  Import via web UI"
    echo "  Stardog:  stardog data add hr $OUTPUT_FILE"
    echo
else
    echo -e "${RED}✗ Conversion failed${NC}"
    exit 1
fi
