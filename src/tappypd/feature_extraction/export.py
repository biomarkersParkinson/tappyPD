"""Shared feature extraction and CSV output for both motor tasks."""

from pathlib import Path

import pandas as pd

from .feature_extraction import feature_ext_analysis


def extract_and_save_features(distances, fps, *, task, output_dir):
    """Write one row to features.csv and return the same features as a dict."""

    extractor = feature_ext_analysis({"test_type": task})
    values, names = extractor._extract_features(distances, fps)

    # The first six names describe study metadata absent from single-video results.
    features = pd.DataFrame([values], columns=names[6:])

    features.to_csv(Path(output_dir) / "features.csv", index=False)

    return features.iloc[0].to_dict()