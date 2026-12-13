#!/bin/bash
set -euo pipefail
root="${TM1_CACHE:-$HOME/.cache/future9}"
mkdir -p "$root"
here=$(cd "$(dirname "$0")"; pwd)
cd "$root"
commit=d92cb6af3005f1dc09c39e75e7daf4a04905e00b
fetch() {
 local name=$1 local_file=$2
 if [[ ! -s "$local_file" ]]; then
   curl -fsSL --proto '=https' --proto-redir '=https' --max-time 150 --retry 2 "https://raw.githubusercontent.com/google-research-datasets/Taskmaster/$commit/$name" -o "$local_file.partial"
   mv "$local_file.partial" "$local_file"
 fi
}
fetch README.md root.md &
fetch TM-1-2019/README.md tm1.md &
fetch TM-1-2019/woz-dialogs.json woz-dialogs.json &
fetch TM-1-2019/self-dialogs.json self-dialogs.json &
wait
sha256sum -c "$here/tm1.sha256"
