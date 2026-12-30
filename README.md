
<p align="center">
  <img src="https://raw.githubusercontent.com/biomarkersParkinson/tappyPD/HEAD/assets/tappyPD.png" alt="tappyPD logo: finger tapping and leg agility analysis" width="420" />
</p>

<p align="center">
  <a href="https://github.com/biomarkersParkinson/tappyPD/actions/workflows/ci.yml">
    <img src="https://github.com/biomarkersParkinson/tappyPD/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI">
  </a>
</p>

<h2 align="center">Video-based quantification of motor characteristics in Parkinson's disease</h2>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#publications">Publications</a> ·
  <a href="#citation">Citation</a> ·
  <a href="https://github.com/biomarkersParkinson/tappyPD/blob/HEAD/LICENSE">License</a>
</p>

tappyPD is an open-source tool for analyzing finger tapping and leg agility from MDS-UPDRS video. It extracts movement keypoints, computes motor characterisitics measures, and supports visualization.

## 

<table>
  <tr>
    <th>Finger tapping</th>
    <th>Leg agility</th>
  </tr>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/biomarkersParkinson/tappyPD/HEAD/assets/FT.gif" alt="Finger tapping analysis demo" width="100%" /></td>
    <td width="50%"><img src="https://raw.githubusercontent.com/biomarkersParkinson/tappyPD/HEAD/assets/LA.gif" alt="Leg agility analysis demo" width="100%" /></td>
  </tr>
</table>

## Publications

This repository contains the official implementation of our papers:  

### Finger tapping

