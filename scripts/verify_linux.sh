#!/usr/bin/env bash
# ==============================================================================
# Script Verifikasi Integrasi Linux Fundamental — Cyber Hygiene Scorecard
# Penanggung Jawab: Ryamizard Novriyanto (4332611008)
#
# Fungsi:
# Membantu demonstrasi & pengecekan direktori laporan (`mkdir`), daftar file &
# permission (`ls -l`), pengaturan hak akses terbatas (`chmod 600`), serta
# pembacaan isi laporan (`cat`) di terminal Linux.
# ==============================================================================

set -euo pipefail

REPORTS_DIR="reports"

echo "=== [1/4] Memastikan direktori '$REPORTS_DIR' tersedia (mkdir -p) ==="
mkdir -p "$REPORTS_DIR"

echo "=== [2/4] Daftar file dan permission (ls -l) ==="
ls -l "$REPORTS_DIR"

echo "=== [3/4] Verifikasi permission file laporan (harus 600) ==="
shopt -s nullglob
files=("$REPORTS_DIR"/scorecard_*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "Belum ada file laporan. Jalankan: python3 src/main.py"
    exit 0
fi

status=0
for f in "${files[@]}"; do
    perm=$(stat -c '%a' "$f")
    if [ "$perm" = "600" ]; then
        echo "[OK]    $f -> $perm"
    else
        echo "[GAGAL] $f -> $perm (seharusnya 600)"
        status=1
    fi
done

echo "=== [4/4] Isi laporan terbaru (cat) ==="
latest=$(ls -t "${files[@]}" | head -n 1)
echo "File: $latest"
cat "$latest"

exit $status
