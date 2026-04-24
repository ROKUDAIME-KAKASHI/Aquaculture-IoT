#!/bin/bash
# Start the Web3 Sync Agent in the background
python backend/blockchain_sync.py &

# Start the Flask Web Server using Gunicorn
gunicorn --bind 0.0.0.0:$PORT backend.app:app
