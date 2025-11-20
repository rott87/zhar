import pytest

from core.reference_runtime import (
    CORE_API_VERSION,
    compile_and_run,
    get_core_capabilities,
)


HELLO_WORLD = 'Печат("Здравей, ЖАР!");\n'


@pytest.mark.stable
def test_reference_runtime_minimal_program():
    result = compile_and_run(HELLO_WORLD, module_name="reference_test")
    assert result["success"], f"Diagnostics: {result['diagnostics']}"
    assert result["core_api"] == CORE_API_VERSION
    assert result["engine"] == "reference-runtime"


@pytest.mark.stable
def test_reference_runtime_capabilities():
    caps = get_core_capabilities()
    assert caps["core_api_version"] == CORE_API_VERSION
    assert caps["engine_name"] == "reference-runtime"

