# Goal-Oriented Dynamic Object Interaction and Rearrangement Using Visual Perception and Localization

**Robotics Dissertation Project | B.Sc. (Hons.) Electronics | University of Delhi**

## Overview

This project investigates a goal-oriented robotic manipulation framework that combines visual perception, workspace localization, task planning and robot control to enable an autonomous robot to interact with and rearrange objects in a defined workspace.

The central idea is to move beyond simple object detection or predefined motion sequences. Instead, the robot should observe the workspace, estimate object positions, compare the observed arrangement with a desired goal state, determine the actions required, and evaluate the resulting workspace after execution.

The proposed system follows an iterative perception–planning–action framework:

**Observe → Localize → Reason → Plan → Execute → Re-observe**

The project is being developed as a modular robotics research platform, with an emphasis on reliable perception, explicit goal-state representation, decision-making and recovery from uncertain observations.

## Research Objectives

- Develop a visual perception pipeline for identifying and tracking objects in a tabletop workspace.
- Estimate workspace coordinates using ArUco markers and geometric transformations.
- Convert visual observations into structured object representations.
- Represent desired object arrangements as explicit goal states.
- Develop a task planner capable of determining the actions required to reach a target arrangement.
- Integrate high-level planning with low-level robot control.
- Investigate feedback-based execution, observation validation and recovery from uncertain or unsuccessful actions.

## System Architecture

The software is organized into modular components.

| Module | Responsibility |
|---|---|
| `perception/` | Object detection, colour segmentation, ArUco detection and workspace observation |
| `calibration/` | Workspace mapping, localization and coordinate transformations |
| `planning/` | Goal-state representation, task planning, state-machine logic, execution coordination and recovery |
| `control/` | Robot hardware interface and predefined arm poses |
| `experiments/` | Experimental data, validation scripts and analysis |
| Root-level test scripts | Testing individual components and integrated perception pipelines |

### Intended Operational Pipeline

1. **Workspace observation:** Capture images of the workspace using a camera.
2. **Object perception:** Detect relevant objects using visual features and colour segmentation.
3. **Marker detection:** Detect ArUco markers to establish geometric references.
4. **Workspace localization:** Transform image coordinates into workspace coordinates.
5. **State representation:** Construct a structured representation of the observed objects and their estimated positions.
6. **Goal-state comparison:** Compare the current arrangement with the target arrangement.
7. **Task planning:** Determine the actions required to reduce the difference between the current and desired states.
8. **Robot execution:** Translate planned actions into robot-control commands.
9. **Feedback and recovery:** Re-observe the workspace and evaluate whether the intended state change occurred.

The complete closed-loop sequence is the intended system architecture; individual components are being implemented and validated progressively.

## Perception and Localization

The perception subsystem combines:

- ArUco marker detection.
- Colour-based object segmentation.
- Workspace observation and object tracking.
- Geometric workspace localization.
- Image-to-workspace coordinate transformation.

Localization quality is evaluated through repeated observations, marker correspondence checks, reprojection errors and comparisons across different viewing conditions.

The system also considers ambiguous or incomplete observations rather than assuming that every object can always be localized successfully.

## Goal-Oriented Planning

The planning subsystem is designed around an explicit representation of the current workspace state and the desired goal state.

Its components include:

- Goal-state representation.
- Perception-to-planning data conversion.
- Rule-based task planning.
- State-machine-based task coordination.
- Robot execution coordination.
- Recovery and validation logic.

An important design objective is to prevent execution when the perception system cannot provide sufficiently reliable information for a planned action.

## Hardware Platform

The project uses a Raspberry Pi-based robotics development platform and supporting electronic and robotic hardware.

| Component | Purpose |
|---|---|
| Raspberry Pi | Main computational platform |
| Camera | Workspace observation and visual perception |
| Robot controller board | Hardware-level communication and control |
| Servo actuators | Robotic arm and manipulation movements |
| Mobile robot platform | Robotic movement and workspace interaction |
| ArUco markers | Visual references for localization |
| Tabletop workspace and objects | Experimental environment |

*Exact hardware configuration and actuator details will be documented as the platform is finalized.*

## Software and Technologies

- Python
- OpenCV
- NumPy
- ArUco marker detection
- Raspberry Pi
- Robot controller SDK
- Git and GitHub

