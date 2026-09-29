"""
SigNetra — Pipeline Orchestrator (SPEC §3, §4)

Orchestrates sequential and DAG execution of analysis stages.
Supports analyst parameter overrides with targeted downstream invalidation.
"""

from __future__ import annotations

import time
from typing import Any

from sigcore.schema import AnalysisResult, FileInfo, Provenance
from sigcore.stage import BaseStage, StageResult


class AnalysisPipeline:
    """Manages stage registration, execution, and partial re-runs."""

    def __init__(self):
        self.stages: list[BaseStage] = []

    def register_stage(self, stage: BaseStage) -> None:
        """Register a stage in pipeline order."""
        self.stages.append(stage)

    def run(
        self,
        context: dict[str, Any],
        from_step: int = 1,
    ) -> dict[str, StageResult]:
        """
        Execute pipeline stages starting from a specified step.
        
        Args:
            context: Global analysis parameters, inputs, and overrides.
            from_step: Step number to start/resume execution from (1-indexed).
            
        Returns:
            Map of stage_name -> StageResult.
        """
        results: dict[str, StageResult] = context.get("previous_results", {})
        
        for stage in self.stages:
            if stage.step_number < from_step:
                continue

            t0 = time.perf_counter()
            stage_res = stage.run(context, results)
            duration_ms = int((time.perf_counter() - t0) * 1000)
            stage_res.duration_ms = duration_ms
            results[stage.name] = stage_res

            # Stop on critical failure
            if not stage_res.success:
                break

        return results
