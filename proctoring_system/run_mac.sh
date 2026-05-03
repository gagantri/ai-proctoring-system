#!/bin/bash
# ─────────────────────────────────────────────────────────────────────
# ProctorAI — macOS Setup & Run Script
# AI-Based Online Exam Proctoring System
# ─────────────────────────────────────────────────────────────────────

set -e

BOLD="\033[1m"
BLUE="\033[34m"
GREEN="\033[32m"
RED="\033[31m"
RESET="\033[0m"

echo ""
echo -e "${BOLD}${BLUE}"
echo "  ██████╗ ██████╗  ██████╗  ██████╗████████╗ ██████╗ ██████╗  █████╗ ██╗"
echo "  ██╔══██╗██╔══██╗██╔═══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗██╔══██╗██║"
echo "  ██████╔╝██████╔╝██║   ██║██║        ██║   ██║   ██║██████╔╝███████║██║"
echo "  ██╔═══╝ ██╔══██╗██║   ██║██║        ██║   ██║   ██║██╔══██╗██╔══██║██║"
echo "  ██║     ██║  ██║╚██████╔╝╚██████╗   ██║   ╚██████╔╝██║  ██║██║  ██║██║"
echo "  ╚═╝     ╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝"
echo -e "${RESET}"
echo -e "${BOLD}  AI-Based Online Exam Proctoring System — macOS${RESET}"
echo "  ─────────────────────────────────────────────────"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}✗ Python 3 not found. Install from https://python.org${RESET}"
  exit 1
fi
echo -e "${GREEN}✓ Python3 found: $(python3 --version)${RESET}"

# Create virtual environment if needed
if [ ! -d "venv" ]; then
  echo -e "${BLUE}→ Creating virtual environment...${RESET}"
  python3 -m venv venv
fi

# Activate venv
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment active${RESET}"

# Install dependencies
echo -e "${BLUE}→ Installing dependencies...${RESET}"
pip install --quiet --upgrade pip
pip install --quiet flask opencv-python numpy

# Try sounddevice (optional)
pip install --quiet sounddevice 2>/dev/null && echo -e "${GREEN}✓ Audio monitoring enabled${RESET}" || echo -e "  ℹ Audio monitoring disabled (sounddevice not installed)"

echo ""
echo -e "${GREEN}✓ All dependencies installed${RESET}"
echo ""
echo -e "${BOLD}  Starting ProctorAI Server...${RESET}"
echo "  Open in browser: ${BLUE}http://localhost:5000${RESET}"
echo ""
echo -e "  ${BOLD}Demo Credentials:${RESET}"
echo "  Admin:   admin@exam.com    / admin123"
echo "  Student: student@exam.com  / student123"
echo ""
echo "  Press Ctrl+C to stop"
echo "  ─────────────────────────────────────────────────"
echo ""

# Grant camera/mic permissions note
echo -e "  ${BOLD}Note:${RESET} macOS will ask for camera & microphone permissions."
echo "  Click 'Allow' when prompted by your browser."
echo ""

# Run the app
python3 app.py
