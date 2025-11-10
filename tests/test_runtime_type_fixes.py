"""Тестове за поправки на MyPy type errors в runtime модулите."""

import pytest
from core.runtime.interp import Env, run_program
from core.runtime.executor import run_ast
from core.objects import get_class


def test_interp_env_with_none_parent():
    """Тест че Env работи правилно когато parent е None."""
    env = Env({}, None)
    env.set("x", 42)
    assert env.get("x") == 42


def test_interp_run_program_with_list():
    """Тест че run_program работи с list."""
    ast_root = [
        {"type": "decl", "name": "x", "expr": {"type": "number", "value": 42}}
    ]
    env = run_program(ast_root)
    assert env.get("x") == 42


def test_interp_run_program_with_dict_body():
    """Тест че run_program работи с dict с body."""
    ast_root = {
        "body": [
            {"type": "decl", "name": "x", "expr": {"type": "number", "value": 42}}
        ]
    }
    env = run_program(ast_root)
    assert env.get("x") == 42


def test_interp_run_program_with_single_node():
    """Тест че run_program работи с единичен node."""
    ast_root = {"type": "decl", "name": "x", "expr": {"type": "number", "value": 42}}
    env = run_program(ast_root)
    assert env.get("x") == 42


def test_executor_run_ast_with_list():
    """Тест че run_ast работи с list."""
    ast_root = [{"type": "print", "value": {"type": "string", "value": "test"}}]
    result = run_ast(ast_root)
    assert result == 0


def test_executor_run_ast_with_dict_body():
    """Тест че run_ast работи с dict с body."""
    ast_root = {
        "body": [{"type": "print", "value": {"type": "string", "value": "test"}}]
    }
    result = run_ast(ast_root)
    assert result == 0


def test_executor_run_ast_with_dict_statements():
    """Тест че run_ast работи с dict с statements."""
    ast_root = {
        "statements": [{"type": "print", "value": {"type": "string", "value": "test"}}]
    }
    result = run_ast(ast_root)
    assert result == 0


def test_executor_run_ast_with_single_node():
    """Тест че run_ast работи с единичен node."""
    ast_root = {"type": "print", "value": {"type": "string", "value": "test"}}
    result = run_ast(ast_root)
    assert result == 0


def test_objects_get_class_existing():
    """Тест че get_class връща клас когато съществува."""
    cls = get_class("Човек")
    assert cls is not None
    assert cls.name == "Човек"


def test_objects_get_class_nonexistent():
    """Тест че get_class връща None когато класът не съществува."""
    cls = get_class("НесъществуващКлас")
    assert cls is None

