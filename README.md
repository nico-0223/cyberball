# Cyberball NAO Experiment

## Overview

This repository contains a Python implementation of a Cyberball-style ball-passing experiment developed for use with a SoftBank Robotics NAO robot and Advantech USB-4750 digital input hardware. The main program displays a fullscreen Pygame scene with two human/player positions and one NAO position, reads button presses from the USB-4750 device, moves the virtual ball between players, commands NAO arm movements, and writes basic experimental output data to text files.

The code appears to be intended for a laboratory setup rather than as a standalone desktop game. Several hardware-specific dependencies and configuration values must be supplied before the experiment can run.

## Main purpose

The main experiment loop is implemented in `cyball_OK.py`. It:

- Initializes Pygame and opens a fullscreen display.
- Initializes the NAO robot posture and arm position.
- Reads digital button states through an Advantech USB-4750 device.
- Moves a red ball image between player locations.
- Uses NAO arm gestures to represent passes from the robot.
- Records reaction times for the human participant/player receiving the ball.
- Saves reaction-time and receive-count data under `output_files/` when the session ends.

A helper script, `data_csv.py`, is included to convert a text output format into a CSV file, but it currently contains a placeholder input path and should be reviewed before use.

## Repository structure

```text
.
├── cyball_OK.py                 # Main Cyberball/Pygame experiment loop
├── LetturaPulsanti.py           # Reads USB-4750 digital input channels for player buttons
├── movearmsnao_cyberball.py     # NAO robot initialization, arm gestures, and shutdown movement
├── files_to_txt.py              # Writes experiment timing/count output to timestamped text files
├── data_csv.py                  # Utility for converting cleaned trial text data to CSV
├── USB-4750.xml                 # Advantech USB-4750 DAQNavi hardware profile
├── red_ball.png                 # Ball image used by the Pygame display
└── README.md                    # Project documentation
```

## Installation

No package manifest such as `requirements.txt`, `pyproject.toml`, or `environment.yml` is included. Install the dependencies manually in the Python environment used by your lab hardware.

A typical setup is:

```bash
git clone <repository-url>
cd cyberball
python -m venv .venv
source .venv/bin/activate
pip install pygame keyboard
```

The hardware-specific libraries are not available from this repository and may require vendor or robot SDK installation:

- `naoqi` for controlling the NAO robot.
- `Automation.BDaq` / Advantech DAQNavi Python bindings for USB-4750 input.

Depending on the NAOqi SDK version in use, the required Python version may be constrained by the robot SDK. Verify compatibility with the NAOqi and DAQNavi installations available in your environment.

## Dependencies and environment setup

### Python packages imported by the code

- `pygame` — display and animation for the Cyberball scene.
- `keyboard` — checks whether `q` has been pressed to exit the experiment.
- `naoqi` — connects to NAO services such as text-to-speech, motion, and posture.
- `Automation.BDaq` — reads Advantech USB-4750 digital input values.
- Python standard library modules: `os`, `time`, `math`, `datetime`, `csv`, and `re`.

### Hardware and configuration requirements

- A NAO robot reachable on the network.
- A valid NAO IP address in `movearmsnao_cyberball.py`:

  ```python
  nao_ip = "INSTERT NAO IP"
  port = 9559
  ```

- An Advantech USB-4750 device configured as `USB-4750,BID#0` in `LetturaPulsanti.py`.
- The `USB-4750.xml` DAQNavi profile file available from the repository root when the script is run.
- The `red_ball.png` image available from the repository root when the script is run.
- A display environment that supports Pygame fullscreen mode at the configured size of `1800x900`.

## How to run the experiment

1. Install the Python and hardware-specific dependencies.
2. Connect and configure the USB-4750 device.
3. Set the NAO robot IP address in `movearmsnao_cyberball.py`.
4. Run the main script from the repository root:

   ```bash
   python cyball_OK.py
   ```

5. Press `q` to stop the experiment. On exit, the script shuts down the Pygame display, calls the NAO ending movement, and writes output data.

## Example usage

Run a Cyberball session:

```bash
python cyball_OK.py
```

Convert a text data file to CSV after updating the placeholder path in `data_csv.py`:

```bash
python data_csv.py
```

`data_csv.py` currently writes `output.csv` to the user's Desktop.


## Dry-run tests

A small dry-run test suite is available under `tests/dry_run/`. These tests use Python's standard `unittest` framework and lightweight stubs for hardware/display modules so that the code can be smoke-tested without a connected NAO robot, Advantech USB-4750 device, or Pygame display.

Run the dry-run checks from the repository root:

```bash
python -m unittest discover -s tests/dry_run -v
```

The tests are intended to catch basic import, object-construction, and output-file regressions. They do not validate real robot motion, physical button wiring, or fullscreen display behavior.

## Inputs and outputs

### Inputs

- **Digital button input:** `LetturaPulsanti.py` reads one digital input port from the USB-4750 device and maps bits to player button labels such as `G1D`, `G1S`, `G3D`, and `G3S`.
- **Robot connection settings:** `movearmsnao_cyberball.py` uses `nao_ip` and port `9559` to connect to NAOqi services.
- **Hardware profile:** `USB-4750.xml` contains the DAQNavi device configuration.
- **Visual asset:** `red_ball.png` is loaded and scaled for the animated ball.

### Outputs

- `files_to_txt.py` creates an `output_files/` directory if needed.
- Each run writes a timestamped text file named like:

  ```text
  output_files/output_YYYYMMDD_HHMMSS.txt
  ```

- The output includes recorded response times and receive counts from the experiment state.
- `data_csv.py`, when configured with a valid text file path, writes `output.csv` to the user's Desktop.

## Configuration notes

- `SCREEN_WIDTH`, `SCREEN_HEIGHT`, and `BALL_SPEED` are constants in `cyball_OK.py`.
- Player positions, colors, and bar dimensions are hard-coded in `cyball_OK.py`.
- Button-to-player mappings are hard-coded in `LetturaPulsanti.py`.
- NAO movement angles and speech text are hard-coded in `movearmsnao_cyberball.py`.
- `data_csv.py` contains a placeholder path:

  ```python
  directory_path = "/Users/Desktop/..."
  ```

  Replace this with the path to the text file that should be converted.

No environment-variable based configuration was found in the repository.

## Known limitations and assumptions

- The project is hardware-dependent and is unlikely to run without a configured NAO robot and USB-4750 device.
- The repository does not include a dependency lock file or package manifest.
- The NAO IP address is a placeholder and must be edited before running the main experiment.
- The main display uses fullscreen mode and hard-coded dimensions.
- Output formatting in `files_to_txt.py` is simple text rather than a structured data format.
- `data_csv.py` uses `eval()` while converting cleaned text to a dictionary; only use it with trusted input files.
- `data_csv.py` appears to be a utility script requiring manual path edits before use.
- The code contains comments in both English and Italian.

## Citation and authorship

The existing repository description identifies this as a Cyberball experiment for the RobotiCSS lab. If you use or extend this repository, cite the repository or associated lab/project materials according to your institution's guidance.

## To be completed

- Add a formal dependency file, such as `requirements.txt` or `environment.yml`.
- Document the exact Python version and SDK versions used in the lab setup.
- Document the physical button wiring for each USB-4750 digital input channel.
- Replace placeholder paths and robot connection settings with a safer configuration mechanism.
