# VigilAI

A computer-vision monitoring prototype organized around `main.py`, a `camera_project/` directory, a YOLO-style class file (`coco.names`), and automated tests.

## Requirements

Python 3.9 or newer is recommended. Install the dependencies from `requirements.txt` in an isolated environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run locally

```bash
python main.py
```

The exact camera input, model paths, and output behavior are defined in `main.py` and `camera_project/`. Ensure that the required model files and camera permissions are available before running the program.

## Repository layout

| Path | Responsibility |
| --- | --- |
| `main.py` | Main application entry point |
| `camera_project/` | Camera and vision-related code |
| `coco.names` | Object-class labels used by the detector |
| `tests/` | Automated tests |

## Safety and privacy

Camera processing can collect sensitive data. Obtain consent, minimize retention, secure stored frames, and avoid exposing camera endpoints without authentication and encryption.
