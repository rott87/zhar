#!/usr/bin/env python3
"""
Тестове за ZPM Semver Validation.
"""
import pytest

from zpm.semver_validation import (
    SemverValidator,
    BreakingChangeDetector,
    VersionBumpAdvisor,
    RangeResolver,
    validate_version,
    suggest_version_bump,
    check_version_compatibility,
    ChangeType,
    BreakingChangeType,
    VersionValidationResult,
)
from zpm.semver import parse_version


class TestSemverValidator:
    """Тестове за SemverValidator."""
    
    @pytest.fixture
    def validator(self):
        """Създаване на валидатор."""
        return SemverValidator()
    
    def test_valid_simple_version(self, validator):
        """Тест за проста валидна версия."""
        result = validator.validate_version_string("1.2.3")
        
        assert result.is_valid is True
        assert result.version.major == 1
        assert result.version.minor == 2
        assert result.version.patch == 3
        assert len(result.errors) == 0
    
    def test_valid_with_prerelease(self, validator):
        """Тест за версия с prerelease."""
        result = validator.validate_version_string("1.0.0-alpha.1")
        
        assert result.is_valid is True
        assert result.version.prerelease == "alpha.1"
    
    def test_valid_with_build_metadata(self, validator):
        """Тест за версия с build metadata."""
        result = validator.validate_version_string("1.0.0+build.123")
        
        assert result.is_valid is True
        assert result.version.build == "build.123"
    
    def test_valid_full_version(self, validator):
        """Тест за пълна версия с prerelease и build."""
        result = validator.validate_version_string("2.1.3-beta.2+git.abc123")
        
        assert result.is_valid is True
        assert result.version.major == 2
        assert result.version.minor == 1
        assert result.version.patch == 3
        assert result.version.prerelease == "beta.2"
        assert result.version.build == "git.abc123"
    
    def test_invalid_empty_string(self, validator):
        """Тест за празен string."""
        result = validator.validate_version_string("")
        
        assert result.is_valid is False
        assert len(result.errors) > 0
    
    def test_invalid_format(self, validator):
        """Тест за невалиден формат."""
        result = validator.validate_version_string("not-a-version")
        
        assert result.is_valid is False
        assert any("Невалиден формат" in e for e in result.errors)
    
    def test_invalid_missing_patch(self, validator):
        """Тест за липсващ patch."""
        result = validator.validate_version_string("1.2")
        
        assert result.is_valid is False
    
    def test_v_prefix_stripped(self, validator):
        """Тест за премахване на 'v' prefix."""
        result = validator.validate_version_string("v1.2.3")
        
        assert result.is_valid is True
        assert result.version.major == 1
    
    def test_warning_for_zero_major(self, validator):
        """Тест за предупреждение при 0.x.x версия."""
        result = validator.validate_version_string("0.1.0")
        
        assert result.is_valid is True
        assert len(result.warnings) > 0
        assert any("0.x.x" in w for w in result.warnings)
    
    def test_validate_version_bump_valid(self, validator):
        """Тест за валиден version bump."""
        result = validator.validate_version_bump("1.0.0", "1.1.0")
        
        assert result.is_valid is True
    
    def test_validate_version_bump_invalid_lower(self, validator):
        """Тест за невалиден bump (по-ниска версия)."""
        result = validator.validate_version_bump("2.0.0", "1.0.0")
        
        assert result.is_valid is False
        assert any("по-голяма" in e for e in result.errors)


class TestBreakingChangeDetector:
    """Тестове за BreakingChangeDetector."""
    
    @pytest.fixture
    def detector(self):
        """Създаване на детектор."""
        return BreakingChangeDetector()
    
    def test_detect_removed_function(self, detector):
        """Тест за откриване на премахната функция."""
        old_code = """
функция стара_функция(x)
    върни x * 2
край
"""
        new_code = """
функция нова_функция(x)
    върни x * 3
край
"""
        changes = detector.detect_breaking_changes(old_code, new_code)
        
        assert len(changes) > 0
        assert any(c.change_type == BreakingChangeType.FUNCTION_REMOVED for c in changes)
    
    def test_detect_signature_change(self, detector):
        """Тест за откриване на променена сигнатура."""
        old_code = """
функция калкулирай(а, б)
    върни а + б
край
"""
        new_code = """
функция калкулирай(а, б, в)
    върни а + б + в
край
"""
        changes = detector.detect_breaking_changes(old_code, new_code)
        
        assert len(changes) > 0
        assert any(c.change_type == BreakingChangeType.FUNCTION_SIGNATURE_CHANGED for c in changes)
    
    def test_no_breaking_changes(self, detector):
        """Тест за код без breaking changes."""
        old_code = """
функция foo(x)
    върни x
край
"""
        new_code = """
функция foo(x)
    върни x
край

функция bar(y)
    върни y * 2
край
"""
        changes = detector.detect_breaking_changes(old_code, new_code)
        
        # Добавяне на нова функция не е breaking change
        assert not any(c.change_type == BreakingChangeType.FUNCTION_REMOVED for c in changes)


