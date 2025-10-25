# Release Procedure
1) Увери се, че CI е зелено (pytest + coverage).
2) Обнови CHANGELOG.md.
3) Повиши версията в `pyproject.toml` (ако има) и тагни: `git tag -a X.Y.Z -m "..."`
4) `git push --tags` и merge на feature клона.
5) Създай релийз артефакт (wheel) при нужда: `python -m build`.
