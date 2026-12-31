#!/usr/bin/env bash
# 用法：在 Linux 或 WSL2 中执行 bash start.sh /path/to/tg
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(realpath "${1:-../tg}")"
TG="$ROOT/usr/local"
export LD_LIBRARY_PATH="$TG/lib64/lgraph:$ROOT/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PATH="$TG/bin:$PATH"
python3 prepare.py
# 每次创建独立目录，避免重写任何已有的图。
RUN="$(mktemp -d /tmp/tugraph-film.XXXXXXXX)"
echo "Temporary database directory: $RUN"
cp -r data import.json "$RUN/"
cd "$RUN"
lgraph_import -c import.json -d ./db -g film
python3 - "$TG" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
config=json.loads((p / "etc/lgraph.json").read_text())
config.update(directory="./db",host="127.0.0.1",port=7070,bolt_port=7687,
              web=str(p / "share/lgraph/browser-resource"),log_dir="",
              enable_rpc=False,disable_auth=False)
Path("film.json").write_text(json.dumps(config,indent=2))
PY
echo "TuGraph Browser  http://127.0.0.1:7070    Graph  film"
exec lgraph_server -c film.json
