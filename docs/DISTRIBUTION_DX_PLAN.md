# 🚢 Distribution & DX Plan

## Goals (v2.3.0)

1. **One-command install** – `curl -sSL https://git.vi-lab.eu/orion/zhar/raw/branch/main/scripts/install.sh | bash`
2. **Prebuilt artifacts** – wheels + standalone binaries + distro packages
3. **Zero-friction onboarding** – hello-world шаблони + devcontainer/codespace
4. **Package repositories** – Fedora COPR, Debian repo, Arch AUR recipes

---

## 1. Install Script (`scripts/install.sh`)

```bash
# Forgejo-first: използва raw файл от Forgejo
curl -sSL https://git.vi-lab.eu/orion/zhar/raw/branch/main/scripts/install.sh | bash
```

- Създава `~/.zhar-cli` virtualenv, инсталира последния tag (или зададен `ZHAR_INSTALL_REF`).
- Добавя shell snippet за `PATH`.
- Проверява за `python3`, `pip`, `git` и отпечатва инструкции при липсващи зависимости.

## 2. Hello-world Templates

- `templates/hello-world/hello_world.zhar` + README с инструкции (`zhar run hello_world.zhar`).
- Използва се от `zhar init --template hello-world` (TODO) и документация.

## 3. Dev Containers / Codespaces

- `.devcontainer/devcontainer.json` + Dockerfile на базата на `mcr.microsoft.com/devcontainers/python:3.11`.
- Installs build-essential, git, pip deps (`pip install -e ".[dev]"`), exposes port 1001 (playground).
- Codespaces/VS Code users получават готова среда за изучаване на езика или работа по core.

## 4. Prebuilt Binaries & Packages

| Target | Artifact | Tooling | Status |
|--------|----------|---------|--------|
| Python wheels | `zhar-core-*.whl` (manylinux, macOS, Windows) | `release.yml` (maturin) | ✅ |
| Standalone binaries | `zhar` CLI (PyInstaller / Nuitka) | `scripts/build_cli_binary.sh` (TODO) | 🔄 |
| Fedora/Debian/Arch | RPM/DEB/PKGBUILD | `packaging/{fedora,debian,arch}` (templates) | 📝 план |

### Packaging outline

- **Fedora COPR:** spec file + `%prep` installing wheel; build pipeline triggered off tags.
- **Debian/Ubuntu:** `debian/control`, `dh-virtualenv` packaging; hosted in `packages.zhar.bg`.
- **Arch:** PKGBUILD referencing tagged tarball, published to AUR.

## 5. Automation Checklist

- [ ] Add release job uploading CLI binaries (`build_cli_binary.sh`).
- [ ] Add packaging recipes + docs.
- [ ] Document verification steps (install script integrity, GPG signatures for packages).

---

Следващи стъпки: автоматизиране на packaging pipeline и включване в release checklist.

