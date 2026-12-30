#!/usr/bin/env bash
# Instala las skills de terceros que complementan el kit (docs/skills-externas.md). Con --global, para todos los proyectos.
set -euo pipefail
global=()
fallos=()
[ "${1:-}" = "--global" ] && global=(--global)
instala() {
  local repo=$1; shift
  echo "== $repo: $*"
  npx --yes skills add "$repo" --skill "$@" --agent claude-code --yes ${global[@]+"${global[@]}"} </dev/null || fallos+=("$repo")
}
instala coreyhaines31/marketingskills ads ad-creative analytics copywriting copy-editing content-strategy social seo-audit ai-seo
instala mbfinotti/advertising-skills ad-hook-analyzer
instala samber/cc-skills copywriting-hooks
instala social-media-skills/skills short-form-video-script
instala motion-team/creative-strategy-skills visual-formats creative-mechanics
# Con la carpeta directa: desde la raíz de ese repo el instalador falla.
instala https://github.com/autonnel/autonnel-skills/tree/main/landing-page-conversion-audit landing-page-conversion-audit
instala remotion-dev/skills remotion-best-practices
if [ ${#fallos[@]} -gt 0 ]; then
  echo "No se instalaron: ${fallos[*]}. El kit funciona sin ellas."
  exit 1
fi
