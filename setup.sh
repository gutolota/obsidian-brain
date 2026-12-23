#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════
#  Obsidian Brain — Setup
#
#  Installs the obsidian-brain skill family for one or more
#  coding agents. Re-running is always safe — user data
#  (config.md, rules, and policies) is never overwritten.
# ══════════════════════════════════════════════════════════
set -euo pipefail

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ── Agent definitions ────────────────────────────────────
# Format: "label|skills_dst|data_dir|data_ref|detect_cmd"
# data_ref replaces ~/.agents/obsidian-brain inside the installed Markdown.
AGENTS=(
  "Hermes Agent|${HERMES_HOME:-$HOME/.hermes}/skills|${HERMES_HOME:-$HOME/.hermes}/obsidian-brain|\${HERMES_HOME:-~/.hermes}/obsidian-brain|hermes"
  "Claude Code|$HOME/.claude/skills|$HOME/.claude/obsidian-brain|~/.claude/obsidian-brain|claude"
  "Universal — Codex, Cursor, Gemini CLI, Copilot and others|$HOME/.agents/skills|$HOME/.agents/obsidian-brain|~/.agents/obsidian-brain|"
)

# ── Banner ───────────────────────────────────────────────
echo ""
echo -e "${CYAN}┌──────────────────────────────────────────┐${NC}"
echo -e "${CYAN}│        🧠 Obsidian Brain — Setup          │${NC}"
echo -e "${CYAN}└──────────────────────────────────────────┘${NC}"
echo ""

# ── Detect installed agents ──────────────────────────────
detected=()
for entry in "${AGENTS[@]}"; do
  IFS='|' read -r label _ _ _ detect_cmd <<< "$entry"
  if [ -n "$detect_cmd" ] && command -v "$detect_cmd" &>/dev/null; then
    detected+=("$label")
  fi
done

