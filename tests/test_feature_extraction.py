"""Signal-level tests for tappyPD. No videos or pose models are needed."""

import numpy as np
import pytest

from tappypd.feature_extraction.feature_extraction import feature_ext_analysis

FPS = 30


def movement_signal(cycle_lengths):
    """Generate one sinusoidal movement per cycle length (in frames)."""
    return np.concatenate(
        [
            1.0 + 0.6 * np.sin(2 * np.pi * np.arange(length) / length)
            for length in cycle_lengths
        ]
    )


def extract(task, signal):
    extractor = feature_ext_analysis({"test_type": task})
    values, names = extractor._extract_features(signal, FPS)
    # The first six column names describe metadata, not movement features.
    return dict(zip(names[6:], values, strict=True))


@pytest.mark.parametrize("task", ["ft", "la"])
def test_regular_movement(task):
    # 15 frames per cycle at 30 fps gives two movements per second.
    signal = movement_signal([15] * 20)
    features = extract(task, signal)

    assert features["avg_cycle_duration"] == pytest.approx(0.5)
    assert features["cov_cycle_duration"] == pytest.approx(0.0, abs=1e-10)
    assert features["num_interruptions"] == 0


@pytest.mark.parametrize("task", ["ft", "la"])
def test_one_long_cycle(task):
    signal = movement_signal([15] * 9 + [30] + [15] * 9)
    features = extract(task, signal)

    assert features["num_interruptions"] == 1


@pytest.mark.parametrize("task", ["ft", "la"])
def test_short_signal_is_rejected(task):
    with pytest.raises(ValueError):
        extract(task, movement_signal([10]))


# Regression baseline from tappyPD commit 611ebd7
BASELINE = {
    "ft": {
        "avg_amplitude": 1.19537041065,
        "avg_percycle_max_speed": 8.08700590054,
        "avg_percycle_avg_speed": 4.87065899091,
        "avg_cycle_duration": 0.5,
        "amp_slope": -3.54440536265e-6,
        "cycle_slope": -0.001238390093,
        "speed_slope": 0.01243551645,
        "cov_cycle_duration": 0.13333333333,
        "cov_amp": 5.12048206119e-5,
        "cov_percycle_max_speed": 7.56877492054e-6,
        "cov_percycle_avg_speed": 0.13741858966,
        "num_interruptions": 0,
    },
    "la": {
        "avg_amplitude": 1.18049958885,
        "avg_percycle_max_speed": 8.29715814525,
        "avg_percycle_avg_speed": 4.80821083939,
        "avg_cycle_duration": 0.5,
        "amp_slope": 2.38132640067e-5,
        "cycle_slope": -0.001238390093,
        "speed_slope": 0.01198822006,
        "cov_cycle_duration": 0.13333333333,
        "cov_amp": 0.00023979500959,
        "cov_percycle_max_speed": 3.41174538648e-5,
        "cov_percycle_avg_speed": 0.13412055979,
        "num_interruptions": 0,
    },
}


@pytest.mark.parametrize("task", ["ft", "la"])
def test_alternating_cycles_regression(task):
    signal = movement_signal([12, 18] * 10)
    features = extract(task, signal)

    assert features == pytest.approx(BASELINE[task], rel=1e-6, abs=1e-9)


@pytest.mark.parametrize("task", ["ft", "la"])
def test_single_video_export(task, tmp_path):
    """Check CSV column order, row count and values for both tasks."""

    import csv

    from tappypd.feature_extraction.export import extract_and_save_features

    signal = movement_signal([12, 18] * 10)

    output_dir = str(tmp_path) if task == "ft" else tmp_path

    result = extract_and_save_features(
        signal,
        FPS,
        task=task,
        output_dir=output_dir,
    )

    with (tmp_path / "features.csv").open(newline="") as file:
        reader = csv.DictReader(file)

        assert reader.fieldnames == list(BASELINE[task])

        rows = list(reader)

    assert len(rows) == 1

    saved = {name: float(value) for name, value in rows[0].items()}

    assert result == pytest.approx(
        BASELINE[task],
        rel=1e-6,
        abs=1e-9,
    )

    assert saved == pytest.approx(
        result,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize("task", ["ft", "la"])
def test_calculate_features_without_export(task, tmp_path, monkeypatch):

    from tappypd.feature_extraction.export import calculate_features

    monkeypatch.chdir(tmp_path)

    signal = movement_signal([12, 18] * 10)

    features = calculate_features(signal, FPS, task=task)

    assert features.shape == (1, 12)

    assert features.iloc[0].to_dict() == pytest.approx(
        BASELINE[task],
        rel=1e-6,
        abs=1e-9,
    )

    assert not list(tmp_path.iterdir())
