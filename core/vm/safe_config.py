"""Safe VM конфигурация за инкрементално внедряване.

Този модул предоставя централизирана конфигурация за safe VM режим,
който активира всички проверки, лимити и строг FFI.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class SafeVMConfig:
    """Конфигурация за safe VM режим.
    
    Safe режимът активира:
    - Всички VM инварианти и проверки
    - Всички лимити (step, memory, call stack)
    - Строг FFI и sandbox режим
    - Bytecode verification
    - Type safety проверки
    - VM checks режим
    """
    
    # VM Invariants
    enable_invariants: bool = True
    enable_debug_mode: bool = False  # Debug mode може да е по-бавен
    
    # Stack и Frame Safety
    enable_stack_checks: bool = True
    max_stack_size: int = 10000
    
    # Call Stack Safety
    enable_call_stack_checks: bool = True
    max_call_depth: int = 10000
    
    # Type Safety
    enable_type_safety: bool = True
    enable_bytecode_verification: bool = True
    
    # Limits
    enable_step_limit: bool = True
    step_limit: int = 1_000_000  # Safe режим: по-малък лимит
    
    enable_memory_limit: bool = True
    max_memory_bytes: Optional[int] = 100_000_000  # 100 MB
    
    # FFI и Sandbox
    enable_strict_ffi: bool = True
    enable_sandbox: bool = True
    sandbox_no_fs: bool = False  # Може да се активира отделно
    sandbox_no_net: bool = False  # Може да се активира отделно
    
    # VM Checks
    vm_checks: str = "all"  # "default" или "all"
    
    # VM Trace (опционално, може да се активира отделно)
    vm_trace: bool = False
    
    @classmethod
    def safe_mode(cls) -> 'SafeVMConfig':
        """Създава конфигурация за safe режим с всички проверки."""
        return cls(
            enable_invariants=True,
            enable_debug_mode=False,
            enable_stack_checks=True,
            max_stack_size=10000,
            enable_call_stack_checks=True,
            max_call_depth=10000,
            enable_type_safety=True,
            enable_bytecode_verification=True,
            enable_step_limit=True,
            step_limit=1_000_000,
            enable_memory_limit=True,
            max_memory_bytes=100_000_000,
            enable_strict_ffi=True,
            enable_sandbox=True,
            vm_checks="all",
        )
    
    @classmethod
    def default_mode(cls) -> 'SafeVMConfig':
        """Създава конфигурация за default режим (старо поведение).
        
        По подразбиране активира само критичните проверки,
        но запазва възможността за постепенно преминаване към safe режим.
        """
        return cls(
            enable_invariants=True,  # Инвариантите винаги са активирани
            enable_debug_mode=False,
            enable_stack_checks=True,  # Stack проверките са критични
            max_stack_size=10000,
            enable_call_stack_checks=True,  # Call stack проверките са критични
            max_call_depth=10000,
            enable_type_safety=True,  # Type safety е активирана
            enable_bytecode_verification=False,  # По подразбиране не е активирана
            enable_step_limit=False,  # По подразбиране не е активирана
            step_limit=None,
            enable_memory_limit=False,  # По подразбиране не е активирана
            max_memory_bytes=None,
            enable_strict_ffi=False,  # По подразбиране не е строг
            enable_sandbox=False,  # По подразбиране не е активиран
            vm_checks="default",  # По подразбиране само критични проверки
        )
    
    @classmethod
    def from_env(cls) -> 'SafeVMConfig':
        """Създава конфигурация от environment variables."""
        safe_vm = os.environ.get("ZHAR_SAFE_VM", "0").lower() in ("1", "true", "yes")
        
        if safe_vm:
            config = cls.safe_mode()
        else:
            config = cls.default_mode()
        
        # Override с environment variables ако са зададени
        if os.environ.get("ZHAR_VM_CHECKS"):
            config.vm_checks = os.environ.get("ZHAR_VM_CHECKS", "default")
        
        if os.environ.get("ZHAR_STEP_LIMIT"):
            try:
                config.step_limit = int(os.environ.get("ZHAR_STEP_LIMIT"))
                config.enable_step_limit = True
            except ValueError:
                pass
        
        if os.environ.get("ZHAR_MAX_MEMORY_BYTES"):
            try:
                config.max_memory_bytes = int(os.environ.get("ZHAR_MAX_MEMORY_BYTES"))
                config.enable_memory_limit = True
            except ValueError:
                pass
        
        if os.environ.get("ZHAR_SANDBOX", "0").lower() in ("1", "true", "yes"):
            config.enable_sandbox = True
        
        if os.environ.get("ZHAR_NO_FS", "0").lower() in ("1", "true", "yes"):
            config.sandbox_no_fs = True
        
        if os.environ.get("ZHAR_NO_NET", "0").lower() in ("1", "true", "yes"):
            config.sandbox_no_net = True
        
        return config
    
    def apply_to_vm(self, vm) -> None:
        """Прилага конфигурацията към VM инстанция."""
        # Stack и Frame Safety
        if self.enable_stack_checks:
            vm.max_stack_size = self.max_stack_size
        
        # Call Stack Safety
        if self.enable_call_stack_checks:
            vm.max_call_depth = self.max_call_depth
        
        # Step Limit
        if self.enable_step_limit:
            vm.step_limit = self.step_limit
        else:
            vm.step_limit = None
        
        # Memory Limit
        if self.enable_memory_limit and self.max_memory_bytes:
            vm.max_memory_bytes = self.max_memory_bytes
            # Инициализиране на memory tracker ако не е вече
            if vm._memory_tracker is None:
                try:
                    from .memory_tracker import MemoryTracker
                    vm._memory_tracker = MemoryTracker(self.max_memory_bytes)
                except ImportError:
                    pass
        
        # VM Checks
        vm.vm_checks = self.vm_checks
        
        # VM Trace
        vm.vm_trace = self.vm_trace
        
        # Sandbox и FFI
        if self.enable_strict_ffi or self.enable_sandbox:
            try:
                from .ffi import SandboxConfig, FFI
                
                if self.enable_sandbox:
                    vm.sandbox_config = SandboxConfig.sandbox_mode()
                else:
                    vm.sandbox_config = SandboxConfig(
                        no_fs=self.sandbox_no_fs,
                        no_net=self.sandbox_no_net,
                        no_subprocess=True,
                        no_system=True,
                    )
                
                if vm.ffi is None:
                    vm.ffi = FFI(vm.sandbox_config)
                else:
                    vm.ffi.sandbox_config = vm.sandbox_config
            except ImportError:
                pass

