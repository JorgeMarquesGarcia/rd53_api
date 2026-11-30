"""
xml_manager_test.py
===================
Verifica que XmlManager aplica correctamente los parámetros de
AcquisitionMap y PhysicsMap sobre el XML real de un solo chip
(/app/CMSIT_RD53A_GUI.xml).

Ejecutar (sin pytest):
    python src/test/xml_manager_test.py
"""
from __future__ import annotations

import shutil
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from src.config.xml.xml_manager import XmlManager
from src.chip.register_map import FastCmdReg, ChipSettings, CalibrationSettings
from src.acquisition.maps.acquisition_map import AcquisitionMap
from src.acquisition.maps.physics_map import PhysicsMap

# --- Ajusta esta ruta si tu XML está en otro sitio ---
REFERENCE_XML = Path("/app/CMSIT_RD53A_GUI.xml")

# Único chip presente en este XML
HYBRID_ID = 0
RD53_ID = 0


# Copia de trabajo persistente — se sobreescribe en cada ejecución del test,
# así puedes abrirla con un editor y ver el resultado real de los cambios.
WORKING_COPY = Path("/app/CMSIT_RD53A_GUI_TEST.xml")


def _load_fresh(tmp_path: Path | None = None) -> XmlManager:
    """
    Copia REFERENCE_XML -> WORKING_COPY (sobreescribiendo) y devuelve un
    XmlManager cargado sobre esa copia. El fichero original nunca se toca.
    """
    shutil.copy(REFERENCE_XML, WORKING_COPY)
    xml = XmlManager(str(WORKING_COPY))
    xml.load()
    return xml


# ---------------------------------------------------------------------
# Lectura cruda del XML en disco (independiente de XmlManager)
# ---------------------------------------------------------------------

def _raw_register_text(xml_path: Path, reg: FastCmdReg) -> str | None:
    parts = str(reg).split(".")
    root = ET.parse(xml_path).getroot()
    ctrl = root.find(".//Register[@name='user']/Register[@name='ctrl_regs']")
    if ctrl is None:
        return None
    current = ctrl
    for p in parts[2:]:
        current = current.find(f"Register[@name='{p}']")
        if current is None:
            return None
    return (current.text or "").strip()


def _raw_register_has_value_attr(xml_path: Path, reg: FastCmdReg) -> bool:
    parts = str(reg).split(".")
    root = ET.parse(xml_path).getroot()
    ctrl = root.find(".//Register[@name='user']/Register[@name='ctrl_regs']")
    if ctrl is None:
        return False
    current = ctrl
    for p in parts[2:]:
        current = current.find(f"Register[@name='{p}']")
        if current is None:
            return False
    return "value" in current.attrib


def _raw_chip_setting(xml_path: Path, hybrid_id: int, rd53_id: int, name: str) -> str | None:
    root = ET.parse(xml_path).getroot()
    settings = root.find(f".//Hybrid[@Id='{hybrid_id}']/RD53A[@Id='{rd53_id}']/Settings")
    if settings is None:
        return None
    return settings.attrib.get(name)


def _raw_calibration_setting(xml_path: Path, name: str) -> str | None:
    root = ET.parse(xml_path).getroot()
    node = root.find(f"./Settings/Setting[@name='{name}']")
    if node is None:
        return None
    return (node.text or "").strip()


# ===========================================================================
# Réplica fiel de AcquisitionScan._apply_setting / _apply_map
# (mismo código que en acquisition_scan.py, para aplicar mapas reales
#  sin necesitar SystemConfig/Terminal montados)
# ===========================================================================

def apply_setting(xml: XmlManager, setting, value,
                   hybrid_id: int | None = None, rd53_id: int | None = None) -> None:
    """Copia exacta de AcquisitionScan._apply_setting."""
    if isinstance(setting, CalibrationSettings):
        xml.set_calibration_setting(setting, value)
    elif isinstance(setting, ChipSettings):
        if hybrid_id is None or rd53_id is None:
            raise ValueError("ChipSettings require hybrid_id and rd53_id")
        xml.set_chip_setting(hybrid_id, rd53_id, setting, value)
    elif isinstance(setting, FastCmdReg):
        xml.set_register_value(setting, value)
    else:
        raise ValueError(f"Unsupported setting type: {type(setting)}")


def apply_map(xml: XmlManager, settings: dict, chips: list[tuple[int, int]],
              hybrid_id: int | None = None, rd53_id: int | None = None) -> None:
    """Copia exacta de AcquisitionScan._apply_map."""
    for key, value in settings.items():
        try:
            if isinstance(key, CalibrationSettings):
                apply_setting(xml, key, value)
            elif isinstance(key, FastCmdReg):
                apply_setting(xml, key, value)
            elif isinstance(key, ChipSettings):
                if hybrid_id is not None and rd53_id is not None:
                    apply_setting(xml, key, value, hybrid_id, rd53_id)
                else:
                    for h, r in chips:
                        apply_setting(xml, key, value, h, r)
        except Exception as e:
            print(f"  [WARN] Failed to set '{key}' to '{value}': {e}")
            xml.logger.warning(f"Failed to set '{key}' to '{value}': {str(e)}")


