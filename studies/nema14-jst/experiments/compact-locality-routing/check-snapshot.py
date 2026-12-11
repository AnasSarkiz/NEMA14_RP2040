"""Bind the fresh hosted board and copper check to the locally plotted release-review measurements."""
import hashlib
import json
import sys
from pathlib import Path

board, native, reviewed = map(Path, sys.argv[1:])
result, reference = [json.loads(f.read_text()) for f in (native, reviewed)]
assert hashlib.sha256(board.read_bytes()).hexdigest() == result["input_sha256"] == reference["board_sha256"]
assert result["geometric_clearance_pass"] and result["endpoint_coverage_pass"]
assert sorted(row["net"] for row in result["disconnected_nets"]) == reference["open_nets"]
print(f"Verified the plotted board fingerprint and {reference['connected_nets']} physically connected nets.")

# A net can remain open elsewhere while the local ESD bypass is correctly joined.
# Guard both capacitor terminals against silently becoming their own islands again.
islands = {row["net"]: row["islands"] for row in result["disconnected_nets"]}
for net, group in {
    "DATA_VBUS": {"C_ESD.pin1", "U_ESD.VBUS", "J_DATA.VBUS1", "J_DATA.VBUS2"},
    "GND": {"C_ESD.pin2", "U_ESD.GND", "J_DATA.GND1", "J_DATA.GND2", "J_DATA.EH3", "C_IO10.pin2", "U_MCU.TESTEN", "U_MCU.GND"},
}.items():
    if net in islands and not any(group <= set(pins) for pins in islands[net]):
        raise ValueError(f"The dedicated USB protection bypass has lost its {net} connection")

for net, required in (
    ("V3V3", {"L_BUCK.pin2", "D_BUZZER.cathode", "U_IA.VS"}),
    ("DATA_VBUS", {"J_DATA.VBUS1", "U_ESD.VBUS", "C_ESD.pin1", "D_DATA.anode", "R_USB_SENSE_H.pin1"}),
    ("GND", {"U_DRV.EP", "U_DRV.GND", "U_DRV.GND18", "U_DRV.ROSC", "C_DRV_LOGIC.pin2", "TP_GND.pin1", "C_BUCK_OUT2.pin2", "Q_BUZZER.pin3"}),
    ("V3V3", {"L_BUCK.pin2", "U_MCU.IOVDD33", "C_IO33.pin1", "U_DRV.RESET_N", "U_DRV.MS1", "U_DRV.MS2", "U_DRV.MS3", "TP_3V3.pin1", "BZ1.pin1", "C_BUZZER.pin1", "U_ENCODER.VDD3V3"}),
    ("V3V3", {"U_IB.REF1", "U_IB.VS"}),
):
    if net in islands and not any(required <= set(group) for group in islands[net]):
        raise ValueError(f"Lost reviewed {net} copper between {sorted(required)}")

# Preserve the measured main-rail, local USB supply and sensor ground joins.
for net, pins in [('V3V3', ['U_IB.VS', 'U_IB.REF1', 'L_BUCK.pin2']), ('V3V3', ['C_USB.pin1', 'U_MCU.USB_VDD']), ('GND', ['C_TEMP.pin2', 'U_MCU.GND', 'Q_BUZZER.pin3'])]:
    if net in islands and not any(set(pins) <= set(group) for group in islands[net]):
        raise ValueError(f"Lost local {net} connection for {pins}")

# Both bypass lands must stay joined to the main regulator-output island.
rail = {'U_IA.VS', 'C_IA.pin1', 'U_ENCODER.VDD3V3', 'L_BUCK.pin2', 'C_ENCODER_BULK.pin1'}
if "V3V3" in islands and not any(rail <= set(group) for group in islands["V3V3"]):
    raise ValueError("Lost a reviewed 3.3 V bypass connection")

# Both bypass lands must stay joined to the main regulator-output island.
rail = {'U_MCU.IOVDD42', 'U_MCU.ADC_AVDD', 'U_MCU.USB_VDD', 'C_USB.pin1', 'L_BUCK.pin2', 'U_MCU.IOVDD49', 'C_VREG_IN.pin1', 'U_MCU.VREG_IN', 'C_FLASH.pin1'}
if "V3V3" in islands and not any(rail <= set(group) for group in islands["V3V3"]):
    raise ValueError("Lost a reviewed 3.3 V bypass connection")

# Both the new regulator-input feed and the displaced LED connection must stay whole.
for net in ("LOGIC_IN", "PWR_LED_A"):
    if net in islands:
        raise ValueError(f"{net} lost its verified physical connection")

# Keep both separate phase A sense launches and the relocated indicator electrically intact.
for net, terminals in {
    "A_DRV_PLUS": {"R_SHUNT_A.pin1", "U_IA.IN_POS"},
    "A_PLUS": {"R_SHUNT_A.pin2", "U_IA.IN_NEG"},
}.items():
    if net in islands and not any(terminals <= set(group) for group in islands[net]):
        raise ValueError(f"Lost phase A sense pickup on {net}")
if "STATUS_B_C" in islands:
    raise ValueError("Lost the status indicator connection")

# The strap and both sensor-data branches must survive subsequent routing changes.
ground_pins = {"U_TEMP.ADD0", "U_TEMP.GND", "C_TEMP.pin2", "U_MCU.GND"}
if "GND" in islands and not any(ground_pins <= set(group) for group in islands["GND"]):
    raise ValueError("Lost the temperature sensor address strap")
if "TEMP_SDA" in islands:
    raise ValueError("Lost temperature sensor data continuity")

# Keep the complete motor sleep, enable and power-good joins.
for control_net in ("SLEEP", "ENABLE_N", "PD_GOOD"):
    if control_net in islands:
        raise ValueError(f"Lost reviewed {control_net} copper")

# The new inward regulator escape must reach the MCU supply pad and its bypass.
regulator = {"U_MCU.VREG_OUT", "U_MCU.DVDD50", "C_DV50.pin1"}
if "V1V1" in islands and not any(regulator <= set(group) for group in islands["V1V1"]):
    raise ValueError("The regulator output lost its DVDD50 supply or bypass connection")
