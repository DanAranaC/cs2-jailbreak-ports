cd "$(dirname "$0")/.."; T="${TEMP:-/tmp}/tests"; mkdir -p "$T"
for t in arcade arcade2 arcade3 arcade4 arcade5; do (timeout 100 node sim/$t.test.mjs > "$T/$t" 2>&1; echo "exit $?" >> "$T/$t") & done; (timeout 100 node sim/run.mjs > "$T/electric" 2>&1; echo "exit $?" >> "$T/electric") & wait
for f in "$T"/*; do echo "== $(basename $f): $(tail -1 $f), $(grep -c '^ok' $f) ok"; grep -vE '^ok ' $f | cut -c1-420 | head -14; done