def apply_map_with_print(xml: XmlManager, map_name: str, settings: dict,
                          chips: list[tuple[int, int]]) -> None:
    """
    Igual que apply_map, pero imprime ANTES/DESPUÉS de cada registro
    para inspección visual, sin cambiar la lógica de aplicación real.
    """
    print(f"\n--- Aplicando {map_name} ---")
    for key, value in settings.items():
        try:
            if isinstance(key, FastCmdReg):
                before = _raw_register_text(xml.get_path(), key)
                print(f"[{key}] ANTES -> '{before}'")
                apply_setting(xml, key, value)
                after = _raw_register_text(xml.get_path(), key)
                print(f"[{key}] DESPUÉS -> '{after}'")

            elif isinstance(key, CalibrationSettings):
                name = str(key)
                before = _raw_calibration_setting(xml.get_path(), name)
                print(f"[CalibrationSettings::{name}] ANTES -> '{before}'")
                apply_setting(xml, key, value)
                after = _raw_calibration_setting(xml.get_path(), name)
                print(f"[CalibrationSettings::{name}] DESPUÉS -> '{after}'")

            elif isinstance(key, ChipSettings):
                name = str(key)
                for h, r in chips:
                    before = _raw_chip_setting(xml.get_path(), h, r, name)
                    print(f"[ChipSettings H{h}/Chip{r}::{name}] ANTES -> '{before}'")
                for h, r in chips:
                    apply_setting(xml, key, value, h, r)
                for h, r in chips:
                    after = _raw_chip_setting(xml.get_path(), h, r, name)
                    print(f"[ChipSettings H{h}/Chip{r}::{name}] DESPUÉS -> '{after}'")
        except Exception as e:
            print(f"  [WARN] Failed to set '{key}' to '{value}': {e}")

def _show_register_change(xml: XmlManager, reg: FastCmdReg, new_value) -> None:
    path = xml.get_path()
    before = _raw_register_text(path, reg)
    has_attr_before = _raw_register_has_value_attr(path, reg)
    print(f"\n[{reg}]")
    print(f"  ANTES  -> text='{before}'  (atributo 'value' presente: {has_attr_before})")

    xml.set_register_value(reg, new_value)

    after = _raw_register_text(path, reg)
    has_attr_after = _raw_register_has_value_attr(path, reg)
    print(f"  DESPUÉS-> text='{after}'  (atributo 'value' presente: {has_attr_after})")


def _show_chip_setting_change(xml: XmlManager, hybrid_id: int, rd53_id: int,
                               setting: ChipSettings, new_value) -> None:
    path = xml.get_path()
    name = str(setting)
    before = _raw_chip_setting(path, hybrid_id, rd53_id, name)
    print(f"\n[ChipSettings H{hybrid_id}/Chip{rd53_id} :: {name}]")
    print(f"  ANTES  -> {before}")

    xml.set_chip_setting(hybrid_id, rd53_id, setting, new_value)

    after = _raw_chip_setting(path, hybrid_id, rd53_id, name)
    print(f"  DESPUÉS-> {after}")


def _show_calibration_setting_change(xml: XmlManager, setting: CalibrationSettings, new_value) -> None:
    path = xml.get_path()
    name = str(setting)
    before = _raw_calibration_setting(path, name)
    print(f"\n[CalibrationSettings :: {name}]")
    print(f"  ANTES  -> {before}")

    xml.set_calibration_setting(setting, new_value)

    after = _raw_calibration_setting(path, name)
    print(f"  DESPUÉS-> {after}")


# ===========================================================================
# Tests — FastCmdReg (AcquisitionMap + PhysicsMap)
# ===========================================================================

class TestFastCmdReg(unittest.TestCase):

    def setUp(self):
        self.xml = _load_fresh()

    def test_trigger_source(self):
        _show_register_change(self.xml, FastCmdReg.TRIGGER_SOURCE, 6)

    def test_hitor_enable(self):
        _show_register_change(self.xml, FastCmdReg.HITOR_ENABLE, 1)

    def test_num_triggers_zero_unlimited(self):
        """PhysicsMap por defecto: triggers=0 (sin límite)."""
        _show_register_change(self.xml, FastCmdReg.NUM_TRIGGERS, 0)

    def test_num_triggers_custom_value(self):
        _show_register_change(self.xml, FastCmdReg.NUM_TRIGGERS, 42)

    def test_get_register_value_roundtrip(self):
        self.xml.set_register_value(FastCmdReg.TRIGGER_SOURCE, 5)
        result = self.xml.get_register_value(FastCmdReg.TRIGGER_SOURCE)
        print(f"\n[get_register_value roundtrip] TRIGGER_SOURCE -> '{result}'")
        self.assertEqual(str(result).strip(), "5")


