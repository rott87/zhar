#!/usr/bin/env python3
"""
ZPM Semver Validation - пълна валидация и анализ на версии.

Поддържа:
- Валидация на версии при publish
- Breaking change detection
- Version bump suggestions
- Range intersection за conflict resolution
- Pre-release ordering
- Compatibility analysis
"""
from __future__ import annotations

import re
from typing import Optional, List, Tuple, Set, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from difflib import unified_diff

from .semver import Semver, VersionRange, VersionRangeSet, parse_version


class ChangeType(Enum):
    """Тип на промяна."""
    MAJOR = "major"      # Breaking change
    MINOR = "minor"      # New feature, backwards compatible
    PATCH = "patch"      # Bug fix
    NONE = "none"        # Няма промяна


class BreakingChangeType(Enum):
    """Тип на breaking change."""
    FUNCTION_REMOVED = "function_removed"
    FUNCTION_SIGNATURE_CHANGED = "function_signature_changed"
    CLASS_REMOVED = "class_removed"
    METHOD_REMOVED = "method_removed"
    PARAMETER_REMOVED = "parameter_removed"
    PARAMETER_TYPE_CHANGED = "parameter_type_changed"
    RETURN_TYPE_CHANGED = "return_type_changed"
    CONSTANT_REMOVED = "constant_removed"
    BEHAVIOR_CHANGED = "behavior_changed"


@dataclass
class VersionValidationResult:
    """Резултат от валидация на версия."""
    is_valid: bool
    version: Optional[Semver] = None
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def add_error(self, error: str) -> None:
        """Добавяне на грешка."""
        self.errors.append(error)
        self.is_valid = False
    
    def add_warning(self, warning: str) -> None:
        """Добавяне на предупреждение."""
        self.warnings.append(warning)


@dataclass
class BreakingChange:
    """Информация за breaking change."""
    change_type: BreakingChangeType
    description: str
    old_signature: Optional[str] = None
    new_signature: Optional[str] = None
    location: Optional[str] = None


@dataclass
class VersionBumpSuggestion:
    """Предложение за bump на версия."""
    current_version: Semver
    suggested_version: Semver
    change_type: ChangeType
    reasons: List[str] = field(default_factory=list)
    breaking_changes: List[BreakingChange] = field(default_factory=list)
    new_features: List[str] = field(default_factory=list)
    bug_fixes: List[str] = field(default_factory=list)


@dataclass
class RangeIntersectionResult:
    """Резултат от intersection на version ranges."""
    has_intersection: bool
    intersection: Optional[VersionRange] = None
    conflicting_ranges: List[Tuple[str, str]] = field(default_factory=list)


