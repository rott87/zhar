# -*- coding: utf-8 -*-
# core/mlx/semantic_loss.py
"""
Семантична загуба комбинирана с доказателствен регуларизатор
"""
import numpy as np

from .axioms import ProofSketch


class SemanticLoss:
    """
    Загуба базирана на семантични аксиоми

    Комбинира:
    - L_sem: семантични нарушения на аксиомите
    - L_proof: наказва дълги/сложни обяснения
    """

    def __init__(self, axioms, w_sem=1.0, w_proof=1e-3):
        self.axioms = axioms
        self.w_sem = float(w_sem)
        self.w_proof = float(w_proof)

    def __call__(self, X, Y_pred):
        """
        Изчислява семантичната загуба

        Args:
            X: (N, d) входове
            Y_pred: (N, m) предсказания

        Returns:
            (loss_scalar, details_dict)
        """
        v_total = 0.0
        steps_total = 0
        details = []
        ctx = {"batch_size": X.shape[0]}

        for ax in self.axioms:
            try:
                v, proof = ax(X, Y_pred, ctx)
                v_total += v
                steps_total += getattr(proof, "steps", 1)
                details.append(
                    {
                        "name": ax.name,
                        "violation": float(v),
                        "steps": proof.steps,
                        "notes": getattr(proof, "notes", []),
                    }
                )
            except Exception as e:
                # Ако аксиомата се провали, добавяме голямо наказание
                details.append(
                    {
                        "name": ax.name,
                        "violation": 1000.0,
                        "steps": 1,
                        "notes": [f"Грешка: {str(e)}"],
                    }
                )
                v_total += 1000.0
                steps_total += 1

        loss = self.w_sem * v_total + self.w_proof * steps_total

        return float(loss), {
            "axioms": details,
            "proof_steps": steps_total,
            "semantic_violation": float(v_total),
            "proof_penalty": float(self.w_proof * steps_total),
        }

    def evaluate_axioms(self, X, Y_pred):
        """Само оценява аксиомите без да изчислява загуба"""
        _, details = self(X, Y_pred)
        return details
