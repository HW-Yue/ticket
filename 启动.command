#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
url=http://127.0.0.1:8000
ready(){ curl -fsS --max-time 2 "$url/api/v1/health" 2>/dev/null | grep -q '"status":"ok"'; }
if ready; then open "$url"; exit 0; fi
echo "启动后请保留此窗口。按 Control+C 停止网站。"
(for i in {1..60}; do if ready; then open "$url"; break; fi; sleep 1; done) &
if [ -x .venv/bin/python ]; then exec .venv/bin/python main.py; fi
exec uv run python main.py