# ===========================================================================
# Tests — ChipSettings (Vthreshold_LIN, único chip)
# ===========================================================================

class TestChipSettings(unittest.TestCase):

    def setUp(self):
        self.xml = _load_fresh()

    def test_set_vthreshold_lin(self):
        _show_chip_setting_change(self.xml, HYBRID_ID, RD53_ID, ChipSettings.VTHRESHOLD_LIN, 370)

    def test_vthreshold_lin_roundtrip(self):
        self.xml.set_chip_setting(HYBRID_ID, RD53_ID, ChipSettings.VTHRESHOLD_LIN, 355)
        result = self.xml.get_chip_setting(HYBRID_ID, RD53_ID, ChipSettings.VTHRESHOLD_LIN)
        print(f"\n[get_chip_setting roundtrip] VTHRESHOLD_LIN -> '{result}'")
        self.assertEqual(str(result), "355")

    def test_vthreshold_lin_boundaries(self):
        _show_chip_setting_change(self.xml, HYBRID_ID, RD53_ID, ChipSettings.VTHRESHOLD_LIN, 0)
        _show_chip_setting_change(self.xml, HYBRID_ID, RD53_ID, ChipSettings.VTHRESHOLD_LIN, 1000)


# ===========================================================================
# Tests — CalibrationSettings (AcquisitionMap)
# ===========================================================================

class TestCalibrationSettings(unittest.TestCase):

    def setUp(self):
        self.xml = _load_fresh()

    def test_set_ntrig_x_event(self):
        _show_calibration_setting_change(self.xml, CalibrationSettings.N_TRIGGERS, 10)

    def test_set_nevents(self):
        _show_calibration_setting_change(self.xml, CalibrationSettings.N_EVENTS, 1000)


# ===========================================================================
# Test integral — simula PhysicsScan._setup_xml() completo
# ===========================================================================

class TestPhysicsScanSimulation(unittest.TestCase):
    """
    Reproduce el flujo real de AcquisitionScan._setup_xml():

        def _acq_setup_xml(self):
            acp_map = AcquisitionMap()
            self._apply_map(acp_map.to_dict())
            ...

        def _setup_xml(self):
            self._acq_setup_xml()
            self._apply_map(self.get_map().to_dict())   # get_map() -> PhysicsMap()
            self.xml.save()

    No se toca ningún registro a mano: se instancian los mapas reales
    y se aplican con la misma función _apply_map / _apply_setting.
    """

    def setUp(self):
        self.xml = _load_fresh()
        self.chips = [(HYBRID_ID, RD53_ID)]   # único chip del XML de referencia

    def test_apply_acquisition_then_physics_map(self):
        print("\n" + "=" * 70)
        print("SIMULACIÓN AcquisitionScan._setup_xml(): AcquisitionMap + PhysicsMap")
        print("=" * 70)

        # 1) AcquisitionMap — igual que _acq_setup_xml()
        acq_map = AcquisitionMap()
        apply_map_with_print(self.xml, "AcquisitionMap", acq_map.to_dict(), self.chips)

        # 2) PhysicsMap — igual que get_map().to_dict() en PhysicsScan
        physics_map = PhysicsMap()
        physics_map.triggers = 0          # valor por defecto
        physics_map.vthresh_lin = 365     # valor de prueba
        apply_map_with_print(self.xml, "PhysicsMap", physics_map.to_dict(), self.chips)

        self.xml.save()

        # --- Bloque final completo para revisión visual ---
        path = self.xml.get_path()
        print("\n--- fast_cmd_reg_2 y fast_cmd_reg_3 tras aplicar ambos mapas ---")
        root = ET.parse(path).getroot()
        ctrl = root.find(".//Register[@name='user']/Register[@name='ctrl_regs']")
        for idx in (2, 3):
            reg = ctrl.find(f"Register[@name='fast_cmd_reg_{idx}']")
            if reg is not None:
                print(ET.tostring(reg, encoding="unicode"))

        print("\n--- Settings del chip tras aplicar ambos mapas ---")
        settings = root.find(f".//Hybrid[@Id='{HYBRID_ID}']/RD53A[@Id='{RD53_ID}']/Settings")
        print(f"  Vthreshold_LIN = {settings.attrib.get('Vthreshold_LIN')}")
        print(f"  LATENCY_CONFIG = {settings.attrib.get('LATENCY_CONFIG', '(no presente con ese nombre)')}")

        print(f"\n>>> Fichero resultante para inspección manual: {path}")


if __name__ == "__main__":
    unittest.main(verbosity=2, buffer=False)