"""
Unit тестове за BackendCompiler v2 API.

Тества новия compile_with_result() метод и BackendResult типове.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestBackendResult:
    """Тестове за BackendResult dataclass."""
    
    def test_success_bytecode(self):
        """Тест за успешен резултат с байткод."""
        from core.backend.result import BackendResult, ok_bytecode
        
        mock_bytecode = Mock()
        result = ok_bytecode(mock_bytecode, ir_version="1", target="vm_bytecode")
        
        assert result.success is True
        assert result.has_bytecode is True
        assert result.has_native_code is False
        assert result.bytecode is mock_bytecode
        assert result.error is None
    
    def test_success_native(self):
        """Тест за успешен резултат с native код."""
        from core.backend.result import BackendResult, ok_native
        
        native_code = b"\x00\x01\x02\x03"
        result = ok_native(native_code, ir_version="1", target="native_exe")
        
        assert result.success is True
        assert result.has_bytecode is False
        assert result.has_native_code is True
        assert result.native_code == native_code
        assert result.error is None
    
    def test_failure(self):
        """Тест за неуспешен резултат."""
        from core.backend.result import BackendResult, BackendErrorCode, err
        
        result = err(
            "Test error message",
            BackendErrorCode.RUST_BACKEND_UNAVAILABLE,
            target="native_exe",
        )
        
        assert result.success is False
        assert result.has_bytecode is False
        assert result.has_native_code is False
        assert result.error == "Test error message"
        assert result.error_code == BackendErrorCode.RUST_BACKEND_UNAVAILABLE
    
    def test_to_legacy_tuple(self):
        """Тест за конверсия към legacy tuple формат."""
        from core.backend.result import ok_bytecode, err
        
        # Успешен резултат
        mock_bytecode = Mock()
        result = ok_bytecode(mock_bytecode)
        bytecode, native_code, error = result.to_legacy_tuple()
        
        assert bytecode is mock_bytecode
        assert native_code is None
        assert error is None
        
        # Неуспешен резултат
        result = err("Test error")
        bytecode, native_code, error = result.to_legacy_tuple()
        
        assert bytecode is None
        assert native_code is None
        assert error == "Test error"
    
    def test_diagnostics(self):
        """Тест за диагностики."""
        from core.backend.result import BackendResult
        
        result = BackendResult(bytecode=Mock())
        result.add_warning("Test warning")
        result.add_hint("Test hint")
        
        assert len(result.diagnostics) == 2
        assert result.has_warnings is True
        assert len(result.warnings) == 1
        assert result.warnings[0].message == "Test warning"
    
    def test_to_dict(self):
        """Тест за JSON сериализация."""
        from core.backend.result import ok_bytecode
        
        result = ok_bytecode(Mock(), ir_version="1", target="vm_bytecode", duration_ms=10.5)
        result.add_warning("Test warning")
        
        d = result.to_dict()
        
        assert d["success"] is True
        assert d["ir_version"] == "1"
        assert d["has_bytecode"] is True
        assert d["duration_ms"] == 10.5
        assert len(d["diagnostics"]) == 1


class TestBackendError:
    """Тестове за BackendError exception."""
    
    def test_basic_error(self):
        """Тест за основна грешка."""
        from core.backend.result import BackendError, BackendErrorCode
        
        error = BackendError(
            "Test message",
            BackendErrorCode.AOT_COMPILATION_FAILED,
            {"key": "value"},
        )
        
        assert str(error) == "[aot_compilation_failed] Test message"
        assert error.code == BackendErrorCode.AOT_COMPILATION_FAILED
        assert error.details == {"key": "value"}
    
    def test_to_dict(self):
        """Тест за JSON сериализация на грешка."""
        from core.backend.result import BackendError, BackendErrorCode
        
        error = BackendError("Test", BackendErrorCode.INVALID_IR)
        d = error.to_dict()
        
        assert d["code"] == "invalid_ir"
        assert d["message"] == "Test"


class TestBackendUtils:
    """Тестове за backend utilities."""
    
    def test_serialize_ir_dict(self):
        """Тест за сериализация на dict IR."""
        from core.backend.utils import serialize_ir, deserialize_ir, IR_VERSION
        import json
        
        ir_dict = {"type": "program", "body": []}
        data = serialize_ir(ir_dict)
        
        # Провери че е валиден JSON
        parsed = json.loads(data.decode("utf-8"))
        assert parsed["ir_version"] == IR_VERSION
        assert parsed["ir"] == ir_dict
        
        # Десериализирай обратно
        result_ir, version = deserialize_ir(data)
        assert version == IR_VERSION
        assert result_ir == ir_dict
    
    def test_validate_ir_version(self):
        """Тест за валидация на IR версия."""
        from core.backend.utils import serialize_ir, validate_ir_version, IR_VERSION
        
        ir_dict = {"type": "program"}
        data = serialize_ir(ir_dict)
        
        assert validate_ir_version(data, IR_VERSION) is True
        assert validate_ir_version(data, "99") is False
    
    def test_compute_checksum(self):
        """Тест за изчисляване на checksum."""
        from core.backend.utils import compute_ir_checksum
        
        data = b"test data"
        checksum = compute_ir_checksum(data)
        
        assert len(checksum) == 64  # SHA256 hex
        assert checksum == compute_ir_checksum(data)  # Детерминистичен
    
    def test_get_target_extension(self):
        """Тест за файлови разширения."""
        from core.backend.utils import get_target_extension
        
        assert get_target_extension("native_exe") == "exe"
        assert get_target_extension("native_so") == "so"
        assert get_target_extension("native_dll") == "dll"
        assert get_target_extension("vm_bytecode") == "zbc"
    
    def test_get_backend_info(self):
        """Тест за информация за backend-и."""
        from core.backend.utils import get_backend_info, IR_VERSION
        
        info = get_backend_info()
        
        assert info["python_vm"] is True
        assert info["ir_version"] == IR_VERSION
        assert "rust_aot" in info


class TestBackendCompiler:
    """Тестове за BackendCompiler клас."""
    
    def test_compile_with_result_bytecode(self):
        """Тест за компилация към байткод."""
        from core.backend import BackendCompiler, CompilationTarget
        
        # Създай mock TypedIR
        mock_ir = Mock()
        mock_bytecode = Mock()
        mock_ir.to_bytecode.return_value = mock_bytecode
        
        compiler = BackendCompiler()
        target = CompilationTarget.vm_bytecode()
        
        result = compiler.compile_with_result(mock_ir, target)
        
        assert result.success is True
        assert result.has_bytecode is True
        assert result.bytecode is mock_bytecode
    
    def test_compile_with_result_native_no_rust(self):
        """Тест за native компилация без Rust backend."""
        from core.backend import BackendCompiler, CompilationTarget, BackendErrorCode
        
        mock_ir = Mock()
        
        compiler = BackendCompiler()
        compiler.rust_backend_available = False
        
        target = CompilationTarget.native_exe()
        result = compiler.compile_with_result(mock_ir, target)
        
        assert result.success is False
        assert result.error is not None
        assert result.error_code == BackendErrorCode.RUST_BACKEND_UNAVAILABLE
    
    def test_compile_legacy_api_compatibility(self):
        """Тест за съвместимост със стария API."""
        from core.backend import BackendCompiler, CompilationTarget
        
        mock_ir = Mock()
        mock_bytecode = Mock()
        mock_ir.to_bytecode.return_value = mock_bytecode
        
        compiler = BackendCompiler()
        target = CompilationTarget.vm_bytecode()
        
        # Използвай стария API
        bytecode, native_code, error = compiler.compile(mock_ir, target)
        
        assert bytecode is mock_bytecode
        assert native_code is None
        assert error is None
    
    @patch("core.backend.compiler.BackendCompiler._check_rust_backend")
    def test_compile_with_result_aot_success(self, mock_check):
        """Тест за успешна AOT компилация (mocked)."""
        from core.backend import BackendCompiler, CompilationTarget
        
        mock_check.return_value = True
        
        mock_ir = Mock()
        mock_ir.program = Mock()
        mock_ir.program.serialize.return_value = {"type": "program"}
        
        # Mock _compile_to_native да върне bytes
        with patch.object(
            BackendCompiler,
            "_compile_to_native",
            return_value=b"\x00\x01\x02\x03",
        ):
            compiler = BackendCompiler()
            compiler.rust_backend_available = True
            
            target = CompilationTarget.native_exe()
            result = compiler.compile_with_result(mock_ir, target)
            
            assert result.success is True
            assert result.has_native_code is True
            assert len(result.native_code) > 0


class TestCompileAotV2:
    """Тестове за compile_aot_v2 функция."""
    
    def test_invalid_ir_version(self):
        """Тест за невалидна IR версия."""
        from core.rust_integration import compile_aot_v2, CompileError
        import json
        
        ir_data = json.dumps({"ir_version": "99", "ir": {}}).encode("utf-8")
        
        with pytest.raises(CompileError) as exc_info:
            compile_aot_v2(ir_data)
        
        assert "версия" in str(exc_info.value).lower() or "version" in str(exc_info.value).lower()
    
    def test_invalid_target(self):
        """Тест за невалиден target."""
        from core.rust_integration import compile_aot_v2
        import json
        
        ir_data = json.dumps({"ir_version": "1", "ir": {}}).encode("utf-8")
        
        with pytest.raises(ValueError) as exc_info:
            compile_aot_v2(ir_data, target="invalid_target")
        
        assert "target" in str(exc_info.value).lower()
    
    def test_invalid_json(self):
        """Тест за невалиден JSON."""
        from core.rust_integration import compile_aot_v2
        
        with pytest.raises(ValueError) as exc_info:
            compile_aot_v2(b"not valid json")
        
        assert "json" in str(exc_info.value).lower()

