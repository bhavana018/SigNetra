"""
SigNetra — Pipeline Stage Interface

Defines the contract for pipeline execution stages. Every stage takes the
accumulated context and prior StageResults and returns a discrete StageResult.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class StageResult:
    """Output produced by a discrete pipeline stage."""
    stage_name: str
    step_number: int
    duration_ms: int
    success: bool
    summary: str
    key_numbers: dict[str, Any] = field(default_factory=dict)
    data: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


class BaseStage(ABC):
    """Abstract base class for all signal analysis pipeline stages."""

    def __init__(self, name: str, step_number: int):
        self.name = name
        self.step_number = step_number

    @abstractmethod
    def run(
        self,
        context: dict[str, Any],
        previous_results: dict[str, StageResult],
    ) -> StageResult:
        """
        Execute the stage logic.

        Args:
            context: Shared analysis context (e.g. file paths, config, overrides).
            previous_results: Map of stage_name -> StageResult for completed steps.

        Returns:
            StageResult containing execution metrics, key numbers, and artifacts.
        """
        pass