class SemverValidator:
    """Валидатор за Semver версии."""
    
    # Pattern за валидна semver версия (Semver 2.0.0)
    SEMVER_PATTERN = re.compile(
        r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
        r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
        r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
        r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
    )
    
    # Валидни prerelease идентификатори
    VALID_PRERELEASE_PREFIXES = [
        "alpha", "beta", "rc", "dev", "pre",
        "алфа", "бета", "рк", "дев",  # Български
    ]
    
    def validate_version_string(self, version_str: str) -> VersionValidationResult:
        """
        Пълна валидация на версия string.
        
        Args:
            version_str: Версия като string
        
        Returns:
            VersionValidationResult
        """
        result = VersionValidationResult(is_valid=True)
        
        # Премахване на 'v' prefix ако има
        clean_version = version_str.lstrip("vV")
        
        # Проверка за празен string
        if not clean_version:
            result.add_error("Версията не може да бъде празна")
            return result
        
        # Проверка на pattern
        match = self.SEMVER_PATTERN.match(clean_version)
        if not match:
            result.add_error(
                f"Невалиден формат на версия: '{version_str}'. "
                "Очакван формат: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]"
            )
            return result
        
        try:
            result.version = parse_version(clean_version)
        except ValueError as e:
            result.add_error(str(e))
            return result
        
        # Допълнителни проверки
        major = result.version.major
        minor = result.version.minor
        patch = result.version.patch
        
        # Предупреждение за 0.x.x версии
        if major == 0:
            result.add_warning(
                "Версия 0.x.x показва, че API-то не е стабилно. "
                "Breaking changes могат да се случат във всяка minor версия."
            )
        
        # Проверка на prerelease
        if result.version.prerelease:
            self._validate_prerelease(result.version.prerelease, result)
        
        # Проверка на build metadata
        if result.version.build:
            self._validate_build_metadata(result.version.build, result)
        
        return result
    
    def _validate_prerelease(self, prerelease: str, result: VersionValidationResult) -> None:
        """Валидация на prerelease идентификатор."""
        parts = prerelease.split(".")
        
        for part in parts:
            # Проверка за водеща нула в числа
            if part.isdigit() and len(part) > 1 and part[0] == "0":
                result.add_error(
                    f"Prerelease идентификатор '{part}' не може да има водеща нула"
                )
        
        # Предупреждение за нестандартни prefixes
        first_part = parts[0].lower()
        is_standard = any(
            first_part.startswith(prefix)
            for prefix in self.VALID_PRERELEASE_PREFIXES
        )
        
        if not is_standard and not first_part.isdigit():
            result.add_warning(
                f"Prerelease идентификатор '{parts[0]}' не е стандартен. "
                f"Препоръчителни: {', '.join(self.VALID_PRERELEASE_PREFIXES[:5])}"
            )
    
    def _validate_build_metadata(self, build: str, result: VersionValidationResult) -> None:
        """Валидация на build metadata."""
        # Build metadata може да съдържа само alphanumeric и hyphen
        if not re.match(r"^[0-9a-zA-Z-]+(\.[0-9a-zA-Z-]+)*$", build):
            result.add_error(
                f"Невалиден build metadata: '{build}'. "
                "Може да съдържа само букви, цифри, тирета и точки."
            )
    
    def validate_version_bump(
        self,
        current: str,
        new: str,
        breaking_changes: Optional[List[BreakingChange]] = None,
    ) -> VersionValidationResult:
        """
        Валидация на version bump.
        
        Args:
            current: Текуща версия
            new: Нова версия
            breaking_changes: Списък от breaking changes
        
        Returns:
            VersionValidationResult
        """
        result = VersionValidationResult(is_valid=True)
        
        # Валидация на двете версии
        current_result = self.validate_version_string(current)
        if not current_result.is_valid:
            result.add_error(f"Невалидна текуща версия: {current_result.errors}")
            return result
        
        new_result = self.validate_version_string(new)
        if not new_result.is_valid:
            result.add_error(f"Невалидна нова версия: {new_result.errors}")
            return result
        
        current_ver = current_result.version
        new_ver = new_result.version
        result.version = new_ver
        
        # Новата версия трябва да е по-голяма
        if new_ver <= current_ver:
            result.add_error(
                f"Новата версия ({new}) трябва да е по-голяма от текущата ({current})"
            )
            return result
        
        # Определяне на типа bump
        bump_type = self._determine_bump_type(current_ver, new_ver)
        
        # Проверка за breaking changes
        if breaking_changes:
            if bump_type == ChangeType.PATCH:
                result.add_error(
                    "Breaking changes изискват MAJOR bump, но е направен PATCH bump"
                )
            elif bump_type == ChangeType.MINOR:
                if current_ver.major > 0:
                    result.add_error(
                        "Breaking changes изискват MAJOR bump, но е направен MINOR bump"
                    )
                else:
                    result.add_warning(
                        "Breaking changes в 0.x версии могат да бъдат MINOR bump"
                    )
        
        return result
    
    def _determine_bump_type(self, current: Semver, new: Semver) -> ChangeType:
        """Определяне на типа bump."""
        if new.major > current.major:
            return ChangeType.MAJOR
        elif new.minor > current.minor:
            return ChangeType.MINOR
        elif new.patch > current.patch:
            return ChangeType.PATCH
        else:
            return ChangeType.NONE