if [ ${#detected[@]} -gt 0 ]; then
  echo -e "  ${DIM}Detected agents: ${detected[*]}${NC}"
  echo ""
fi

# ── Agent selection ──────────────────────────────────────
echo -e "  ${BOLD}Which agents do you want to install for?${NC}"
echo ""
i=1
for entry in "${AGENTS[@]}"; do
  IFS='|' read -r label _ _ _ detect_cmd <<< "$entry"
  marker=""
  if [ -n "$detect_cmd" ] && command -v "$detect_cmd" &>/dev/null; then
    marker=" ${GREEN}●${NC}"
  fi
  echo -e "    ${CYAN}$i)${NC} $label$marker"
  (( i++ ))
done
echo -e "    ${CYAN}a)${NC} All of the above"
echo ""
echo -e "  ${DIM}● = detected on this machine${NC}"
echo ""
read -rp "  Choice (e.g. 1, 1 3, a): " choice
echo ""

# Parse selection into indices (0-based)
selected=()
if [[ "$choice" == "a" || "$choice" == "all" ]]; then
  for (( j=0; j<${#AGENTS[@]}; j++ )); do selected+=("$j"); done
else
  for token in $choice; do
    if [[ "$token" =~ ^[0-9]+$ ]] && (( token >= 1 && token <= ${#AGENTS[@]} )); then
      selected+=("$(( token - 1 ))")
    fi
  done
fi

if [ ${#selected[@]} -eq 0 ]; then
  echo -e "  ${YELLOW}No valid selection — exiting.${NC}"
  exit 1
fi

# ── Install each selected agent ──────────────────────────
render() {  # render <file> <data_ref>: point the file at this agent's data directory
  local ref
  ref=$(printf '%s' "$2" | sed 's/[#&\\]/\\&/g')
  sed "s#~/\.agents/obsidian-brain#$ref#g" "$1" > "$1.tmp" && mv "$1.tmp" "$1"
}

install_agent() {
  local label="$1" skills_dst="$2" data_dir="$3" data_ref="$4"
  local stamp staged target skill_name slash_cmd md name
  stamp=$(date +%Y%m%d-%H%M%S)

  echo -e "${CYAN}── $label ${DIM}────────────────────────────────────────${NC}"
  echo ""
  mkdir -p "$skills_dst" "$data_dir"

  echo -e "  ${DIM}Installing skills...${NC}"
  for skill_src_dir in "$SCRIPT_DIR/.agents/skills"/*/; do
    skill_name=$(basename "$skill_src_dir")
    target="$skills_dst/$skill_name"
    staged=$(mktemp -d)
    cp -R "$skill_src_dir." "$staged"
    while IFS= read -r md; do render "$md" "$data_ref"; done < <(find "$staged" -name '*.md')
    # Keep a copy of any installed skill that differs from the new version.
    if [ -d "$target" ] && ! diff -rq -x __pycache__ "$staged" "$target" >/dev/null; then
      mkdir -p "$data_dir/skill-backups/$stamp"
      cp -RH "$target" "$data_dir/skill-backups/$stamp/$skill_name"  # -H: copy the content of a symlinked skill
      echo -e "    ${YELLOW}→${NC} previous $skill_name saved in $data_dir/skill-backups/$stamp"
    fi
    rm -rf "$target"
    mkdir -p "$target"
    cp -R "$staged/." "$target"
    rm -rf "$staged"
    slash_cmd=$(grep -m1 '^name:' "$target/SKILL.md" | sed 's/name: *//')
    echo -e "    ${GREEN}✓${NC} /${slash_cmd}"
  done

  echo ""
  echo -e "  ${DIM}User data (${data_dir})...${NC}"
  for name in config brain-rules channel-policy task-management-policy plugin-integration; do
    if [ -f "$data_dir/$name.md" ]; then
      echo -e "    ${YELLOW}→${NC} $name.md ${DIM}(preserved)${NC}"
    else
      cp "$SCRIPT_DIR/data/$name.md" "$data_dir/$name.md"
      render "$data_dir/$name.md" "$data_dir"  # real path: scripts do not expand variables
      echo -e "    ${GREEN}✓${NC} $name.md ${DIM}(new)${NC}"
    fi
  done
  echo ""
}

for idx in "${selected[@]}"; do
  IFS='|' read -r label skills_dst data_dir data_ref _ <<< "${AGENTS[$idx]}"
  install_agent "$label" "$skills_dst" "$data_dir" "$data_ref"
done

# ── kepano companion (Claude Code only) ─────────────────
for idx in "${selected[@]}"; do
  IFS='|' read -r label _ _ _ detect_cmd <<< "${AGENTS[$idx]}"
  if [[ "$label" == "Claude Code" ]]; then
    claude_skills_dst="$HOME/.claude/skills"
    echo -e "${CYAN}── kepano's obsidian-skills ${DIM}(Claude Code companion)${NC}${CYAN} ────${NC}"
    echo ""
    if command -v git &>/dev/null; then
      TEMP=$(mktemp -d)
      if git clone --depth=1 --quiet https://github.com/kepano/obsidian-skills.git "$TEMP" 2>/dev/null; then
        found=0
        for skill_dir in "$TEMP"/skills/*/ "$TEMP"/plugins/*/skills/*/; do
          [ -f "$skill_dir/SKILL.md" ] || continue
          found=1
          kep_name=$(basename "$skill_dir")
          if [ ! -d "$claude_skills_dst/$kep_name" ]; then
            cp -r "$skill_dir" "$claude_skills_dst/$kep_name"
            echo -e "    ${GREEN}✓${NC} $kep_name"
          else
            echo -e "    ${YELLOW}→${NC} $kep_name ${DIM}(already installed)${NC}"
          fi
        done
        rm -rf "$TEMP"
        if [ "$found" -eq 0 ]; then
          echo -e "    ${YELLOW}⚠${NC}  No skills found — see https://github.com/kepano/obsidian-skills"
        fi
      else
        echo -e "    ${YELLOW}⚠${NC}  Clone failed — install manually:"
        echo -e "    ${DIM}https://github.com/kepano/obsidian-skills${NC}"
      fi
    else
      echo -e "    ${YELLOW}⚠${NC}  git not found — skipping"
    fi
    echo ""
    break
  fi
done

# ── Summary ──────────────────────────────────────────────
echo -e "${GREEN}┌──────────────────────────────────────────┐${NC}"
echo -e "${GREEN}│          ✅  Installation complete!       │${NC}"
echo -e "${GREEN}└──────────────────────────────────────────┘${NC}"
echo ""
echo "  Next steps:"
echo ""
for idx in "${selected[@]}"; do
  IFS='|' read -r label _ data_dir _ _ <<< "${AGENTS[$idx]}"
  echo -e "  ${CYAN}$label${NC}"
  echo -e "    Edit vault path: ${DIM}$data_dir/config.md${NC}"
  echo ""
done
echo -e "  ${DIM}Re-run setup.sh anytime — config and rules are always preserved.${NC}"
echo ""
