"""Shared feature calculation and CSV export for both motor tasks."""

from pathlib import Path

import pandas as pd

from .feature_extraction import feature_ext_analysis


def calculate_features(distances, fps, *, task):
    """Return a one-row DataFrame without writing files."""

    extractor = feature_ext_analysis({"test_type": task})
    values, names = extractor._extract_features(distances, fps)

    # Skip the six study metadata columns for a single recording.
    return pd.DataFrame([values], columns=names[6:])


def save_features_csv(features, output_dir):
    """Write the feature table to an existing directory."""

    features.to_csv(Path(output_dir) / "features.csv", index=False)


def extract_and_save_features(distances, fps, *, task, output_dir):
    """Preserve the existing FT and LA interface."""

    features = calculate_features(distances, fps, task=task)

    save_features_csv(features, output_dir)

    return features.iloc[0].to_dict()