class BreakingChangeDetector:
    """Детектор за breaking changes в код."""
    
    def __init__(self):
        """Инициализация на детектора."""
        # Patterns за откриване на публичен API
        self.function_pattern = re.compile(
            r"^функция\s+(\w+)\s*\((.*?)\)",
            re.MULTILINE | re.UNICODE
        )
        self.class_pattern = re.compile(
            r"^клас\s+(\w+)",
            re.MULTILINE | re.UNICODE
        )
        self.constant_pattern = re.compile(
            r"^константа\s+(\w+)",
            re.MULTILINE | re.UNICODE
        )
    
    def detect_breaking_changes(
        self,
        old_code: str,
        new_code: str,
    ) -> List[BreakingChange]:
        """
        Откриване на breaking changes между две версии на код.
        
        Args:
            old_code: Стара версия на кода
            new_code: Нова версия на кода
        
        Returns:
            Списък от BreakingChange
        """
        changes = []
        
        # Извличане на API елементи
        old_functions = self._extract_functions(old_code)
        new_functions = self._extract_functions(new_code)
        
        old_classes = self._extract_classes(old_code)
        new_classes = self._extract_classes(new_code)
        
        old_constants = self._extract_constants(old_code)
        new_constants = self._extract_constants(new_code)
        
        # Проверка за премахнати функции
        for func_name, func_sig in old_functions.items():
            if func_name not in new_functions:
                changes.append(BreakingChange(
                    change_type=BreakingChangeType.FUNCTION_REMOVED,
                    description=f"Функцията '{func_name}' е премахната",
                    old_signature=func_sig,
                    location=func_name,
                ))
            elif old_functions[func_name] != new_functions[func_name]:
                changes.append(BreakingChange(
                    change_type=BreakingChangeType.FUNCTION_SIGNATURE_CHANGED,
                    description=f"Сигнатурата на '{func_name}' е променена",
                    old_signature=old_functions[func_name],
                    new_signature=new_functions[func_name],
                    location=func_name,
                ))
        
        # Проверка за премахнати класове
        for class_name in old_classes:
            if class_name not in new_classes:
                changes.append(BreakingChange(
                    change_type=BreakingChangeType.CLASS_REMOVED,
                    description=f"Класът '{class_name}' е премахнат",
                    location=class_name,
                ))
        
        # Проверка за премахнати константи
        for const_name in old_constants:
            if const_name not in new_constants:
                changes.append(BreakingChange(
                    change_type=BreakingChangeType.CONSTANT_REMOVED,
                    description=f"Константата '{const_name}' е премахната",
                    location=const_name,
                ))
        
        return changes
    
    def _extract_functions(self, code: str) -> Dict[str, str]:
        """Извличане на функции от код."""
        functions = {}
        for match in self.function_pattern.finditer(code):
            name = match.group(1)
            params = match.group(2)
            functions[name] = f"функция {name}({params})"
        return functions
    
    def _extract_classes(self, code: str) -> Set[str]:
        """Извличане на класове от код."""
        classes = set()
        for match in self.class_pattern.finditer(code):
            classes.add(match.group(1))
        return classes
    
    def _extract_constants(self, code: str) -> Set[str]:
        """Извличане на константи от код."""
        constants = set()
        for match in self.constant_pattern.finditer(code):
            constants.add(match.group(1))
        return constants


