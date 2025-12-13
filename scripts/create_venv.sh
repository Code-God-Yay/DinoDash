#!/usr/bin/env zsh
set -euo pipefail

# Create a virtual environment and install pinned requirements
VENV_DIR=".venv"
PY="python3"

echo "Creating virtual environment in ${VENV_DIR}..."
${PY} -m venv ${VENV_DIR}

echo "Activating venv and installing requirements..."
source ${VENV_DIR}/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Virtual environment setup complete. Activate with: source ${VENV_DIR}/bin/activate" 
