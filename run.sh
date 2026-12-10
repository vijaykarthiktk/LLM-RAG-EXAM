#!/bin/zsh
# One-click launcher (macOS/Linux). Creates .venv on first run if needed.
# Usage:  ./run.sh            -> opens Streamlit UI
#         ./run.sh demo       -> CLI demo instead
#         ./run.sh eval       -> eval set instead
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
  echo "Creating virtual environment .venv ..."
  python3 -m venv .venv
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r requirements.txt
fi

source .venv/bin/activate
case "$1" in
  demo) python scripts/demo_cli.py ;;
  eval) python scripts/run_eval.py ;;
  test) python tests/smoke_test.py ;;
  mcp)  python scripts/mcp_client_demo.py ;;
  *)    streamlit run app/streamlit_app.py ;;
esac
