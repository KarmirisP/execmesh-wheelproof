#!/bin/bash
set -e

echo "═══════════════════════════════════════════════════"
echo " ExecMesh × WheelProof — GitHub Repository Setup"
echo " Patent Pending: US 63/923,732"
echo "═══════════════════════════════════════════════════"
echo ""

REPO_NAME="${1:-execmesh-wheelproof}"
GITHUB_USER="${2:-your-github-username}"

echo "This script will:"
echo "  1. Initialize a git repo from the public package"
echo "  2. Verify no proprietary binaries are included"
echo "  3. Create the initial commit"
echo "  4. Show you the push command"
echo ""

# ── Step 1: Check we're in the right directory ──
if [ ! -f "README.md" ] || [ ! -f "LICENSE" ]; then
    echo "[ERROR] Run this from the repo root directory (where README.md is)"
    exit 1
fi

# ── Step 2: Safety check — ensure no proprietary files ──
echo "[*] Safety check: scanning for proprietary files..."
DANGEROUS_FILES=(
    "poly_engine"
    "prime_engine"
    "naive_engine"
    "naive_poly_engine"
    "private_key.pem"
    "*.sig"
    "wheel_engine.py"      # the full production engine
    "cpp_bridge.py"        # C++ bridge with binary paths
)

FOUND_DANGEROUS=0
for pattern in "${DANGEROUS_FILES[@]}"; do
    matches=$(find . -name "$pattern" -not -path "./.git/*" 2>/dev/null)
    if [ -n "$matches" ]; then
        echo "    ⚠ FOUND: $matches"
        FOUND_DANGEROUS=1
    fi
done

if [ "$FOUND_DANGEROUS" -eq 1 ]; then
    echo ""
    echo "    [WARNING] Proprietary files detected!"
    echo "    These should NOT be committed to a public repo."
    echo "    Remove them or add them to .gitignore before proceeding."
    read -p "    Continue anyway? (y/N): " confirm
    if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
        exit 1
    fi
else
    echo "    ✓ No proprietary files found. Safe to proceed."
fi

# ── Step 3: Initialize git ──
echo ""
echo "[*] Initializing git repository..."
git init
git add -A
git status

echo ""
echo "[*] Creating initial commit..."
git commit -m "Initial release: ExecMesh × WheelProof integration demo

- Reference implementation of the Admissible Residue Torus
- Flask API server with paired benchmark endpoints
- React dashboard with 4-tab demo (Full Stack, BN Curve, Benchmark, Triplets)
- Benchmark results: 7.31x median speedup at 100-digit scale (p=5e-5)
- Bridge inference: basis invariance confirmed across 4 prime bases
- LaTeX paper source for arXiv submission
- Playwright-based demo video recorder

Patent Pending: US 63/923,732"

echo ""
echo "═══════════════════════════════════════════════════"
echo " READY TO PUSH"
echo "═══════════════════════════════════════════════════"
echo ""
echo "Step 1: Create a repo on GitHub:"
echo "  https://github.com/new"
echo "  Name: $REPO_NAME"
echo "  Visibility: Public"
echo "  Do NOT initialize with README"
echo ""
echo "Step 2: Push:"
echo "  git remote add origin https://github.com/$GITHUB_USER/$REPO_NAME.git"
echo "  git branch -M main"
echo "  git push -u origin main"
echo ""
echo "Step 3: Add topics on GitHub:"
echo "  cryptography, zero-knowledge-proofs, prime-numbers,"
echo "  number-theory, barreto-naehrig, elliptic-curves"
echo ""
