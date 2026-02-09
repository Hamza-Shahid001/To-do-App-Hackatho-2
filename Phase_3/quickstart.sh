#!/bin/bash

# Quick Start Script for Phase 3
# This script sets up the development environment and runs basic checks

set -e  # Exit on error

echo "=========================================="
echo "Phase 3: AI Todo Chatbot - Quick Start"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python --version
if [ $? -ne 0 ]; then
    echo "Error: Python not found. Please install Python 3.13+"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    uv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
uv pip install -r requirements.txt
echo "✓ Dependencies installed"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠ Warning: .env file not found"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠ IMPORTANT: Edit .env file with your actual credentials:"
    echo "  - OPENAI_API_KEY"
    echo "  - DATABASE_URL"
    echo "  - SECRET_KEY"
else
    echo "✓ .env file exists"
fi

# Create logs directory if it doesn't exist
if [ ! -d "logs" ]; then
    mkdir -p logs
    echo "✓ Logs directory created"
fi

# Run basic checks
echo ""
echo "Running basic checks..."

# Check if main.py exists
if [ -f "src/main.py" ]; then
    echo "✓ Main application file exists"
else
    echo "✗ Main application file not found"
    exit 1
fi

# Check if all MCP tools exist
tools=(
    "src/mcp_server/tools/list_tasks.py"
    "src/mcp_server/tools/create_task.py"
    "src/mcp_server/tools/get_task.py"
    "src/mcp_server/tools/update_task.py"
    "src/mcp_server/tools/delete_task.py"
    "src/mcp_server/tools/toggle_completion.py"
)

for tool in "${tools[@]}"; do
    if [ -f "$tool" ]; then
        echo "✓ $(basename $tool) exists"
    else
        echo "✗ $(basename $tool) not found"
        exit 1
    fi
done

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your credentials"
echo "2. Run database migrations: alembic upgrade head"
echo "3. Start the application: python src/main.py"
echo "4. Run tests: pytest tests/"
echo ""
echo "For more information, see:"
echo "  - README.md"
echo "  - docs/developer_guide.md"
echo "  - docs/user_guide.md"
echo ""