class VersionBumpAdvisor:
    """Съветник за version bump."""
    
    def __init__(self):
        """Инициализация на съветника."""
        self.validator = SemverValidator()
        self.breaking_detector = BreakingChangeDetector()
    
    def suggest_bump(
        self,
        current_version: str,
        old_code: Optional[str] = None,
        new_code: Optional[str] = None,
        commit_messages: Optional[List[str]] = None,
        explicit_changes: Optional[Dict[str, List[str]]] = None,
    ) -> VersionBumpSuggestion:
        """
        Предложение за version bump базирано на промени.
        
        Args:
            current_version: Текуща версия
            old_code: Стара версия на кода
            new_code: Нова версия на кода
            commit_messages: Commit съобщения
            explicit_changes: Явно посочени промени
        
        Returns:
            VersionBumpSuggestion
        """
        current = parse_version(current_version)
        
        breaking_changes = []
        new_features = []
        bug_fixes = []
        
        # Анализ на код промени
        if old_code and new_code:
            breaking_changes = self.breaking_detector.detect_breaking_changes(
                old_code, new_code
            )
        
        # Анализ на commit messages
        if commit_messages:
            for msg in commit_messages:
                msg_lower = msg.lower()
                
                # Conventional commits format
                if msg_lower.startswith("feat:") or msg_lower.startswith("feature:"):
                    new_features.append(msg)
                elif msg_lower.startswith("fix:") or msg_lower.startswith("bugfix:"):
                    bug_fixes.append(msg)
                elif "breaking" in msg_lower or "!:" in msg:
                    breaking_changes.append(BreakingChange(
                        change_type=BreakingChangeType.BEHAVIOR_CHANGED,
                        description=msg,
                    ))
                
                # Български patterns
                elif "нова функция" in msg_lower or "добавено" in msg_lower:
                    new_features.append(msg)
                elif "поправка" in msg_lower or "коригиран" in msg_lower:
                    bug_fixes.append(msg)
                elif "несъвместим" in msg_lower or "breaking" in msg_lower:
                    breaking_changes.append(BreakingChange(
                        change_type=BreakingChangeType.BEHAVIOR_CHANGED,
                        description=msg,
                    ))
        
        # Explicit changes
        if explicit_changes:
            breaking_changes.extend([
                BreakingChange(
                    change_type=BreakingChangeType.BEHAVIOR_CHANGED,
                    description=change,
                )
                for change in explicit_changes.get("breaking", [])
            ])
            new_features.extend(explicit_changes.get("features", []))
            bug_fixes.extend(explicit_changes.get("fixes", []))
        
        # Определяне на типа bump
        if breaking_changes:
            if current.major > 0:
                change_type = ChangeType.MAJOR
                suggested = Semver(current.major + 1, 0, 0)
            else:
                # За 0.x версии, breaking changes са MINOR
                change_type = ChangeType.MINOR
                suggested = Semver(0, current.minor + 1, 0)
            reasons = [f"Breaking changes: {len(breaking_changes)}"]
        elif new_features:
            change_type = ChangeType.MINOR
            suggested = Semver(current.major, current.minor + 1, 0)
            reasons = [f"Нови функции: {len(new_features)}"]
        elif bug_fixes:
            change_type = ChangeType.PATCH
            suggested = Semver(current.major, current.minor, current.patch + 1)
            reasons = [f"Bug fixes: {len(bug_fixes)}"]
        else:
            change_type = ChangeType.PATCH
            suggested = Semver(current.major, current.minor, current.patch + 1)
            reasons = ["Без значителни промени, препоръчва се PATCH bump"]
        
        return VersionBumpSuggestion(
            current_version=current,
            suggested_version=suggested,
            change_type=change_type,
            reasons=reasons,
            breaking_changes=breaking_changes,
            new_features=new_features,
            bug_fixes=bug_fixes,
        )