**[Interpretable and Granular Video-Based Quantification of Motor Characteristics from the Finger Tapping Test in Parkinson's Disease](https://doi.org/10.1038/s41531-026-01307-w).**

Tahereh Zarrat Ehsan, Michael Tangermann, Yağmur Güçlütürk, S. Shin, K. C. Ho, Bastiaan R. Bloem, Luc J. W. Evers  
*npj Parkinson's Disease*, 2026.

### Leg agility

**[Video-based quantification of leg agility in Parkinson’s disease and its relationship to upper extremity motor impairments](https://doi.org/10.1038/s41531-026-01558-7).**

Tahereh Zarrat Ehsan, Michael Tangermann, King Chung Ho, Bastiaan R. Bloem, Luc J. W. Evers  
*npj Parkinson's Disease*, 2026.

---

## Repository structure

```text
tappyPD/
|-- pyproject.toml
|-- environment.yml
|-- README.md
|-- LICENSE
|-- assets/
|-- examples/
|   |-- ft_video_analysis.py
|   |-- la_video_analysis.py
|   `-- data/
|       |-- finger_tapping_test.mp4
|       `-- leg_agility_test.mp4
`-- src/
    `-- tappypd/
        |-- __init__.py
        |-- api.py
        |-- _finger_tapping.py
        |-- _leg_agility.py
        |-- feature_extraction/
        |-- preprocessing/
        `-- models/
            |-- __init__.py
            `-- hand_landmarker.task
```

## Installation

Requires **Python 3.12**.

```bash
python -m pip install "tappyPD[ft,yolo,metrabs]"
```

Install only the optional backends you need:

| Extra | Workflow |
|---|---|
| `ft` | Finger tapping with MediaPipe |
| `yolo` | Leg agility with YOLO |
| `metrabs` | Leg agility with MeTRAbs |

For example, `python -m pip install "tappyPD[ft]"` installs finger-tapping support.

## Usage

### Finger tapping

```python
from tappypd import FingerTapping

analyzer = FingerTapping(video_path="finger_tapping.mp4", hand="Right")
results = analyzer.analyze()
print(results)
```

### Leg agility

```python
from tappypd import LegAgility

analyzer = LegAgility(
    video_path="leg_agility.mp4",
    leg="Right",
    backend="yolo",
)
results = analyzer.analyze()
print(results)
```

Use `backend="metrabs"` to select MeTRAbs and install the `metrabs` extra.
For either analyzer, select `"Left"` or `"Right"` for the limb.

`analyze()` returns a dictionary mapping feature names to values. It also saves
`features.csv` and an annotated video. Default output directories are
`results/finger_tapping/<video stem>/` and
`results/leg_agility/<backend>/<video stem>/`, relative to your working directory.
Pass `output_dir="my_results"` to choose another folder. Repeated runs in the same
folder can overwrite outputs. Pass `show_video=True` to display video during analysis;
no video window opens by default.

The hand-landmark model is bundled with the package. YOLO and MeTRAbs may download
weights on first use. Supply `yolo_model_path` or `metrabs_model_path` to use an
existing model. MeTRAbs also accepts the `METRABS_MODEL_PATH` environment variable.
See the third-party model license information below.

### Sample videos and command-line examples

The Python API works with your own videos without cloning this repository.
Sample videos and example scripts are available separately in `examples/` on
GitHub. Download the matching release and run these commands from its root:

```bash
python examples/ft_video_analysis.py --video_path examples/data/finger_tapping_test.mp4 --hand2track Right
python examples/la_video_analysis.py --video_path examples/data/leg_agility_test.mp4 --leg2track Right --backend yolo --save_dir examples/results/yolo
python examples/la_video_analysis.py --video_path examples/data/leg_agility_test.mp4 --leg2track Right --backend metrabs --save_dir examples/results/metrabs
```

The example scripts call the same public Python API and display the annotated
video. Their outputs go under `examples/results/` by default.

## 📥 Data Access

Data from the [Personalized Parkinson Project](https://www.personalizedparkinsonproject.com/home) used in the present study were retrieved from the [PEP database](https://pep.cs.ru.nl/index.html).  
The PPP data are available upon request via [ppp-data@radboudumc.nl](mailto:ppp-data@radboudumc.nl).  
More details on the procedure can be found on the [project website](https://www.personalizedparkinsonproject.com/home).

---

## Citation

If you use this repository in your research, please cite the relevant paper(s) below.

### Finger tapping

> Zarrat Ehsan, T., Tangermann, M., Güçlütürk, Y., Shin, S., Ho, K. C., Bloem, B. R., & Evers, L. J. W.  
> *Interpretable and Granular Video-Based Quantification of Motor Characteristics from the Finger-Tapping Test in Parkinson’s Disease.*  
> **npj Parkinson’s Disease**, 2026.  
> https://doi.org/10.1038/s41531-026-01307-w

### Leg agility

> Zarrat Ehsan, T., Tangermann, M., Ho, K. C., Bloem, B. R., & Evers, L. J. W.  
> *Video-based quantification of leg agility in Parkinson’s disease and its relationship to upper extremity motor impairments.*  
> **npj Parkinson’s Disease**, 2026.  
> https://doi.org/10.1038/s41531-026-01558-7

---

## 📘 BibTeX

```bibtex
@article{zarratehsan2026finger,
  title = {Interpretable and Granular Video-Based Quantification of Motor Characteristics from the Finger-Tapping Test in Parkinson's Disease},
  author = {Zarrat Ehsan, Tahereh and Tangermann, Michael and G{\"u}{\c{c}}l{\"u}t{\"u}rk, Ya{\u{g}}mur and Shin, S. and Ho, K. C. and Bloem, Bastiaan R. and Evers, Luc J. W.},
  journal = {npj Parkinson's Disease},
  year = {2026},
  doi = {10.1038/s41531-026-01307-w}
}

@article{zarratehsan2026leg,
  title = {Video-based quantification of leg agility in {Parkinson's} disease and its relationship to upper extremity motor impairments},
  author = {Zarrat Ehsan, Tahereh and Tangermann, Michael and Ho, King Chung and Bloem, Bastiaan R. and Evers, Luc J. W.},
  journal = {npj Parkinson's Disease},
  year = {2026},
  doi = {10.1038/s41531-026-01558-7}
}
```

---

## 📜 License

This project is licensed under the Apache 2.0 License.


### 📜 Third-party licenses

This project uses third-party software and models with their respective licenses. Ultralytics YOLO is licensed under AGPL-3.0, MediaPipe is licensed under Apache-2.0, and the MeTRAbs source code is licensed under the MIT License. MeTRAbs pretrained models are provided for non-commercial use only and are subject to the licensing restrictions specified by the MeTRAbs authors.
