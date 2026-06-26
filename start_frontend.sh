#!/bin/bash
echo "🌐 Starting Ardhana Broiler Frontend..."
cd "$(dirname "$0")/frontend"
python3 server.py