class RangeResolver:
    """Resolver за version ranges и конфликти."""
    
    def intersect_ranges(
        self,
        range1: str,
        range2: str,
    ) -> RangeIntersectionResult:
        """
        Изчисляване на intersection на два version ranges.
        
        Args:
            range1: Първи range
            range2: Втори range
        
        Returns:
            RangeIntersectionResult
        """
        r1 = VersionRangeSet.parse(range1)
        r2 = VersionRangeSet.parse(range2)
        
        # Опростен подход: проверка на съвместимост
        # За пълна intersection е нужна по-сложна логика
        
        # Генериране на тестови версии
        test_versions = self._generate_test_versions()
        
        common_versions = []
        for version in test_versions:
            if r1.satisfies(version) and r2.satisfies(version):
                common_versions.append(version)
        
        if common_versions:
            # Намиране на range, който покрива общите версии
            min_ver = min(common_versions)
            max_ver = max(common_versions)
            
            return RangeIntersectionResult(
                has_intersection=True,
                intersection=VersionRange(">=", min_ver),
                conflicting_ranges=[],
            )
        else:
            return RangeIntersectionResult(
                has_intersection=False,
                conflicting_ranges=[(range1, range2)],
            )
    
    def _generate_test_versions(self) -> List[Semver]:
        """Генериране на тестови версии за проверка."""
        versions = []
        
        for major in range(4):
            for minor in range(10):
                for patch in range(5):
                    versions.append(Semver(major, minor, patch))
        
        # Добавяне на prerelease версии
        for major in range(3):
            for minor in range(5):
                versions.append(Semver(major, minor, 0, "alpha.1"))
                versions.append(Semver(major, minor, 0, "beta.1"))
                versions.append(Semver(major, minor, 0, "rc.1"))
        
        return versions
    
    def find_compatible_version(
        self,
        requirements: Dict[str, str],
        available_versions: Dict[str, List[str]],
    ) -> Optional[Dict[str, str]]:
        """
        Намиране на съвместими версии за множество зависимости.
        
        Args:
            requirements: Изисквания {package: range}
            available_versions: Налични версии {package: [versions]}
        
        Returns:
            Съвместими версии {package: version} или None
        """
        resolved = {}
        
        for package, range_spec in requirements.items():
            if package not in available_versions:
                return None
            
            range_set = VersionRangeSet.parse(range_spec)
            
            # Сортиране на версиите (най-нова първо)
            versions = []
            for v in available_versions[package]:
                try:
                    versions.append((parse_version(v), v))
                except ValueError:
                    continue
            
            versions.sort(key=lambda x: x[0], reverse=True)
            
            # Намиране на първата съвместима версия
            found = False
            for semver, version_str in versions:
                if range_set.satisfies(semver):
                    resolved[package] = version_str
                    found = True
                    break
            
            if not found:
                return None
        
        return resolved


# Convenience functions

def validate_version(version_str: str) -> VersionValidationResult:
    """
    Валидация на версия.
    
    Args:
        version_str: Версия като string
    
    Returns:
        VersionValidationResult
    """
    validator = SemverValidator()
    return validator.validate_version_string(version_str)


def suggest_version_bump(
    current: str,
    commit_messages: Optional[List[str]] = None,
    breaking_changes: Optional[List[str]] = None,
    new_features: Optional[List[str]] = None,
    bug_fixes: Optional[List[str]] = None,
) -> VersionBumpSuggestion:
    """
    Предложение за version bump.
    
    Args:
        current: Текуща версия
        commit_messages: Commit съобщения
        breaking_changes: Breaking changes
        new_features: Нови функции
        bug_fixes: Bug fixes
    
    Returns:
        VersionBumpSuggestion
    """
    advisor = VersionBumpAdvisor()
    
    explicit_changes = {}
    if breaking_changes:
        explicit_changes["breaking"] = breaking_changes
    if new_features:
        explicit_changes["features"] = new_features
    if bug_fixes:
        explicit_changes["fixes"] = bug_fixes
    
    return advisor.suggest_bump(
        current,
        commit_messages=commit_messages,
        explicit_changes=explicit_changes if explicit_changes else None,
    )


def check_version_compatibility(
    version: str,
    range_spec: str,
) -> bool:
    """
    Проверка на съвместимост на версия с range.
    
    Args:
        version: Версия
        range_spec: Version range
    
    Returns:
        True ако е съвместима
    """
    try:
        ver = parse_version(version)
        range_set = VersionRangeSet.parse(range_spec)
        return range_set.satisfies(ver)
    except ValueError:
        return False

