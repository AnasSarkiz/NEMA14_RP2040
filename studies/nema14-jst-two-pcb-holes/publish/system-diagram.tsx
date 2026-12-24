/**
 * System block diagram, shown in RunFrame's "System" tab of both builds.
 * enclosure/viewer/sheets.py copies the compiled page into index.circuit.json and links each block to its PCB parts.
 */
import { systemblock } from "tscircuit"

const POWER = "#c8322b"
const LOGIC = "#c26a00"
const V3V3 = "#1d7f45"
const SENSE = "#7b3fb0"

export const SystemDiagram = () => (
  <systemblock.page
    name="system"
    displayName="NEMA14 JST system block diagram"
    description="USB-C PD stepper controller: power, control and current-sense paths"
    direction="right"
  >
    <systemblock.group name="PORTS" displayName="Ports and pads">
      <systemblock.component name="PWR" displayName="POWER USB-C" description="USB-PD charger, 9 V at power-up" />
      <systemblock.component name="DATA" displayName="DATA USB-C" description="USB to computer, USBLC6-2 ESD protection" />
      <systemblock.component name="DEBUG" displayName="Debug pads" description="Bottom: 3V3, GND, SWDIO, SWCLK, RUN" />
      <systemblock.component name="BOOT" displayName="BOOT pads" description="Bottom: short BOOT to GND while plugging in DATA" />
    </systemblock.group>
    <systemblock.group name="POWER" displayName="Power">
      <systemblock.component name="PD" displayName="CH224A PD sink" description="Firmware picks 5, 9, 12, 15 or 20 V over I2C" />
      <systemblock.component name="VBUS" displayName="Motor supply" description="PD_VBUS, SMF22A clamp" />
      <systemblock.component name="BULK" displayName="Switched bulk capacitor" description="47 uF, joins through a P-FET at 9-20 V" />
      <systemblock.component name="OR" displayName="2 x B5819W" description="Logic from either USB-C" />
      <systemblock.component name="BUCK" displayName="AP63200 buck" description="3.3 V for all logic" />
    </systemblock.group>
    <systemblock.group name="CONTROL" displayName="Control">
      <systemblock.component name="MCU" displayName="RP2040" description="Microcontroller, 12 MHz crystal" />
      <systemblock.component name="FLASH" displayName="2 MB flash" description="BY25Q16ES, QSPI" />
    </systemblock.group>
    <systemblock.group name="MOTORDRIVE" displayName="Motor drive">
      <systemblock.component name="VREF" displayName="VREF divider" description="39k/10k: 0.67 V, fixed at 0.35 A per phase" />
      <systemblock.component name="DRIVER" displayName="A4988 driver" description="1/16 microsteps. I = VREF / (8 x 0.24 ohm)" />
      <systemblock.component name="SHUNTS" displayName="Sense resistors" description="0.24 ohm per phase, 1k + 10 nF to the ADC" />
      <systemblock.component name="JST" displayName="Motor connector" description="JST-SH 4-pin: A+, A-, B+, B-" />
    </systemblock.group>
    <systemblock.component name="STEPPER" displayName="NEMA14 stepper" description="14HM11-0404S: max 0.40 A per phase, 25 ohm" />
    <systemblock.group name="UI" displayName="Indicators and sensors">
      <systemblock.component name="LED" displayName="RGB status LED" description="GPIO25 / GPIO2 / GPIO11" />
      <systemblock.component name="PWRLED" displayName="Power LED" description="Red, on with 3.3 V" />
      <systemblock.component name="BUZZER" displayName="Buzzer" description="MLT-5020, PWM on GPIO16" />
      <systemblock.component name="NTC" displayName="Driver temperature" description="10k NTC on GPIO29" />
      <systemblock.component name="ENCODER" displayName="AS5600 encoder" description="Optional: not fitted" />
    </systemblock.group>

    <systemblock.connection from="PWR" to="VBUS" label="VBUS" kind="power" lineStyle="solid" color={POWER} />
    <systemblock.connection from="PWR" to="PD" label="CC1/CC2" direction="both" />
    <systemblock.connection from="PD" to="MCU" label="I2C, PD_GOOD" direction="both" />
    <systemblock.connection from="VBUS" to="BULK" kind="power" lineStyle="solid" color={POWER} />
    <systemblock.connection from="VBUS" to="DRIVER" label="motor supply" kind="power" lineStyle="solid" color={POWER} />
    <systemblock.connection from="VBUS" to="OR" kind="power" lineStyle="solid" color={LOGIC} />
    <systemblock.connection from="DATA" to="OR" label="5 V" kind="power" lineStyle="solid" color={LOGIC} />
    <systemblock.connection from="OR" to="BUCK" kind="power" lineStyle="solid" color={LOGIC} />
    <systemblock.connection from="BUCK" to="MCU" label="3.3 V" kind="power" lineStyle="solid" color={V3V3} />
    <systemblock.connection from="DATA" to="MCU" label="D+/D-, plugged-in" direction="both" />
    <systemblock.connection from="DEBUG" to="MCU" label="SWD, reset" direction="both" />
    <systemblock.connection from="BOOT" to="FLASH" label="chip select low" />
    <systemblock.connection from="MCU" to="FLASH" label="QSPI" direction="both" />
    <systemblock.connection from="BULK" to="MCU" label="voltage / 11" color={SENSE} />
    <systemblock.connection from="MCU" to="DRIVER" label="STEP, DIR, ENABLE, SLEEP" />
    <systemblock.connection from="VREF" to="DRIVER" label="current limit" />
    <systemblock.connection from="DRIVER" to="SHUNTS" label="SENSE1/2" color={SENSE} />
    <systemblock.connection from="SHUNTS" to="MCU" label="GPIO26/27" color={SENSE} />
    <systemblock.connection from="DRIVER" to="JST" label="phases A, B" kind="power" lineStyle="solid" color={POWER} />
    <systemblock.connection from="JST" to="STEPPER" kind="power" lineStyle="solid" color={POWER} />
    <systemblock.connection from="MCU" to="LED" />
    <systemblock.connection from="BUCK" to="PWRLED" kind="power" lineStyle="solid" color={V3V3} />
    <systemblock.connection from="MCU" to="BUZZER" label="PWM" />
    <systemblock.connection from="NTC" to="MCU" color={SENSE} />
    <systemblock.connection from="ENCODER" to="MCU" label="I2C" direction="both" lineStyle="dashed" />
  </systemblock.page>
)
