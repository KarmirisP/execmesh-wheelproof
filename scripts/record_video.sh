#!/bin/bash
set -e

echo "═══════════════════════════════════════════════════"
echo " ExecMesh × WheelProof — Demo Video Recorder"
echo " Patent Pending: US 63/923,732"
echo "═══════════════════════════════════════════════════"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_URL="${1:-http://localhost:3000}"
BACKEND_URL="${2:-http://localhost:5001}"
OUTPUT_DIR="${3:-$SCRIPT_DIR/../demo_video}"
WIDTH="${4:-1440}"
HEIGHT="${5:-900}"

echo ""
echo "[Config]"
echo "  Frontend: $FRONTEND_URL"
echo "  Backend:  $BACKEND_URL"
echo "  Output:   $OUTPUT_DIR"
echo "  Size:     ${WIDTH}x${HEIGHT}"
echo ""

# ── Step 1: Check servers are running ──
echo "[*] Step 1: Checking servers..."
if ! curl -s "$BACKEND_URL/health" > /dev/null 2>&1; then
    echo "    ✗ Backend not running at $BACKEND_URL"
    echo "    Start it first: cd backend && python3 app.py"
    exit 1
fi
echo "    ✓ Backend OK"

if ! curl -s "$FRONTEND_URL" > /dev/null 2>&1; then
    echo "    ✗ Frontend not running at $FRONTEND_URL"
    echo "    Start it first: cd frontend && npm run dev"
    exit 1
fi
echo "    ✓ Frontend OK"

# ── Step 2: Install Playwright ──
echo "[*] Step 2: Ensuring Playwright is installed..."
pip install playwright --quiet 2>/dev/null || pip install playwright --break-system-packages --quiet
playwright install chromium 2>/dev/null || python3 -m playwright install chromium

# ── Step 3: Record ──
echo "[*] Step 3: Recording demo..."
echo ""
python3 "$SCRIPT_DIR/record_demo.py" \
    --frontend "$FRONTEND_URL" \
    --output "$OUTPUT_DIR" \
    --width "$WIDTH" \
    --height "$HEIGHT"

echo ""
echo "═══════════════════════════════════════════════════"
echo " RECORDING COMPLETE"
echo "═══════════════════════════════════════════════════"
echo ""
echo "Files:"
echo "  Video:       $OUTPUT_DIR/demo.webm"
echo "  Screenshots: $OUTPUT_DIR/screenshots/"
echo ""
echo "Post-production:"
echo "  1. Convert to MP4:"
echo "     ffmpeg -i $OUTPUT_DIR/demo.webm -c:v libx264 -crf 18 $OUTPUT_DIR/demo.mp4"
echo ""
echo "  2. Add voiceover + music:"
echo "     ffmpeg -i $OUTPUT_DIR/demo.mp4 -i voiceover.mp3 -i music.mp3 \\"
echo "       -filter_complex '[1:a]volume=1.0[voice];[2:a]volume=0.15[bg];[voice][bg]amix=inputs=2[a]' \\"
echo "       -map 0:v -map '[a]' -c:v copy -c:a aac -shortest $OUTPUT_DIR/final.mp4"
echo ""
echo "  3. Use screenshots in pitch deck (Google Slides / Canva)"
