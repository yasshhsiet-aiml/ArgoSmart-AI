"""Climate what-if scenario engine for AgroSmart AI.

This module applies user-defined climate changes to the exact feature columns
used by the Phase 3 crop and yield models, then compares baseline and scenario
predictions. It is a sensitivity/what-if tool, NOT a weather forecast or crop
growth simulator.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


DEFAULT_CLIMATE_ALIASES = {
    "temperature": ["temperature_c", "temperature", "avg_temperature", "temp"],
    "rainfall": ["rainfall_mm", "rainfall", "precipitation_mm", "precipitation"],
    "humidity": ["relative_humidity", "humidity", "humidity_percent"],
}


class ClimateScenarioEngine:
    def __init__(self, crop_bundle: dict, yield_bundle: dict):
        self.crop_model = crop_bundle["model"]
        self.crop_features = list(crop_bundle["feature_columns"])
        self.yield_model = yield_bundle["model"]
        self.yield_features = list(yield_bundle["feature_columns"])

    @staticmethod
    def _normalise_payload(payload, columns, task_name):
        missing = [c for c in columns if c not in payload]
        if missing:
            raise ValueError(f"{task_name} input is missing model features: {missing}")
        frame = pd.DataFrame([{c: payload[c] for c in columns}], columns=columns)
        if frame.isnull().any().any():
            raise ValueError(f"{task_name} input contains missing feature values.")
        return frame

    @staticmethod
    def _find_column(columns, climate_key):
        aliases = DEFAULT_CLIMATE_ALIASES[climate_key]
        for alias in aliases:
            if alias in columns:
                return alias
        return None

    def _modify_climate(self, payload, feature_columns, changes):
        frame = self._normalise_payload(payload, feature_columns, "Model")
        applied = {}
        not_used = {}

        for key in ("temperature", "rainfall", "humidity"):
            change = changes.get(key, {})
            if not change:
                continue

            column = self._find_column(feature_columns, key)
            if column is None:
                not_used[key] = "No matching climate feature in this model."
                continue

            mode = change.get("mode", "delta")
            value = float(change.get("value", 0))

            if mode == "delta":
                new_value = float(frame.loc[0, column]) + value
            elif mode == "percent":
                new_value = float(frame.loc[0, column]) * (1 + value / 100.0)
            elif mode == "set":
                new_value = value
            else:
                raise ValueError(
                    f"Invalid mode '{mode}' for {key}. Use delta, percent or set."
                )

            if key == "rainfall" and new_value < 0:
                raise ValueError("Rainfall cannot be negative.")
            if key == "humidity" and not 0 <= new_value <= 100:
                raise ValueError("Relative humidity must be between 0 and 100.")
            if key == "temperature" and not -20 <= new_value <= 60:
                raise ValueError("Temperature scenario is outside the supported safety range (-20 to 60 °C).")

            old_value = float(frame.loc[0, column])
            frame[column] = frame[column].astype(float)  # int columns cannot hold float scenario values
            frame.loc[0, column] = new_value
            applied[key] = {
                "feature": column,
                "baseline": old_value,
                "scenario": new_value,
                "change": new_value - old_value,
            }

        return frame, applied, not_used

    @staticmethod
    def _class_prediction(model, frame):
        label = model.predict(frame)[0]
        result = {"crop": str(label), "class_scores": None}

        if hasattr(model, "predict_proba"):
            probabilities = np.asarray(model.predict_proba(frame))[0]
            classes = list(getattr(model, "classes_", range(len(probabilities))))
            scores = [
                {"crop": str(cls), "score": float(prob)}
                for cls, prob in zip(classes, probabilities)
            ]
            scores.sort(key=lambda item: item["score"], reverse=True)
            result["class_scores"] = scores
        return result

    @staticmethod
    def _yield_prediction(model, frame):
        return float(np.asarray(model.predict(frame)).reshape(-1)[0])

    def compare(self, payload):
        crop_input = payload.get("crop_inputs")
        yield_input = payload.get("yield_inputs")
        changes = payload.get("climate_changes", {})

        if not isinstance(crop_input, dict) or not isinstance(yield_input, dict):
            raise ValueError("Provide both crop_inputs and yield_inputs objects.")
        if not isinstance(changes, dict):
            raise ValueError("climate_changes must be an object.")

        crop_base = self._normalise_payload(crop_input, self.crop_features, "Crop")
        yield_base = self._normalise_payload(yield_input, self.yield_features, "Yield")

        crop_scenario, crop_applied, crop_unused = self._modify_climate(
            crop_input, self.crop_features, changes
        )
        yield_scenario, yield_applied, yield_unused = self._modify_climate(
            yield_input, self.yield_features, changes
        )

        crop_baseline_result = self._class_prediction(self.crop_model, crop_base)
        crop_scenario_result = self._class_prediction(self.crop_model, crop_scenario)

        yield_baseline = self._yield_prediction(self.yield_model, yield_base)
        yield_scenario_value = self._yield_prediction(self.yield_model, yield_scenario)
        difference = yield_scenario_value - yield_baseline
        percent = (
            (difference / abs(yield_baseline)) * 100.0
            if abs(yield_baseline) > 1e-12 else None
        )

        # Do not imply a change was evaluated if neither model uses that variable.
        applied_any = sorted(set(crop_applied) | set(yield_applied))
        unused_all = {
            key: {
                "crop_model": crop_unused.get(key),
                "yield_model": yield_unused.get(key),
            }
            for key in changes
            if key not in applied_any
        }

        return {
            "analysis_type": "climate_what_if_scenario",
            "notice": (
                "This is a model-based sensitivity analysis, not a weather forecast "
                "or a validated crop-growth simulation. Results depend on training data."
            ),
            "crop_recommendation": {
                "baseline": crop_baseline_result,
                "scenario": crop_scenario_result,
                "recommendation_changed": (
                    crop_baseline_result["crop"] != crop_scenario_result["crop"]
                ),
                "climate_features_applied": crop_applied,
            },
            "yield_prediction": {
                "unit": "same unit as the Phase 3 yield target (expected t/ha)",
                "baseline": yield_baseline,
                "scenario": yield_scenario_value,
                "difference": difference,
                "percentage_change": percent,
                "climate_features_applied": yield_applied,
            },
            "unused_climate_changes": unused_all,
        }