class TestVersionBumpAdvisor:
    """Тестове за VersionBumpAdvisor."""
    
    @pytest.fixture
    def advisor(self):
        """Създаване на съветник."""
        return VersionBumpAdvisor()
    
    def test_suggest_major_bump_for_breaking(self, advisor):
        """Тест за major bump при breaking changes."""
        suggestion = advisor.suggest_bump(
            "1.0.0",
            explicit_changes={"breaking": ["Премахната функция foo"]},
        )
        
        assert suggestion.change_type == ChangeType.MAJOR
        assert suggestion.suggested_version.major == 2
        assert suggestion.suggested_version.minor == 0
        assert suggestion.suggested_version.patch == 0
    
    def test_suggest_minor_bump_for_features(self, advisor):
        """Тест за minor bump при нови функции."""
        suggestion = advisor.suggest_bump(
            "1.0.0",
            explicit_changes={"features": ["Добавена нова функция"]},
        )
        
        assert suggestion.change_type == ChangeType.MINOR
        assert suggestion.suggested_version.major == 1
        assert suggestion.suggested_version.minor == 1
        assert suggestion.suggested_version.patch == 0
    
    def test_suggest_patch_bump_for_fixes(self, advisor):
        """Тест за patch bump при bug fixes."""
        suggestion = advisor.suggest_bump(
            "1.0.0",
            explicit_changes={"fixes": ["Коригирана грешка"]},
        )
        
        assert suggestion.change_type == ChangeType.PATCH
        assert suggestion.suggested_version.patch == 1
    
    def test_commit_message_parsing_feat(self, advisor):
        """Тест за парсване на feat: commit."""
        suggestion = advisor.suggest_bump(
            "1.0.0",
            commit_messages=["feat: add new feature"],
        )
        
        assert suggestion.change_type == ChangeType.MINOR
        assert len(suggestion.new_features) > 0
    
    def test_commit_message_parsing_fix(self, advisor):
        """Тест за парсване на fix: commit."""
        suggestion = advisor.suggest_bump(
            "1.0.0",
            commit_messages=["fix: correct bug"],
        )
        
        assert suggestion.change_type == ChangeType.PATCH
        assert len(suggestion.bug_fixes) > 0
    
    def test_zero_version_breaking_minor(self, advisor):
        """Тест за breaking changes в 0.x версия (MINOR)."""
        suggestion = advisor.suggest_bump(
            "0.1.0",
            explicit_changes={"breaking": ["Breaking change"]},
        )
        
        # В 0.x версии, breaking changes са MINOR
        assert suggestion.change_type == ChangeType.MINOR
        assert suggestion.suggested_version.minor == 2


class TestRangeResolver:
    """Тестове за RangeResolver."""
    
    @pytest.fixture
    def resolver(self):
        """Създаване на resolver."""
        return RangeResolver()
    
    def test_intersect_compatible_ranges(self, resolver):
        """Тест за intersection на съвместими ranges."""
        result = resolver.intersect_ranges("^1.0.0", ">=1.2.0")
        
        assert result.has_intersection is True
    
    def test_intersect_incompatible_ranges(self, resolver):
        """Тест за intersection на несъвместими ranges."""
        result = resolver.intersect_ranges("^1.0.0", ">=2.0.0")
        
        assert result.has_intersection is False
        assert len(result.conflicting_ranges) > 0
    
    def test_find_compatible_version(self, resolver):
        """Тест за намиране на съвместима версия."""
        requirements = {
            "pkg-a": "^1.0.0",
            "pkg-b": ">=2.0.0",
        }
        available = {
            "pkg-a": ["1.0.0", "1.1.0", "1.2.0", "2.0.0"],
            "pkg-b": ["1.0.0", "2.0.0", "2.1.0"],
        }
        
        resolved = resolver.find_compatible_version(requirements, available)
        
        assert resolved is not None
        assert "pkg-a" in resolved
        assert "pkg-b" in resolved
        # Трябва да избере 1.x.x за pkg-a (^1.0.0 не позволява 2.0.0)
        assert resolved["pkg-a"].startswith("1.")
        # Трябва да избере >=2.0.0 за pkg-b
        assert resolved["pkg-b"] in ("2.0.0", "2.1.0")


class TestConvenienceFunctions:
    """Тестове за convenience функции."""
    
    def test_validate_version(self):
        """Тест за validate_version."""
        result = validate_version("1.2.3")
        assert result.is_valid is True
        
        result = validate_version("invalid")
        assert result.is_valid is False
    
    def test_suggest_version_bump(self):
        """Тест за suggest_version_bump."""
        suggestion = suggest_version_bump(
            "1.0.0",
            new_features=["Feature 1"],
        )
        
        assert suggestion.suggested_version.minor == 1
    
    def test_check_version_compatibility(self):
        """Тест за check_version_compatibility."""
        assert check_version_compatibility("1.5.0", "^1.0.0") is True
        assert check_version_compatibility("2.0.0", "^1.0.0") is False
        assert check_version_compatibility("1.0.0", ">=1.0.0") is True
        assert check_version_compatibility("0.9.0", ">=1.0.0") is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

