# NEMA14 JST routing trials

These two route deltas replay independently against the 264-via conditional-fill control at commit `3f1fd520`. Neither is enabled by the board entry point. Both preserve the control’s named terminal joins and leave six incomplete nets.

| Generation | Connected nets | Changed terminal groups | KiCad unconnected items after refill | Native shorts / clearance findings | Plotted shorts / clearance findings | Through vias |
| --- | ---: | --- | ---: | --- | --- | ---: |
| Control | 64/70 | USB_DP has 3, V3V3 has 5 | 10 | 0 / 0 | 0 / 0 | 264 |
| USB D+ trial | 64/70 | USB_DP has 2 | 9 | 0 / 0 | 0 / 0 | 264 |
| Driver bypass trial | 64/70 | V3V3 has 4 | 9 | 0 / 0 | 0 / 0 | 265 |

The 1.27 mm D+ trace joins U_ESD.DP2 to R_DP.pin2 on top. The corresponding D− escape and the complete pair still need routing and a stack-specific impedance check.

The supply trial moves C_DRV_LOGIC by 0.62 mm and R_VM_H by 0.85 mm. One 0.45/0.30 mm through via at (−3.65, −14.75) mm powers C_DRV_LOGIC. Three loads still lack 3.3 V at U_MCU.IOVDD1, U_MCU.IOVDD10 and C_IO1.pin1. All 59 electrical placement targets pass. The plotted drills measure 0.30 mm and have lands of at least 0.45 mm on all four layers. Six top bores intersect mask openings. The native builder repeats the control’s two bounding-box warnings at R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The supply trial still needs a new fitted-body and case sweep before any adoption.

**The supply trial fails the ground-return check.** Three of 55 ground barrels near the motor driver lose their first-inner connection to the other 52. At a 0.60 mm test width, the first-inner plane retains 705 of 946 previously joined barrel pairs. Adding top copper brings that to 781 of 946. At 1.00 mm both measurements retain 303 of 329. The USB D+ trial preserves all original pairs at all six widths. This test measures the geometry of return corridors. The driver’s thermal performance and the shunt measurement still require separate qualification.

## Replay and measure

Run from `studies/nema14-jst` with the project Bun dependencies, Python, Shapely 2.1.2 and Gerber inspection dependencies installed. Use new output paths. The replay checks the control copper hash and the complete native output hash against the recorded trial. Each trial starts from the same control.

```sh
study=experiments/compact-routing-checkpoint
bun "$study/build.ts" /tmp/n14-control.circuit.json --conditional-fill
python "$study/trials/replay.py" usb-dp /tmp/n14-dp.circuit.json
python "$study/trials/replay.py" driver-bypass /tmp/n14-bypass.circuit.json

for design in control dp bypass; do
  board="/tmp/n14-$design.circuit.json"
  python scripts/inspect-copper.py "$board" "/tmp/n14-$design-native.json" \
    --development-clearance --preserve-joins "$study/conditional-groups.json"
  python mechanical/compact/check-cam-export.py "/tmp/n14-$design-cam" \
    --board "$board" --measure-single-sided-power --report-only \
    --preserve-joins "$study/conditional-groups.json"
done

python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-dp.circuit.json /tmp/n14-dp-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-bypass.circuit.json /tmp/n14-bypass-cam
```

The first comparison exits successfully. The second exits with a failure and prints the lost return pairs. CAM report mode writes the measurements even when electrical release is blocked. The six open nets are DIR, QSPI_SD0, USB_DM, USB_DP, V3V3 and VREF. No production files are issued by this trial.
