#!/bin/bash


PYTHON_VENV="/root/venv/bin/python3"
PYTHON_FILE="/root/PXNDA/aqw/smart-maid-pxnda/multi_bot_maid_pxnda.py"


pkill -f "multi_bot_maid_pxnda.py"
sleep 2



nohup "$PYTHON_VENV" "$PYTHON_FILE" > /dev/null 2>&1 &

echo "Bot berhasil dijalankan pada $(date)"