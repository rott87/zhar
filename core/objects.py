# Обектна система за ЖАР 1.9.1
from typing import Any, Callable, Dict, Optional


class ZharObject:
    """Базов клас за всички обекти в ЖАР"""
    
    __slots__ = ("class_name", "attributes", "methods")

    def __init__(self, class_name: str = "Обект", **attributes):
        self.class_name = class_name
        self.attributes: Dict[str, Any] = attributes
        self.methods: Dict[str, Callable] = {}

    def get_attr(self, name: str) -> Any:
        """Получава стойност на атрибут"""
        if name in self.attributes:
            return self.attributes[name]
        elif name in self.methods:
            return self.methods[name]
        else:
            raise AttributeError(
                f"Обектът от клас '{self.class_name}' няма атрибут '{name}'"
            )

    def set_attr(self, name: str, value: Any) -> None:
        """Задава стойност на атрибут"""
        self.attributes[name] = value

    def has_attr(self, name: str) -> bool:
        """Проверява дали обектът има атрибут"""
        return name in self.attributes or name in self.methods

    def add_method(self, name: str, method: Callable) -> None:
        """Добавя метод към обекта"""
        self.methods[name] = method

    def __str__(self) -> str:
        return f"{self.class_name}({', '.join(f'{k}={v}' for k, v in self.attributes.items())})"

    def __repr__(self) -> str:
        return self.__str__()


class ZharClass:
    """Клас за дефиниране на нови типове обекти в ЖАР"""
    
    __slots__ = ("name", "constructor", "class_methods", "class_attributes")

    def __init__(self, name: str, constructor: Optional[Callable] = None):
        self.name = name
        self.constructor = constructor or self._default_constructor
        self.class_methods: Dict[str, Callable] = {}
        self.class_attributes: Dict[str, Any] = {}

    def _default_constructor(self, **kwargs) -> ZharObject:
        """Конструктор по подразбиране"""
        obj = ZharObject(self.name, **kwargs)
        # Добавяме класовите методи към обекта
        for method_name, method in self.class_methods.items():
            # Използваме closure за да запазим правилната референция към method
            obj.add_method(method_name, self._bind_method(method, obj))
        return obj

    def _bind_method(self, method: Callable, instance: ZharObject) -> Callable:
        """Свързва метод към инстанция"""

        def bound_method(*args, **kwargs):
            return method(instance, *args, **kwargs)

        return bound_method

    def add_method(self, name: str, method: Callable) -> None:
        """Добавя метод към класа"""
        self.class_methods[name] = method

    def add_attribute(self, name: str, value: Any) -> None:
        """Добавя атрибут към класа"""
        self.class_attributes[name] = value

    def create_instance(self, **kwargs) -> ZharObject:
        """Създава нова инстанция от класа"""
        # Комбинираме класови и инстанционни атрибути
        all_attrs = {**self.class_attributes, **kwargs}
        return self.constructor(**all_attrs)

    def __call__(self, *args, **kwargs) -> ZharObject:
        """Позволява класът да бъде извикан като функция"""
        return self.constructor(*args, **kwargs)


# Вградени класове
def create_builtin_classes():
    """Създава вградените класове в ЖАР"""

    # Клас Човек
    def person_constructor(cls, *args, **kwargs):
        """Конструктор за Човек с поддръжка на позиционални аргументи"""
        if len(args) >= 2:
            kwargs.setdefault("име", args[0])
            kwargs.setdefault("години", args[1])
        elif len(args) == 1:
            kwargs.setdefault("име", args[0])
        obj = ZharObject("Човек", **kwargs)
        # Добавяме класовите методи към обекта
        for method_name, method in cls.class_methods.items():
            obj.add_method(method_name, cls._bind_method(method, obj))
        return obj

    person_class = ZharClass("Човек")

    # Заменяме конструктора със специален wrapper
    def wrapped_person_constructor(*args, **kwargs):
        return person_constructor(person_class, *args, **kwargs)

    person_class.constructor = wrapped_person_constructor

    def представи_се(self):
        return f"Здравей, казвам се {self.get_attr('име')} и съм на {self.get_attr('години')} години"

    def стани_по_стар(self, години=1):
        self.set_attr("години", self.get_attr("години") + години)
        return self.get_attr("години")

    person_class.add_method("представи_се", представи_се)
    person_class.add_method("стани_по_стар", стани_по_стар)

    # Клас Точка
    def point_constructor(cls, *args, **kwargs):
        """Конструктор за Точка с поддръжка на позиционални аргументи"""
        if len(args) >= 2:
            kwargs.setdefault("x", args[0])
            kwargs.setdefault("y", args[1])
        elif len(args) == 1:
            kwargs.setdefault("x", args[0])
            kwargs.setdefault("y", 0)
        obj = ZharObject("Точка", **kwargs)
        # Добавяме класовите методи към обекта
        for method_name, method in cls.class_methods.items():
            obj.add_method(method_name, cls._bind_method(method, obj))
        return obj

    point_class = ZharClass("Точка")

    # Заменяме конструктора със специален wrapper
    def wrapped_point_constructor(*args, **kwargs):
        return point_constructor(point_class, *args, **kwargs)

    point_class.constructor = wrapped_point_constructor

    def разстояние_до(self, друга):
        dx = self.get_attr("x") - друга.get_attr("x")
        dy = self.get_attr("y") - друга.get_attr("y")
        return (dx**2 + dy**2) ** 0.5

    def премести(self, dx=0, dy=0):
        self.set_attr("x", self.get_attr("x") + dx)
        self.set_attr("y", self.get_attr("y") + dy)
        return (self.get_attr("x"), self.get_attr("y"))

    point_class.add_method("разстояние_до", разстояние_до)
    point_class.add_method("премести", премести)

    return {"Човек": person_class, "Точка": point_class}


# Глобален регистър на класове
BUILTIN_CLASSES = create_builtin_classes()


def get_class(name: str) -> Optional[ZharClass]:
    """Получава клас по име"""
    result = BUILTIN_CLASSES.get(name)
    return result if isinstance(result, ZharClass) else None


def register_class(name: str, cls: ZharClass) -> None:
    """Регистрира нов клас"""
    BUILTIN_CLASSES[name] = cls
