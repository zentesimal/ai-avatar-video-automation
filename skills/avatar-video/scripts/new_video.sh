#!/bin/bash
# Start a new avatar video folder with its HyperFrames edit ready.
#   new_video.sh VIDEO_DIR
# Creates VIDEO_DIR/{voices,avatar} and VIDEO_DIR/mockup with fonts, effects, hyperframes.json,
# package.json, meta.json and gen.py (copied from the skill's template). Never overwrites.
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
v="$1"; [ -z "$v" ] && { echo "usage: new_video.sh VIDEO_DIR"; exit 1; }
[ -e "$v/mockup" ] && { echo "$v/mockup already exists"; exit 1; }
name=$(basename "$v")
mkdir -p "$v/voices" "$v/avatar" "$v/mockup/compositions" "$v/mockup/renders" "$v/mockup/assets/cams" "$v/mockup/assets/bgm" "$v/mockup/assets/blog"
cp -r "$SKILL/template/assets/fonts" "$SKILL/template/assets/sfx" "$v/mockup/assets/"
cp "$SKILL/template/hyperframes.json" "$v/mockup/"
sed "s|__SKILL__|$SKILL|" "$SKILL/template/gen.py" > "$v/mockup/gen.py"
cat > "$v/mockup/package.json" <<EOF
{
  "name": "$name",
  "private": true,
  "type": "module",
  "scripts": { "check": "npx --yes hyperframes@0.10.10 check", "render": "npx --yes hyperframes@0.10.10 render" }
}
EOF
echo "{\"id\":\"$name\",\"name\":\"$name\",\"createdAt\":\"$(date -u +%Y-%m-%dT%H:%M:%S.000Z)\"}" > "$v/mockup/meta.json"
echo "created $v (voices/, avatar/, mockup/)"
