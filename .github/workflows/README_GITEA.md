# Gitea/Forgejo Actions Setup

## Разлики от GitHub Actions

Gitea/Forgejo Actions са съвместими с GitHub Actions, но има някои разлики:

### 1. Runner Registration

**GitHub:**
```
https://github.com/USER/REPO/settings/actions/runners/new
```

**Gitea/Forgejo:**
```
https://git.vi-lab.eu/USER/REPO/settings/actions/runners
```

### 2. Badge URLs

**GitHub:**
```markdown
![CI](https://github.com/USER/REPO/workflows/WORKFLOW/badge.svg)
```

**Gitea/Forgejo:**
Gitea/Forgejo не поддържа автоматични badges като GitHub. Използвайте:

```markdown
![CI](https://img.shields.io/badge/CI-passing-brightgreen)
```

Или създайте custom badge endpoint.

### 3. Runner Setup

Runner setup е идентичен, но URL-ът е различен:

```bash
./config.sh --url https://git.vi-lab.eu/orion/zhar --token YOUR_TOKEN
```

## Конфигурация за Gitea/Forgejo

### Workflow файл

Workflow файлът `.github/workflows/rust-ci-complete.yml` работи без промени в Gitea/Forgejo.

### Setup Script

Setup script-ът `scripts/setup_self_hosted_runner.sh` е актуализиран за Gitea:

```bash
GITEA_REPO="orion/zhar"
GITEA_URL="https://git.vi-lab.eu"
```

## Проверка

След регистрация на runner:

1. Проверете в Gitea: `Settings` → `Actions` → `Runners`
2. Runner трябва да е онлайн и idle
3. Labels: `self-hosted`, `ubuntu-latest`, `linux`

## Тестване

```bash
# Push промяна
git commit --allow-empty -m "test: trigger CI"
git push

# Проверете в Gitea: Actions tab
```

## Допълнителни ресурси

- [Gitea Actions Documentation](https://docs.gitea.com/usage/actions/overview)
- [Forgejo Actions Documentation](https://forgejo.org/docs/latest/user/actions/)

