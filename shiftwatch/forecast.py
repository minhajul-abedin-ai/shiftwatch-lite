"""Leakage-aware rolling-origin evaluation for simple demand baselines.

This module evaluates one-step or fixed-horizon forecasts from an ordered
numeric series. It does not infer timestamps, fill gaps, or tune parameters.
"""
import math


def _series(values):
    result = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("series values must be finite numbers")
        result.append(float(value))
    if len(result) < 3:
        raise ValueError("at least three observations are required")
    return result


def evaluate_rolling_origin(values, initial_train_size, horizon=1, step=1, seasonal_period=None):
    """Return MAE/RMSE for persistence and optionally seasonal-naive baselines.

    At each origin, only observations before the origin are used. Metrics pool
    all forecast points across origins and horizons. The caller must provide
    data in chronological order and handle missing timestamps before calling.
    """
    y = _series(values)
    for name, value in (("initial_train_size", initial_train_size), ("horizon", horizon), ("step", step)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if initial_train_size < 2 or initial_train_size + horizon > len(y):
        raise ValueError("initial_train_size must leave at least one complete forecast window")
    if seasonal_period is not None:
        if isinstance(seasonal_period, bool) or not isinstance(seasonal_period, int) or seasonal_period < 1:
            raise ValueError("seasonal_period must be a positive integer")
        if seasonal_period > initial_train_size:
            raise ValueError("seasonal_period cannot exceed the initial training window")

    errors = {"persistence": []}
    if seasonal_period is not None:
        errors["seasonal_naive"] = []
    origins = list(range(initial_train_size, len(y) - horizon + 1, step))
    for origin in origins:
        for offset in range(horizon):
            actual = y[origin + offset]
            errors["persistence"].append(actual - y[origin - 1])
            if seasonal_period is not None:
                seasonal_index = origin + offset - seasonal_period
                errors["seasonal_naive"].append(actual - y[seasonal_index])

    results = {}
    for model, residuals in errors.items():
        results[model] = {
            "mae": sum(abs(e) for e in residuals) / len(residuals),
            "rmse": math.sqrt(sum(e * e for e in residuals) / len(residuals)),
            "forecast_points": len(residuals),
        }
    return {
        "initial_train_size": initial_train_size,
        "horizon": horizon,
        "step": step,
        "origins": len(origins),
        "seasonal_period": seasonal_period,
        "models": results,
        "note": "Chronological baseline evaluation only; no tuning, uncertainty intervals, or claim of out-of-sample research performance.",
    }
