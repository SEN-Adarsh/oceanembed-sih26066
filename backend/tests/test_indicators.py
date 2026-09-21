import numpy as np

from backend.app.indicators import (
    confidence_layer,
    stratification_proxy,
    temperature_anomaly,
    thermocline_depth,
)


def test_temperature_anomaly_preserves_dimensions_and_masks_invalid_values():
    values = np.array([[10.0, 12.0], [np.nan, 15.0]])
    result = temperature_anomaly(values, np.array([10.0, 14.0]))

    assert result.shape == values.shape
    assert np.allclose(result, np.array([[0.0, 2.0], [np.nan, 1.0]]), equal_nan=True)


def test_thermocline_depth_selects_largest_temperature_gradient():
    depths = np.array([0.0, 10.0, 20.0, 30.0])
    profile = np.array([25.0, 24.0, 18.0, 17.0])

    assert thermocline_depth(profile, depths) == 10.0


def test_confidence_categories_reflect_valid_fraction():
    result = confidence_layer(np.array([True, True, False, False]))

    assert result == "medium"
    assert confidence_layer(np.array([True, True, True, True])) == "high"
    assert confidence_layer(np.array([True, True, True, False, False])) == "medium"


def test_stratification_proxy_is_unavailable_for_incomplete_profile():
    assert np.isnan(stratification_proxy(np.array([25.0, np.nan]), np.array([0.0, 10.0])))
