# -*- coding: utf-8 -*-
# core/mlx/integrator.py
"""
Интегратор за обучение с аксиоми - комбинира супервизирано обучение с доказателствено
"""
import numpy as np
from .semantic_loss import SemanticLoss

# Базови ML компоненти (заместители докато не се интегрира с core.ml)
class MSELoss:
    """Mean Squared Error загуба"""
    def __init__(self):
        self.last_pred = None
        self.last_true = None
    
    def __call__(self, y_pred, y_true):
        self.last_pred = y_pred
        self.last_true = y_true
        diff = y_pred - y_true
        return float(np.mean(diff ** 2))
    
    def backward(self):
        """Връща градиента спрямо предсказанията"""
        if self.last_pred is None or self.last_true is None:
            return np.zeros_like(self.last_pred)
        return 2.0 * (self.last_pred - self.last_true) / self.last_pred.size

class SGD:
    """Стохастичен градиентен спуск"""
    def __init__(self, lr=0.01):
        self.lr = lr
    
    def step(self, parameters):
        """Прави стъпка по градиента"""
        for param in parameters:
            if hasattr(param, 'grad') and param.grad is not None:
                param.data -= self.lr * param.grad
                param.grad = None

class TrainerWithAxioms:
    """
    Треньор който комбинира супервизирано обучение с аксиоми
    
    Подход (MVP): 
    1. Стандартен supervised learning
    2. Семантична проверка
    3. Корекция към по-съответстваща прогноза
    """
    
    def __init__(self, model, axioms, alpha=1.0, beta=1e-3, lr=0.05):
        self.model = model
        self.mse = MSELoss()
        self.sem = SemanticLoss(axioms, w_sem=alpha, w_proof=beta)
        self.opt = SGD(lr=lr)
        self.history = []

    def fit(self, X, Y, epochs=200, verbose=False):
        """
        Обучава модела с аксиоми
        
        Args:
            X: входни данни (N, d)
            Y: целеви стойности (N, m)  
            epochs: брой епохи
            verbose: показва прогрес
        
        Returns:
            dict с информация за обучението
        """
        X = np.asarray(X, dtype=np.float32)
        Y = np.asarray(Y, dtype=np.float32)
        
        if len(X.shape) == 1:
            X = X.reshape(-1, 1)
        if len(Y.shape) == 1:
            Y = Y.reshape(-1, 1)
        
        last_info = {}
        
        for epoch in range(int(epochs)):
            # Прогноза
            Y_pred = self._forward(X)
            
            # Супервизирана загуба
            L_sup = self.mse(Y_pred, Y)
            
            # Симулираме backward pass (MVP - опростена версия)
            self._simple_backward_step(X, Y, Y_pred, L_sup)
            
            # Семантична проверка и корекция
            Y_pred2 = self._forward(X)
            L_sem, sem_info = self.sem(X, Y_pred2)
            
            # Корекция базирана на семантичната загуба
            if L_sem > 0:
                self._semantic_correction_step(X, Y, Y_pred2, L_sem, L_sup)
            
            # Запазване на информация
            epoch_info = {
                "epoch": epoch,
                "loss_supervised": float(L_sup),
                "loss_semantic": float(L_sem),
                "proof_steps": sem_info["proof_steps"]
            }
            self.history.append(epoch_info)
            
            if verbose and epoch % (epochs // 10) == 0:
                print(f"Епоха {epoch}: L_sup={L_sup:.4f}, L_sem={L_sem:.4f}")
        
        # Финален резултат
        final_pred = self._forward(X)
        _, final_sem_info = self.sem(X, final_pred)
        
        last_info = {
            "loss_supervised": float(self.mse(final_pred, Y)),
            "proof_steps": final_sem_info["proof_steps"],
            "semantic_details": final_sem_info,
            "training_history": self.history
        }
        
        return last_info
    
    def _forward(self, X):
        """Прави forward pass през модела"""
        if hasattr(self.model, '__call__'):
            return self.model(X)
        else:
            # Fallback за прости случаи
            return X @ np.random.randn(X.shape[1], 1) * 0.1
    
    def _simple_backward_step(self, X, Y, Y_pred, loss):
        """Опростена стъпка на супервизираното обучение"""
        # MVP: симулираме gradient descent
        grad = self.mse.backward()
        
        # Ако модела има параметри, ги обновяваме
        if hasattr(self.model, 'parameters'):
            self.opt.step(self.model.parameters())
        elif hasattr(self.model, 'weights'):
            # Алтернативен интерфейс
            if hasattr(self.model.weights, 'grad'):
                self.model.weights.data -= self.opt.lr * self.model.weights.grad
    
    def _semantic_correction_step(self, X, Y, Y_pred, L_sem, L_sup):
        """Прави корекция базирана на семантичната загуба"""
        # MVP: мек импулс към по-добра прогноза
        correction_strength = L_sem / (1.0 + L_sup + 1e-8)
        grad_correction = (2.0 / Y_pred.size) * (Y_pred - Y) * correction_strength
        
        # Симулираме корекция (опростена версия)
        if hasattr(self.model, 'parameters'):
            for param in self.model.parameters():
                if hasattr(param, 'grad'):
                    param.grad = grad_correction.mean() * np.ones_like(param.data) * 0.1
            self.opt.step(self.model.parameters())