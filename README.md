# systemmanitor

A modern cross-platform desktop system monitor built with Python, PySide6 and psutil.

## v0.2.0 Phase 1

This phase introduces a modular foundation and moves system sampling out of the GUI thread.

### Current features
- Live CPU, memory and swap usage
- CPU and memory history sparklines
- CPU core counts and frequency
- Temperature sensors when exposed by the OS
- Mounted filesystem usage and disk I/O counters
- Network interface addresses and aggregate traffic speed
- Process list with search, CPU and memory information
- Battery status where supported
- System and runtime information
- Reserved integrated Benchmark page for the next phase

### Requirements
- Python 3.10+
- PySide6
- psutil

## Run

```bash
<<<<<<< HEAD
git clone https://github.com/porialinux/systemmanitor.git
cd systemmanitor
=======
python -m venv .venv
source .venv/bin/activate       # Linux / macOS
# .venv\\Scripts\\activate      # Windows
python -m pip install -r requirements.txt
python main.py
>>>>>>> d6b3882 (add folder and clean file)
```

## Tests

```bash
python -m pip install pytest
pytest
```

## Platform notes
Generic telemetry uses psutil. Hardware-specific GPU metrics are intentionally not fabricated: platform adapters will be added incrementally for NVIDIA, AMD and Apple hardware. Some sensors and process details depend on operating-system permissions and driver support.

## Roadmap
- Phase 1: Modular architecture and monitoring worker
- Phase 2: Platform-specific GPU telemetry and richer monitoring
- Phase 3: Integrated benchmark suite
- Phase 4: UI polish, reports and settings
- Phase 5: Linux, Windows and macOS packaging and CI
