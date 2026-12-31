#!/usr/bin/env bash
# 仅在解压后的实验包内准备运行时。WSL 2 / Ubuntu 22.04 x86-64
set -euo pipefail
cd "$(dirname "$0")"
if [ "$(uname -m)" != "x86_64" ]; then echo "x86-64 required" >&2; exit 1; fi
python3 - <<'PY'
import socket
for p in [7070,7687]:
    with socket.socket() as s:
        try: s.bind(('127.0.0.1',p))
        except OSError: raise SystemExit('Port %d already in use' % p)
PY
fetch() {
    local name="$1" url="$2" digest="$3"
    if [[ ! -f "$name" ]]; then
        curl --fail --location --retry 3 --output "$name" "$url"
    fi
    echo "$digest  $name" | sha256sum -c -
}
if [[ ! -x tg/usr/local/bin/lgraph_server || ! -r tg/usr/lib/x86_64-linux-gnu/libgfortran.so.4 || ! -r tg/usr/local/share/lgraph/browser-resource/index.html ]]; then
    fetch tugraph.deb 'https://tugraph-web.oss-cn-beijing.aliyuncs.com/tugraph/tugraph-4.5.2/tugraph-4.5.2-1.x86_64.deb' 67f980308cd328c6ddc58097bef7c37b0b6edbc93a8eebdbd3d97c1d81248520
    fetch lib4.deb 'https://mirrors.tuna.tsinghua.edu.cn/ubuntu/pool/main/g/gcc-7/libgfortran4_7.5.0-3ubuntu1~18.04_amd64.deb' f89b2473bc251ba0c8eb9479ad31d5f96019e2ea1f8be466beea3a68b11b19fc
    dpkg-deb -x tugraph.deb tg
    dpkg-deb -x lib4.deb tg
fi
exec bash lab/start.sh ../tg
