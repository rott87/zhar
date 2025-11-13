# CI Badge Setup

## Публичен CI бейдж

За да покажете статуса на CI в README, използвайте:

### GitHub Actions

```markdown
![CI](https://github.com/YOUR_USERNAME/zhar/workflows/Rust%20CI%20-%20Complete/badge.svg)
```

### Shields.io (по-гъвкав)

```markdown
![CI](https://img.shields.io/github/workflow/status/YOUR_USERNAME/zhar/Rust%20CI%20-%20Complete?label=CI)
```

### Кастомен бейдж

```markdown
![CI Status](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/YOUR_USERNAME/zhar/main/.github/workflows/ci-status.json)
```

## Настройка на бейдж

1. **GitHub Actions бейдж** (автоматичен):
   - Работи автоматично след първото изпълнение на workflow
   - Формат: `https://github.com/USER/REPO/workflows/WORKFLOW_NAME/badge.svg`

2. **Shields.io бейдж** (по-контролиран):
   - Позволява custom labels и цветове
   - Формат: `https://img.shields.io/github/workflow/status/USER/REPO/WORKFLOW_NAME`

3. **Кастомен endpoint** (най-гъвкав):
   - Генерира JSON с CI статус
   - Може да се кастомизира напълно

## Добавяне в README

Добавете бейджа в началото на README.md:

```markdown
# 🇧🇬 ЖАР (Zhar)

![CI](https://github.com/zhar-dev/zhar/workflows/Rust%20CI%20-%20Complete/badge.svg)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)
![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
```

## Обновяване на бейдж

Бейджът се обновява автоматично след всяко изпълнение на workflow.

За да видите текущия статус:
- Зелен = всички тестове минават
- Червен = някои тестове не минават
- Жълт = тестовете се изпълняват

