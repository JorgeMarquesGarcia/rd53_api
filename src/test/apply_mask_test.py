from pathlib import Path

from src.analysis.analysis_noise import NoiseAnalysis
from src.calibration.procedures.noisemaskcal import NoiseMaskCalibration
from src.config.root.root_manager import RootManager
from src.config.system_config import SystemConfig


WORKSPACE = Path(r"C:\Users\jmarques\Containers\RD53")
PH2_ACF_DIR = WORKSPACE / "Ph2_ACF"
RESULTS_DIR = WORKSPACE / "RD53A_GUI" / "Results"
ROOT_PATH = RESULTS_DIR / "Run000197_Physics_Board000.root"
XML_PATH = RESULTS_DIR / "Run000197_CMSIT_RD53A_Detector.xml"
TXT_BASE_DIR = WORKSPACE / "RD53A_GUI" / "Results"

SystemConfig.configure(
    ph2_acf_dir=PH2_ACF_DIR,
    root_path=RESULTS_DIR,
    xml_path=XML_PATH,
    txt_base_dir=TXT_BASE_DIR,
)

# Analizar el ROOT y obtener los píxeles detectados por NoiseAnalysis.
root_manager = RootManager(ROOT_PATH)
root_manager.load(ROOT_PATH)
noise_analysis = NoiseAnalysis(root_manager)
noisy_pixels = noise_analysis.noisy_pixels

# El XML determina el TXT asociado a cada hybrid/chip con píxeles ruidosos.
xml_manager = SystemConfig.create_xml_manager(read_only=True)
config_files = {}
for chip_key, pixels in noisy_pixels.items():
    if not pixels:
        continue
    config_file = xml_manager.get_chip_config_file(*chip_key)
    if not config_file:
        raise ValueError(f"No hay configFile para el chip {chip_key} en {XML_PATH}")

    source_path = TXT_BASE_DIR / config_file
    if not source_path.exists():
        run_prefix = ROOT_PATH.name.split("_Physics", 1)[0]
        prefixed_path = TXT_BASE_DIR / f"{run_prefix}_{config_file}"
        if prefixed_path.exists():
            config_file = prefixed_path.name
        else:
            raise FileNotFoundError(
                f"No existe el TXT del chip {chip_key}: {source_path}"
            )

    config_files[chip_key] = config_file

SystemConfig.set_chip_config_files(config_files)

output_paths = NoiseMaskCalibration(noisy_pixels).apply(
    output_suffix="_test",
    update_xml=False,
)

print(f"Pixeles detectados por NoiseAnalysis: {noisy_pixels}")
for chip_key, output_path in output_paths.items():
    print(f"Chip {chip_key}: {config_files[chip_key]}")
    print(f"Pixeles enmascarados: {noisy_pixels[chip_key]}")
    print(f"Mascara generada: {output_path}")