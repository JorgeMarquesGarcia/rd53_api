# RD53A Cosmic-Ray Telescope — Control & DAQ Framework

Python/PyQt5 framework to configure, calibrate, take data with and analyse a three-plane cosmic-ray telescope built with CMS **RD53A** pixel chips. It drives the CMS **Ph2_ACF** DAQ software (`CMSITminiDAQ`) so the user never has to edit XML/TXT configuration files by hand.

Developed as a Master's thesis (TFM), Master in Electronic Engineering, University of Zaragoza.

## Hardware

- **Z0**: RD53A Single Chip Card (SCC). Its Hit-OR output is the trigger source.
- **Z1, Z2**: RD53A quad hybrids (HDI).
- Readout: FC7 board (Kintex-7 FPGA) running the Ph2_ACF firmware.

## Requirements

- Docker (AlmaLinux 9 image, see [`Docker/README.md`](Docker/README.md)).
- Ph2_ACF **v6-02** compiled inside the container. Its path is set in the Config tab.
- Hardware access (USB/IPbus) only works on the Linux host. On Windows the GUI and offline analysis work, but not the DAQ.

## Quick start

```bash
# 1. Build the image (once)
cd Docker
docker build -t lab-framework:latest .
cd ..

# 2. Start the container (example scripts, adapt paths to your machine)
./Docker/run_docker_linux.sh      # Windows: Docker\run_windows.bat

# 3. Inside the container
python3 -m src.gui.app
```

## GUI workflow

| Tab | Purpose |
|---|---|
| **Config** | Select the hardware XML and the per-chip TXT files, choose active chips. |
| **Calibration** | Pixel Alive, threshold equalisation/minimisation, S-curve, noise mask, gain and latency scans. |
| **Acquisition** | Physics runs triggered by the SCC Hit-OR, with selectable number of planes in coincidence. |
| **Analysis** | Hit and noise analysis, energy (ToT), latency, 3D tracks and detector alignment. |

## Repository layout

```
src/
├── acquisition/   Physics run definitions (maps + scans)
├── calibration/   Calibration scans, maps and procedures
├── analysis/      Hit, noise, energy, latency and gain analysis
├── chip/          Detector geometry and register map
├── config/        XML / TXT / ROOT file managers and system config
├── core/          Base classes, masks, exceptions, state handling
├── remote/        Terminal wrapper around CMSITminiDAQ
├── results/       Result objects passed between layers
├── workflow/      State machine and orchestrator
├── plotter/       Matplotlib plotters
├── gui/           PyQt5 application (entry point: src/gui/app.py)
├── docs/          Design documentation
└── test/          Tests and manual run scripts
Docker/            Dockerfile and launch scripts
```

## Documentation

- [`src/docs/GLOBAL_STRUCTURE.md`](src/docs/GLOBAL_STRUCTURE.md): module-by-module description.
- [`src/docs/STATE_MACHINE.md`](src/docs/STATE_MACHINE.md) and [`src/docs/StateMachine_architecture.md`](src/docs/StateMachine_architecture.md): orchestration state machine.
- [`src/docs/Alignment.md`](src/docs/Alignment.md): telescope geometry and alignment with cosmic tracks.
- [`Docker/README.md`](Docker/README.md): container build and launch.
- Ph2_ACF: [official documentation](https://ph2acf.docs.cern.ch/) and [repository](https://gitlab.cern.ch/cms_tk_ph2/Ph2_ACF) (tag `v6-02`).

## Author

Jorge Marqués García — University of Zaragoza.

## License

Released under the [MIT License](LICENSE).
