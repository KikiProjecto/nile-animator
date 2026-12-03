#!/usr/bin/env bash
# Scaffold a Remotion project for vertical short videos (9:16, 40-55s)
set -euo pipefail

DURATION="${SHORT_VIDEO_DURATION:-45}"   # 40-55, clamped below
PROJECT_NAME="${1:-short-video}"

if ! command -v pnpm >/dev/null 2>&1 && ! command -v npm >/dev/null 2>&1; then
  echo "ERROR: Neither pnpm nor npm found. Install Node first." >&2
  exit 1
fi

if ! [[ "$DURATION" =~ ^[0-9]+$ ]] || (( DURATION < 40 || DURATION > 55 )); then
  echo "ERROR: SHORT_VIDEO_DURATION must be an integer 40-55, got '$DURATION'." >&2
  exit 1
fi

if [ -d "$PROJECT_NAME" ]; then
  echo "ERROR: Directory '$PROJECT_NAME' already exists. Choose a different name." >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -r "$SCRIPT_DIR/../project-template" "$PROJECT_NAME"
cd "$PROJECT_NAME"

if command -v pnpm >/dev/null 2>&1; then
  pnpm install
else
  npm install
fi

echo "✅ Remotion scaffold created in $PROJECT_NAME"
echo ""
echo "▶️  Render:"
echo "   cd $PROJECT_NAME"
echo "   SHORT_VIDEO_DURATION=$DURATION npx remotion render src/index.ts OpenBotExplainer out/video.mp4"
echo ""
echo "📁 Output: out/video.mp4 (1080x1920, 30fps, ${DURATION}s)"
echo "🖼️  Stills:  npx remotion still src/index.ts OpenBotExplainer out/frame.png --frame=300"
echo ""
echo "📝 Notes:"
echo "  - Composition: src/Root.tsx, content: src/Explainer.tsx (edit the BEATS table)"
echo "  - tsconfig.json at root is required by the Remotion CLI"
echo "  - First render downloads Chrome Headless Shell (needs network once)"
