# Platforms, Deployment, Desktop Multi-Connection, and Updating

## Contents
- OS Support Matrix & Distribution Paths
- Install Layouts & Package Management (PM)
- Desktop Multi-Connection & Updating

## OS Support Matrix & Distribution Paths

| Platform | Tier | Supported Installers | Notes & Constraints |
|---|---|---|---|
| **macOS (Apple Silicon `arm64`)** | Tier 1 | Desktop DMG (`Hermes Agent.app`, macOS 13+) or `install.sh` | Intel Macs (`x86_64`) and macOS <=12 have NO Desktop bundle—use `install.sh` |
| **Windows 10 / 11 (`x64`, `arm64`)** | Tier 1 | Microsoft Store / `.appinstaller` MSIX (Win 11 22H2+ only), `install.ps1`, or WSL2 | Win 10 & pre-22H2 Win 11 must use `install.ps1` or WSL2; gateway installs as login Scheduled Task |
| **Linux / WSL2 (`x64`, `arm64`)** | Tier 1 | `install.sh` (Ubuntu/Debian/glibc+systemd) | AppImages require Ubuntu 22.04/Debian 12 (`glibc 2.35+`, CUDA/ROCm `2.38+`) on x64 or Ubuntu 24.04/Debian 13 (`glibc 2.39+`) on arm64 (not on download pages yet—use `install.sh` or `scripts/build-bundle.sh`; use `install.sh` on headless/musl) |
| **Docker (`x64`, `arm64`)** | Tier 1 | `docker pull nousresearch/hermes-agent` | Data mounted at `/opt/data/`; update by replacing container image (`hermes update` unsupported) |
| **Nix / NixOS** | Tier 2 | Official flake (`github:NousResearch/hermes-agent`) + NixOS / Home Manager modules | Native or container mode; Nix owns runtime & updates |
| **Android / Termux (`aarch64`)** | Tier 2 | Signed APT repo on `hermes-assets.nousresearch.com` → `pkg install hermes-agent` | Currently broken and stable release URLs 404 (canary only); do NOT use `install.sh`; only updated on releases cut with `--with termux` |

**Unsupported (never suggest):** `pip install hermes-agent`, `uv tool install`, `brew install`, AUR, 32-bit x86 (including 32-bit macOS), Intel macOS or macOS `<=12` Desktop bundles, non-aarch64 Termux.

## Install Layouts & Package Management (PM)

The source installer bootstraps `uv` and Hermes's **PM** (Package Manager), which pins Python (3.14), Node.js, npm, pnpm, ripgrep, FFmpeg, Chromium (Chrome for Testing), and `cua-driver` via SHA-256 locks (`pm/lock.json`).
- Skip optional heavy tools at install time: `--skip-browser` / `--skip-computer-use` (remembered across updates; restore via `hermes pm install chromium` / `hermes pm install cua-driver`).
- Repair damaged environments without deleting user data: `hermes pm repair` (never delete `~/.hermes` to fix an app install).
- Custom locations: `--dir <checkout>` (POSIX) / `-InstallDir` & `-HermesHome` (Windows); `HERMES_HOME` sets data directory independently.
- Switch a packaged/Desktop install to a separate source checkout without overwriting user data: follow the `switching-to-source` workflow by **sourcing** the activation script in the cloned repo: `source ./activate` (Bash/Zsh), `source ./activate.fish` (fish), or `. .\activate.ps1` (PowerShell — dot-sourcing required).

## Desktop Multi-Connection & Updating

- **Hermes Desktop multi-connection:** One Desktop app connects simultaneously to the local runtime, LAN/VPS hosts (`hermes webapp` behind HTTPS), SSH hosts (`hermes gateway attach` over SSH tunnel), and Hermes Cloud instances via **Settings → Machines**. Connections stay open in parallel with automatic reconnect.
- **Execution on This Computer:** Allows a remote or Hermes Cloud agent to execute commands and edit files locally on the machine running Hermes Desktop.
- **Updating:**
  - Source installs: `hermes update` (tracks stable releases by default; `hermes update --set-channel main` persists tracking `main`, whereas `--channel main` is one-shot without saving). Takes automatic pre-update SQLite snapshots (`state-snapshots/`), but skips DBs >1 GiB (pass `hermes update --backup` for large DBs). Gateway `state.db` schema upgrades forbid rollback (`incompatible_saved_state`).
  - Desktop bundles: in-app updater (stable and canary are separate application identities).
  - Docker / Nix: pull new image / update flake input and rebuild.
