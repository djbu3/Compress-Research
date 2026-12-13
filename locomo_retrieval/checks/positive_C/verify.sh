#!/usr/bin/env bash
set -eu
for n in 47 48 49; do
    diff -u <(awk '$2!="N" && $2!="X" {print $1}' "refs/conv-$n.txt" |
        while read -r qid; do
            printf '%s %s\n' "$(printf '17|positive|conv-%s|%s' "$n" "$qid" | sha256sum | cut -d' ' -f1)" "$qid"
        done | LC_ALL=C sort | sed -n '1,10p') <(
        awk -F '\t' -v n="conv-$n" '$1==n {print $4, $3}' checks/positive_C/decisions.tsv)
    echo "conv-$n sample hashes and IDs verified"
done