The project is structured to keep perception, planning, calibration and hardware control separate, making individual components easier to test and improve.

## Experimental Work

The repository contains experimental scripts, localization logs, perception tests and diagnostic images.

Current experimental work includes:

- ArUco marker detection under different viewing conditions.
- Localization stability analysis.
- Repeated object-position estimation.
- Workspace observation validation.
- Colour segmentation tests.
- Servo feedback and component-level hardware tests.
- Integrated live perception pipeline testing.

Experimental logs are retained to support reproducibility, error analysis and future comparisons.

## Current Development Status

The project is under active development.

| Subsystem | Development status |
|---|---|
| ArUco marker detection | Implemented and tested |
| Colour segmentation | Implemented and tested |
| Workspace observation | Implemented and tested |
| Workspace localization | Implemented; validation ongoing |
| Goal-state representation | Implemented |
| Task planning | Implemented; further validation ongoing |
| State-machine coordination | Implemented |
| Robot hardware interface | Developed |
| Component-level hardware testing | Conducted |
| Complete autonomous physical rearrangement | Future integration and validation objective |

The distinction between software validation, component-level hardware testing and complete autonomous physical operation is maintained throughout the project.

## Repository Structure

```text
robotics-dissertation/
│
├── calibration/
│   ├── robot_workspace_transform.py
│   ├── workspace_localizer.py
│   └── workspace_map.py
│
├── control/
│   ├── arm_poses.py
│   └── robot_interface.py
│
├── experiments/
│   ├── analyze_aruco_stability.py
│   ├── analyze_far_markers.py
│   ├── validate_aruco_log.py
│   └── experimental logs
│
├── perception/
│   ├── aruco_detection.py
│   ├── aruco_tracker.py
│   ├── capture_workspace.py
│   ├── color_segmentation.py
│   ├── workspace_observer.py
│   └── workspace_perception.py
│
├── planning/
│   ├── goal_state.py
│   ├── perception_adapter.py
│   ├── task_planner.py
│   ├── state_machine.py
│   ├── robot_executor.py
│   └── recovery.py
│
├── test_live_localization.py
├── test_live_pipeline.py
├── test_marker_detection.py
├── test_red_segmentation.py
├── test_servo_feedback.py
├── test_workspace_observer.py
│
├── .gitignore
└── README.md
```

## Setup and Configuration

### 1. Clone the repository

```bash
git clone https://github.com/SmartlyAshly/robotics-dissertation.git
cd robotics-dissertation
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

Install the required Python packages after consulting the project's dependency list.

A `requirements.txt` file will be added after the current development dependencies and compatible versions have been verified.

### 4. Configure the robot controller SDK

The robot hardware interface imports `ros_robot_controller_sdk`, which is provided separately by the robot platform.

The SDK is not bundled with this repository.

The default Raspberry Pi SDK location used by the current configuration is:

```text
/home/pi/masterpi_project/reference
```

For a different installation location, configure the environment variable:

```bash
export ROBOT_SDK_PATH="/path/to/robot/sdk"
```

The SDK must be installed separately and must be compatible with the robot controller hardware.

### 5. Hardware and calibration requirements

Camera access, robot-controller connectivity, workspace calibration and actuator configuration are required for hardware-dependent experiments.

The calibration files generated for a particular physical setup may need to be recreated or supplied separately.

## Future Development

Planned development includes:

- Improving localization robustness under different viewing conditions.
- Refining object-state estimation and uncertainty handling.
- Improving task planning for multi-object rearrangement.
- Integrating perception, planning and robot execution into a validated feedback loop.
- Evaluating execution success through repeated observations.
- Investigating dynamic object interaction and more advanced decision-making approaches.
- Quantitative evaluation of localization accuracy, planning performance and task completion.

## Research Focus

This project explores the intersection of:

- Robotics and autonomous manipulation.
- Computer vision and visual perception.
- Geometric localization.
- Goal-oriented task planning.
- Robot control and feedback systems.
- Intelligent autonomous systems.

## Author

**Robotics Dissertation Project**\
B.Sc. (Hons.) Electronics\
University of Delhi

**Repository:** https://github.com/SmartlyAshly/robotics-dissertation

---

*This repository documents an ongoing academic research and development project. Implementation details, experimental results and system capabilities will be updated as development and validation progress.*
