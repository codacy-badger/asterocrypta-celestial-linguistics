#!/usr/bin/env bash
# Emergency mitigation helper for CVE-2026-31431 / "Copy Fail".
# Purpose: block the vulnerable algif_aead kernel module, verify state,
# and optionally trigger a distro kernel update.
#
# Usage:
#   sudo bash scripts/security/mitigate-copyfail-cve-2026-31431.sh
#   sudo bash scripts/security/mitigate-copyfail-cve-2026-31431.sh --update-kernel
#   sudo bash scripts/security/mitigate-copyfail-cve-2026-31431.sh --update-kernel --reboot
#   bash scripts/security/mitigate-copyfail-cve-2026-31431.sh --audit

set -euo pipefail

CONF_FILE="/etc/modprobe.d/disable-algif-aead.conf"
DO_UPDATE=0
DO_REBOOT=0
AUDIT_ONLY=0

log() { printf '[copyfail] %s\n' "$*"; }
warn() { printf '[copyfail][warn] %s\n' "$*" >&2; }
fatal() { printf '[copyfail][error] %s\n' "$*" >&2; exit 1; }

require_root() {
  if [ "${EUID:-$(id -u)}" -ne 0 ]; then
    fatal "Run as root. Example: sudo bash $0"
  fi
}

usage() {
  cat <<'USAGE'
CVE-2026-31431 / Copy Fail mitigation helper

Options:
  --audit          Show current status only. No changes.
  --update-kernel  Run the distro kernel/security update command.
  --reboot         Reboot after successful update. Only valid with --update-kernel.
  -h, --help       Show this help.

Default action:
  Writes /etc/modprobe.d/disable-algif-aead.conf,
  unloads algif_aead if loaded, and verifies the block.
USAGE
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --audit) AUDIT_ONLY=1 ;;
    --update-kernel) DO_UPDATE=1 ;;
    --reboot) DO_REBOOT=1 ;;
    -h|--help) usage; exit 0 ;;
    *) fatal "Unknown option: $1" ;;
  esac
  shift
done

if [ "$DO_REBOOT" -eq 1 ] && [ "$DO_UPDATE" -ne 1 ]; then
  fatal "--reboot requires --update-kernel"
fi

print_host_info() {
  log "Host: $(hostname 2>/dev/null || echo unknown)"
  log "Kernel: $(uname -r)"
  if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    log "OS: ${PRETTY_NAME:-unknown}"
  fi
}

check_status() {
  log "Checking algif_aead module block..."
  if command -v modprobe >/dev/null 2>&1; then
    MODPROBE_RESULT="$(modprobe -n -v algif_aead 2>&1 || true)"
    printf '%s\n' "$MODPROBE_RESULT"
    case "$MODPROBE_RESULT" in
      *'/bin/false'*|*'/bin/true'*) log "Module load override is present." ;;
      *) warn "Module load override was not detected." ;;
    esac
  else
    warn "modprobe not found. Cannot verify module override."
  fi

  if command -v lsmod >/dev/null 2>&1 && lsmod | awk '{print $1}' | grep -qx 'algif_aead'; then
    warn "algif_aead is currently loaded. Attempting unload requires mitigation mode."
  else
    log "algif_aead is not loaded."
  fi

  log "Checking visible AF_ALG users, if tooling exists..."
  if command -v lsof >/dev/null 2>&1; then
    lsof -nP 2>/dev/null | grep AF_ALG || log "No AF_ALG users visible via lsof."
  else
    log "lsof not installed; skipping AF_ALG user check."
  fi
}

write_mitigation() {
  require_root
  log "Writing module block to ${CONF_FILE}"
  cat > "$CONF_FILE" <<'EOF'
# Emergency mitigation for CVE-2026-31431 / Copy Fail.
# Blocks the algif_aead kernel crypto module from being loaded.
install algif_aead /bin/false
blacklist algif_aead
EOF

  log "Trying to unload algif_aead if already loaded..."
  modprobe -r algif_aead 2>/dev/null || true

  if command -v dracut >/dev/null 2>&1; then
    log "dracut detected. Initramfs rebuild may be needed on some systems after kernel updates."
  fi
  if command -v update-initramfs >/dev/null 2>&1; then
    log "update-initramfs detected. Initramfs rebuild may be needed on some systems after kernel updates."
  fi
}

update_kernel() {
  require_root
  log "Starting distro kernel/security update. Review package manager output carefully."

  if command -v apt-get >/dev/null 2>&1; then
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get -y full-upgrade
  elif command -v dnf >/dev/null 2>&1; then
    dnf -y update 'kernel*'
  elif command -v yum >/dev/null 2>&1; then
    yum -y update 'kernel*'
  elif command -v zypper >/dev/null 2>&1; then
    zypper --non-interactive refresh
    zypper --non-interactive patch --category security
  elif command -v pacman >/dev/null 2>&1; then
    pacman -Syu --noconfirm
  elif command -v apk >/dev/null 2>&1; then
    apk update
    apk upgrade
  else
    fatal "Unsupported package manager. Patch manually using your distro's security kernel package."
  fi

  log "Kernel update command completed. Current running kernel is still: $(uname -r)"
  log "A reboot is required to run the newly installed kernel."
}

main() {
  print_host_info

  if [ "$AUDIT_ONLY" -eq 1 ]; then
    check_status
    exit 0
  fi

  write_mitigation
  check_status

  if [ "$DO_UPDATE" -eq 1 ]; then
    update_kernel
  fi

  if [ "$DO_REBOOT" -eq 1 ]; then
    log "Reboot requested. Rebooting now."
    reboot
  fi

  log "Done. If a kernel update was installed, reboot and run with --audit afterward."
}

main "$@"
