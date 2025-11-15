#!/bin/bash

# Quick start script for Apache Jira Scraper
# This script sets up the environment and runs the scraper

echo "=========================================="
echo "Apache Jira Scraper - Quick Start"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python 3 is required but not found."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Quick commands to get started:"
echo ""
echo "1. Run complete pipeline (scrape + transform):"
echo "   python -m src.main pipeline"
echo ""
echo "2. Scrape only (default: KAFKA, SPARK, HADOOP):"
echo "   python -m src.main scrape"
echo ""
echo "3. Check status:"
echo "   python -m src.main status --verbose"
echo ""
echo "4. Run basic example:"
echo "   python examples/basic_usage.py"
echo ""
echo "=========================================="

# Ask if user wants to run now
read -p "Do you want to run the scraper now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo ""
    echo "Starting scraper with limited data (100 issues per project)..."
    python -m src.main scrape --max-issues 100
fi

echo ""
echo "Done! Check README.md for more options."
