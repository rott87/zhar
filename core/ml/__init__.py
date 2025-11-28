# -*- coding: utf-8 -*-
"""
ЖАР ML - Основен машинно-обучаващ модул

Базова функционалност за нейронни мрежи и машинно обучение в ЖАР.
"""

from typing import Any, Callable, List, Optional

import numpy as np


# Основни класове
class Tensor:
    """Тензор - многомерен масив за ML операции"""

    def __init__(self, data):
        self.data = np.asarray(data, dtype=np.float32)
        self.shape = self.data.shape

    def __array__(self):
        return self.data

    def __str__(self):
        return f"Tensor({self.data})"

    def __repr__(self):
        return self.__str__()


class Layer:
    """Абстрактен базов клас за слоеве"""

    def __init__(self) -> None:
        self.params: list[np.ndarray] = []

    def forward(self, x: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def backward(self, grad: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def zero_grad(self) -> None:
        for p in self.params:
            if hasattr(p, "grad"):
                p.grad = None


class Dense(Layer):
    """Плътен (fully connected) слой"""

    def __init__(self, input_size: int, output_size: int) -> None:
        super().__init__()
        self.input_size = input_size
        self.output_size = output_size
        # Xavier инициализация
        self.weights = np.random.randn(input_size, output_size) * np.sqrt(
            2.0 / input_size
        )
        self.bias = np.zeros(output_size)
        self.last_input: np.ndarray | None = None

    def forward(self, x: np.ndarray) -> np.ndarray:
        if np is None:
            raise RuntimeError("NumPy не е наличен. Инсталирайте с: pip install numpy")

        self.last_input = x
        # Опит за използване на native kernels за ускорение
        try:
            from core.rt.kernels import KERNELS_INSTANCE as K

            # Използваме native matmul ако е наличен
            result = K.matmul(x, self.weights)
            if result is None:
                raise RuntimeError(
                    "matmul върна None - възможен проблем с native backend"
                )
            return result + self.bias
        except Exception as e:
            # Fallback към стандартното NumPy
            if np is None:
                raise RuntimeError(
                    f"NumPy не е наличен и native backend също не работи: {e}"
                )
            return x @ self.weights + self.bias

    def backward(self, grad: np.ndarray) -> np.ndarray:
        # grad: (batch, output_size)
        # weights_grad: (input, output)
        if self.last_input is None:
            raise RuntimeError("backward called before forward")
        weights_grad = self.last_input.T @ grad
        bias_grad = grad.sum(axis=0)
        input_grad = grad @ self.weights.T

        # Прилагане на градиенти (опростена версия)
        lr = 0.01
        self.weights -= lr * weights_grad
        self.bias -= lr * bias_grad

        return input_grad


class Activation(Layer):
    """Слой за активация"""

    def __init__(self, activation_type="relu"):
        super().__init__()
        self.activation_type = activation_type
        self.last_input = None

    def forward(self, x):
        self.last_input = x
        if self.activation_type == "relu":
            # Опит за използване на native ReLU
            try:
                from core.rt.kernels import KERNELS_INSTANCE as K

                return K.relu(x.copy())  # copy за in-place safety
            except Exception:
                return np.maximum(0, x)
        elif self.activation_type == "sigmoid":
            return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))
        elif self.activation_type == "tanh":
            return np.tanh(x)
        else:
            return x  # linear

    def backward(self, grad: np.ndarray) -> np.ndarray:
        if self.last_input is None:
            raise RuntimeError("backward called before forward")
        if self.activation_type == "relu":
            return grad * (self.last_input > 0)
        elif self.activation_type == "sigmoid":
            s = self.forward(self.last_input)
            return grad * s * (1 - s)
        elif self.activation_type == "tanh":
            t = np.tanh(self.last_input)
            return grad * (1 - t * t)
        else:
            return grad


class Sequential:
    """Последователна мрежа от слоеве"""

    def __init__(self, layers):
        self.layers = layers

    def forward(self, x):
        """Прав преход през мрежата"""
        current = x
        for layer in self.layers:
            current = layer.forward(current)
        return current

    def __call__(self, x):
        return self.forward(x)

    def backward(self, grad):
        """Обратно разпространение"""
        current_grad = grad
        for layer in reversed(self.layers):
            current_grad = layer.backward(current_grad)
        return current_grad

    def zero_grad(self):
        """Нулиране на градиентите"""
        for layer in self.layers:
            layer.zero_grad()

    def parameters(self):
        """Връща параметрите на мрежата"""
        params = []
        for layer in self.layers:
            if hasattr(layer, "weights"):
                params.append(layer.weights)
            if hasattr(layer, "bias"):
                params.append(layer.bias)
        return params


# Загуби
class MSELoss:
    """Mean Squared Error загуба"""

    def __call__(self, y_pred, y_true):
        diff = y_pred - y_true
        return np.mean(diff**2)

    def backward(self):
        # Опростена версия - връща 1.0
        return 1.0


# Оптимизатори
class SGD:
    """Stochastic Gradient Descent"""

    def __init__(self, lr=0.01):
        self.lr = lr

    def step(self, params):
        # В опростената версия градиентите са вече приложени
        pass


# Помощни функции
def predict(model, X):
    """Прави прогноза с модел"""
    X_tensor = np.asarray(X, dtype=np.float32)
    return model(X_tensor)


def show_tensor(tensor):
    """Показва тензор"""
    if hasattr(tensor, "data"):
        print(tensor.data)
    else:
        print(np.asarray(tensor))


# Помощни функции за ЖАР синтаксис
def покажи(tensor_or_data):
    """Показва тензор или данни"""
    if hasattr(tensor_or_data, "data"):
        print(f"Тензор форма {tensor_or_data.data.shape}:")
        print(tensor_or_data.data)
    else:
        print(tensor_or_data)


def прогноза(модел, входове):
    """Прави прогноза с модел"""
    if not isinstance(входове, Tensor):
        входове = Tensor(входове)
    return модел.forward(входове).data.flatten().tolist()


# Експортиране на основните функции
__all__ = [
    "Tensor",
    "Dense",
    "Activation",
    "Sequential",
    "MSELoss",
    "SGD",
    "predict",
    "show_tensor",
    "покажи",
    "прогноза",
]
