"""BEEPBOOP main board: single source of truth for schematic + PCB generation.

Coordinates for placement are CASE coordinates (mm): x from the case's left
outer face, y from the case's front outer face (same frame as
hardware/case/params.scad).  PCB coordinates are X = x, Y = 140 - y.
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
# AUDIO = '5102': PCM5102A DAC as I2S slave of the Pi (overlay hifiberry-dac), no line-in, no oscillators.
# AUDIO = '5122': PCM5122/5142 clock master + 2 oscillators + PCM1808 line-in (overlay hifiberry-dacplusadc).
AUDIO = os.environ.get('BEEPBOOP_AUDIO', '5102')

parts = []          # list of dicts
_refcount = {}

def ref(prefix):
    _refcount[prefix] = _refcount.get(prefix, 0) + 1
    return f"{prefix}{_refcount[prefix]}"

FP_R = 'Resistor_SMD:R_0603_1608Metric'
FP_C = 'Capacitor_SMD:C_0603_1608Metric'
FP_C08 = 'Capacitor_SMD:C_0805_2012Metric'
FP_C04 = 'Capacitor_SMD:C_0402_1005Metric'
FP_R04 = 'Resistor_SMD:R_0402_1005Metric'
FP_C12 = 'Capacitor_SMD:C_1206_3216Metric'
FP_R12 = 'Resistor_SMD:R_1206_3216Metric'

def part(prefix, sym, fp, value, pins, sheet, pos=None, rot=0, side='B', mpn='', lcsc='', dnp=False, note='', r=None):
    p = dict(ref=r or ref(prefix), sym=sym, fp=fp, value=value, pins=pins, sheet=sheet,
             pos=pos, rot=rot, side=side, mpn=mpn, lcsc=lcsc, dnp=dnp, note=note)
    parts.append(p)
    return p

def R(value, a, b, sheet, pos=None, rot=0, fp=FP_R, dnp=False, mpn='', note=''):
    return part('R', 'Device:R', fp, value, {'1': a, '2': b}, sheet, pos, rot, mpn=mpn, dnp=dnp, note=note)

def C(value, a, b, sheet, pos=None, rot=0, fp=None, dnp=False, note=''):
    if fp is None:
        fp = FP_C08 if value in ('10u', '22u', '4.7u') else FP_C
    return part('C', 'Device:C', fp, value, {'1': a, '2': b}, sheet, pos, rot, dnp=dnp, note=note)

# =====================================================================
# Sheet: pi  (40-pin header + connectors to off-board parts)
# =====================================================================
# Pi pin 1 sits at case (187.37, 120.54) when the Pi (any 40-pin model) is
# mounted face-up under the board with its USB/Ethernet end at the right
# wall and its header edge towards the back wall (case v3.13 placement).
PI_PIN1 = (187.37, 120.54)
PI_ORIGIN = (179.0, 69.31)          # Pi board corner (HDMI edge, SD end) in case coords
PI_HOLES = [(PI_ORIGIN[0] + hx, PI_ORIGIN[1] + hy) for hx, hy in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]]

pi_pins = {
    '1': '+3V3_PI', '2': '+5V', '3': 'I2C_SDA', '4': '+5V', '5': 'I2C_SCL', '6': 'GND',
    '7': 'PWR_SW_SENSE', '8': 'UART_PI_TX', '9': 'GND', '10': 'UART_PI_RX',
    '11': 'GPIO17', '12': 'I2S_BCK', '13': 'LCD_RST', '14': 'GND', '15': 'RP_SWCLK',
    '16': 'RP_SWDIO', '17': '+3V3_PI', '18': 'RP_RUN', '19': 'LCD_MOSI', '20': 'GND',
    '21': 'LCD_MISO', '22': 'LCD_DC', '23': 'LCD_SCK', '24': 'LCD_CS', '25': 'GND',
    '26': 'GPIO7', '27': None, '28': None, '29': 'PWR_HOLD', '30': 'GND',
    '31': 'GPIO6', '32': 'LCD_BL', '33': 'GPIO13', '34': 'GND', '35': 'I2S_LRCK',
    '36': 'CHG_INT', '37': 'AMP_EN', '38': 'I2S_ADC' if AUDIO != '5102' else 'GPIO20', '39': 'GND', '40': 'I2S_DAC',
}
part('J', 'Connector:Raspberry_Pi_2_3', 'Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical',
     'Pi 40-pin (socket, underside)', pi_pins, 'pi', pos='PI', side='B', r='J1',
     mpn='2x20 female 2.54 mm, 8.5 mm + 2x20 stacking riser',
     note='Pi hangs under the board; total Pi-top to board-bottom gap about 19.5 mm')

# display header: pin-for-pin with the common generic 2.2"/2.4" ILI9341 SPI module (red PCB, 1x9 header:
# VCC GND CS RESET DC SDI SCK LED SDO), so a straight 9-wire cable plugs in. VCC 3.3 V (the module's LDO
# passes it through). LED is switched by Q1/Q2 from GPIO12 PWM.
part('J', 'Connector_Generic:Conn_01x09', 'Connector_PinHeader_2.54mm:PinHeader_1x09_P2.54mm_Vertical',
     'DISPLAY', {'1': '+3V3', '2': 'GND', '3': 'LCD_CS', '4': 'LCD_RST', '5': 'LCD_DC', '6': 'LCD_MOSI',
                 '7': 'LCD_SCK', '8': 'LCD_LED', '9': 'LCD_MISO'},
     'pi', pos=(156.0, 125.5), rot=90, side='B', r='J2')
# backlight switch: GPIO12 PWM -> N-FET -> P-FET high side from 3V3
part('Q', 'Transistor_FET:AO3400A', 'Package_TO_SOT_SMD:SOT-23', 'AO3400A',
     {'1': 'LCD_BL', '2': 'GND', '3': 'BL_GATE'}, 'pi', pos=(125.0, 120.0), r='Q1', lcsc='C20917')
part('Q', 'Transistor_FET:AO3401A', 'Package_TO_SOT_SMD:SOT-23', 'AO3401A',
     {'1': 'BL_GATE', '2': '+3V3', '3': 'LCD_LED'}, 'pi', pos=(129.0, 120.0), r='Q2', lcsc='C15127')
R('100k', 'LCD_BL', 'GND', 'pi', pos=(125.0, 116.5), rot=90)
R('10k', 'BL_GATE', '+3V3', 'pi', pos=(129.0, 116.5), rot=90)

# spare Pi GPIO + RP2040 SWD on 2.54 mm pads (debug / expansion)
part('J', 'Connector_Generic:Conn_01x07', 'Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical',
     'PI_GPIO', {'1': '+3V3_PI', '2': 'GPIO7', '3': 'GPIO17', '4': 'GPIO6', '5': 'GPIO13', '6': 'GPIO20' if AUDIO == '5102' else 'GND', '7': 'GND'},
     'pi', pos=(250.0, 85.0), rot=0, side='B', r='J3', dnp=True)
part('J', 'Connector_Generic:Conn_01x03', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
     'RP_SWD', {'1': 'RP_SWCLK', '2': 'RP_SWDIO', '3': 'GND'}, 'pi', pos=(145.0, 56.0), rot=90, side='B', r='J4', dnp=True)

# off-board audio + speaker (JST-PH, wired to the panel jacks / speaker)
part('J', 'Connector_Generic:Conn_01x02', 'Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',
     'SPEAKER', {'1': 'SPK_P', '2': 'SPK_N'}, 'pi', pos=(108.5, 101.0), rot=90, side='B', r='J5')
part('J', 'Connector_Generic:Conn_01x03', 'Connector_JST:JST_PH_B3B-PH-K_1x03_P2.00mm_Vertical',
     'HEADPHONE', {'1': 'HP_L', '2': 'HP_R', '3': 'GND'}, 'pi', pos=(108.5, 89.0), rot=90, side='B', r='J6',
     note='PJ-324M: 1 tip, 2 ring, 3 sleeve. No headphone detect: the speaker is switched in software (pin 37)')
if AUDIO != '5102':
  part('J', 'Connector_Generic:Conn_01x03', 'Connector_JST:JST_PH_B3B-PH-K_1x03_P2.00mm_Vertical',
     'LINE_IN', {'1': 'LINE_L', '2': 'LINE_R', '3': 'GND'}, 'pi', pos=(108.5, 79.5), rot=90, side='B', r='J7')
part('J', 'Connector_Generic:Conn_01x05', 'Connector_JST:JST_PH_B5B-PH-K_1x05_P2.00mm_Vertical',
     'AUX', {'1': '+3V3', '2': 'AUX_ADC', '3': 'AUX_GP23', '4': 'AUX_GP24', '5': 'GND'},
     'pi', pos=(232.0, 92.0), rot=0, side='B', r='J8', note='pot / pedal into RP2040 GP29 (ADC3) + 2 spare GPIO')

# mounting: 4x M2.5 for the Pi (M-F standoffs, male end into panel inserts), 3x M2 board -> panel
for i, (hx, hy) in enumerate(PI_HOLES):
    part('H', 'Mechanical:MountingHole', 'MountingHole:MountingHole_2.7mm_M2.5', 'M2.5 Pi standoff', {}, 'pi',
         pos=(hx, hy), side='F', r=f'H{i+1}')
# Pi Zero 2 W/WH: same header position relative to the two holes on the header edge (58 mm apart), its
# other two holes are 23 mm from them instead of 49 mm. Two extra holes let a Zero hang from the same socket.
for i, (hx, hy) in enumerate([(PI_ORIGIN[0] + 3.5, PI_ORIGIN[1] + 29.5), (PI_ORIGIN[0] + 61.5, PI_ORIGIN[1] + 29.5)]):
    part('H', 'Mechanical:MountingHole', 'MountingHole:MountingHole_2.7mm_M2.5', 'M2.5 Pi Zero standoff', {}, 'pi',
         pos=(hx, hy), side='F', r=f'H{i+9}')
for i, (hx, hy) in enumerate([(112.0, 74.5), (112.0, 126.0), (176.0, 126.0), (176.0, 74.5)]):
    part('H', 'Mechanical:MountingHole', 'MountingHole:MountingHole_2.2mm_M2', 'M2 to panel boss', {}, 'pi',
         pos=(hx, hy), side='F', r=f'H{i+5}')

# =====================================================================
# Sheet: power
# =====================================================================
PX = 57.0   # power column: the free 18 mm band between the left key block and the piano keys
part('J', 'Connector:USB_C_Receptacle_USB2.0_16P', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
     'USB-C (charge + RP2040 USB)',
     {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND',
      'A4': 'USB_VBUS', 'A9': 'USB_VBUS', 'B4': 'USB_VBUS', 'B9': 'USB_VBUS',
      'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DN', 'B7': 'USB_DN',
      'A8': None, 'B8': None},
     'power', pos=(7.2, 54.5), rot=90, side='B', r='J9', mpn='HRO TYPE-C-31-M-12', lcsc='C165948',
     note='left wall; receptacle on the underside, mouth flush with the board edge')
R('5.1k', 'USB_CC1', 'GND', 'power', pos=(12.5, 49.5))
R('5.1k', 'USB_CC2', 'GND', 'power', pos=(12.5, 59.5))
part('U', 'Power_Protection:USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6',
     {'1': 'USB_DP', '6': 'USB_DP', '3': 'USB_DN', '4': 'USB_DN', '2': 'GND', '5': 'USB_VBUS'},
     'power', pos=(14.0, 54.5), rot=90, r='U1', lcsc='C7519')   # right behind the receptacle, in line with D+/D-

# --- 2S charger: BQ25887 (USB 5 V boost to 8.4 V, integrated cell balancing, I2C 0x6B) ---
chg = part('U', 'Battery_Management:BQ25887RGE', 'Package_DFN_QFN:Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm',
     'BQ25887', {'1': 'CHG_PG', '2': 'CHG_STAT', '3': 'GND', '4': 'I2C_SDA', '5': 'I2C_SCL', '6': 'CHG_INT',
                 '7': 'CHG_TS', '8': 'CHG_ILIM', '9': 'CHG_MID', '10': 'CHG_CBSET', '11': 'CHG_REGN',
                 '12': 'CHG_BTST', '13': 'VBAT', '14': 'VBAT', '15': 'CHG_SNS', '16': 'CHG_SNS',
                 '17': 'CHG_SW', '18': 'CHG_SW', '19': 'GND', '20': 'GND', '21': 'CHG_PMID', '22': 'CHG_PMID',
                 '23': 'USB_VBUS', '24': 'GND', '25': 'GND'},
     'power', pos=(PX, 58.0), r='U2', mpn='BQ25887RGER', lcsc='C2761614',
     note='CD=GND (enabled), PSEL=GND (adapter, ILIM pin caps input current). No power path: the system runs from VBAT.')
C('10u', 'USB_VBUS', 'GND', 'power', pos=(PX - 6, 64.0))
C('1u', 'USB_VBUS', 'GND', 'power', pos=(PX - 6, 61.5))
C('10u', 'CHG_PMID', 'GND', 'power', pos=(PX - 3, 64.0))
C('10u', 'CHG_PMID', 'GND', 'power', pos=(PX, 64.0))
part('L', 'Device:L', 'Inductor_SMD:L_Changjiang_FNR4020S', '1uH 4A', {'1': 'CHG_PMID', '2': 'CHG_SW'},
     'power', pos=(PX + 5.5, 64.5), mpn='FNR4020S1R0MT', lcsc='C167822')
# BTST (pin 12) and SW (17/18) meet at the same corner of the part, which on this bottom-side part is
# the board's left side: the boost cap sits right there.
C('47n', 'CHG_BTST', 'CHG_SW', 'power', pos=(PX - 4.0, 58.0), rot=90)
C('4.7u', 'CHG_REGN', 'GND', 'power', pos=(PX + 4.5, 55.5))
C('22u', 'CHG_SNS', 'GND', 'power', pos=(PX - 4.0, 54.0), fp=FP_C12)
C('22u', 'CHG_SNS', 'GND', 'power', pos=(PX - 4.0, 50.5), fp=FP_C12)
C('10u', 'VBAT', 'GND', 'power', pos=(PX + 4.5, 52.0), fp=FP_C12)
C('10u', 'VBAT', 'GND', 'power', pos=(PX + 4.5, 48.5), fp=FP_C12)
R('750', 'CHG_ILIM', 'GND', 'power', pos=(PX + 4.5, 59.5), note='ILIM: 1110/R = 1.48 A input')
# TS: fixed divider that looks like a 10k NTC at 25 C. Swap R-NTC for a 103AT NTC on the cells if wanted.
R('5.23k', 'CHG_REGN', 'CHG_TS', 'power', pos=(PX - 4.0, 47.0))
R('30.1k', 'CHG_TS', 'GND', 'power', pos=(PX - 1.0, 47.0))
R('10k', 'CHG_TS', 'GND', 'power', pos=(PX + 2.0, 45.5), note='NTC stand-in (10k = 25 C)')
R('300', 'BATT_MID', 'CHG_MID', 'power', pos=(PX + 1.0, 52.0))
R('100', 'BATT_MID', 'CHG_CBSET', 'power', pos=(PX + 1.0, 49.5), fp=FP_R12, note='balance current about 40 mA')
R('10k', 'CHG_INT', '+3V3_PI', 'power', pos=(PX - 6.5, 55.0))
R('10k', 'CHG_PG', '+3V3_PI', 'power', pos=(PX - 6.5, 52.5))
part('TP', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.0mm', 'PG', {'1': 'CHG_PG'}, 'power', pos=(PX - 6.5, 50.0))
part('D', 'Device:LED', 'LED_SMD:LED_0603_1608Metric', 'CHG (red)', {'1': 'CHG_STAT', '2': 'CHG_LED_A'},
     'power', pos=(PX - 6.5, 47.0), lcsc='C2286')
R('2.2k', 'CHG_LED_A', 'USB_VBUS', 'power', pos=(PX - 6.5, 44.5))

# --- battery input, fuse, 2S protection (HY2120-CB + 2x FS8205A in parallel) ---
part('J', 'Connector_Generic:Conn_01x03', 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', 'BATTERY 2S',
     {'1': 'BATT_N', '2': 'BATT_MID', '3': 'BATT_P'}, 'power', pos=(PX, 27.0), rot=0, side='B', r='J10',
     note='1 = B- (cell 1 neg), 2 = mid, 3 = B+ (cell 2 pos)')
part('F', 'Device:Fuse', 'Fuse:Fuse_1812_4532Metric', '3A PTC', {'1': 'BATT_P', '2': 'VBAT'}, 'power', pos=(PX, 32.5), mpn='1812L300/16GR (3 A hold, 5 A trip, 16 V)', lcsc='C18198349')
part('U', 'beepboop:HY2120', 'Package_TO_SOT_SMD:SOT-23-6', 'HY2120-CB',
     {'1': 'PROT_OD', '2': 'PROT_OC', '3': 'PROT_CS', '4': 'PROT_VC', '5': 'PROT_VDD', '6': 'BATT_N'},
     'power', pos=(PX, 34.0), r='U3', lcsc='C116509')
R('330', 'VBAT', 'PROT_VDD', 'power', pos=(PX - 5, 32.0))
C('100n', 'PROT_VDD', 'BATT_N', 'power', pos=(PX - 5, 34.5))
R('330', 'BATT_MID', 'PROT_VC', 'power', pos=(PX + 5, 32.0))
C('100n', 'PROT_VC', 'BATT_N', 'power', pos=(PX + 5, 34.5))
R('2k', 'PROT_CS', 'GND', 'power', pos=(PX + 5, 37.0))
for i in range(2):
    part('Q', 'beepboop:FS8205A', 'Package_SO:TSSOP-8_4.4x3mm_P0.65mm', 'FS8205A',
         {'1': 'PROT_D', '8': 'PROT_D', '2': 'BATT_N', '3': 'BATT_N', '4': 'PROT_OD', '5': 'PROT_OC', '6': 'GND', '7': 'GND'},
         'power', pos=(PX - 3.5 + 7 * i, 40.0), rot=90, r=f'Q{3+i}', lcsc='C5148694', note='two in parallel')

# --- soft power: latching LED pushbutton -> buck EN, Pi can hold power until halt ---
part('J', 'Connector_Generic:Conn_01x04', 'Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical', 'POWER SW',
     {'1': 'VBAT', '2': 'SW_OUT', '3': 'PWR_LED', '4': 'GND'}, 'power', pos=(PX, 19.0), rot=0, side='B', r='J11',
     note='12 mm latching pushbutton: C=1, NO=2, LED+=3, LED-=4')
R('0', '+5V', 'PWR_LED', 'power', pos=(PX + 6.0, 16.5), note='LED ring has its own resistor (3-6 V); fit 100-330R for a bare LED')
part('D', 'Diode:1N4148W', 'Diode_SMD:D_SOD-123', '1N4148W', {'1': 'EN_SW', '2': 'SW_OUT'}, 'power', pos=(PX - 6.0, 20.0), rot=90, lcsc='C81598')
# EN high is 1.6 V min and EN has ~245k inside to GND: 47k/100k keeps EN above 3 V down to a 6 V pack
R('47k', 'EN_SW', 'BUCK_EN', 'power', pos=(PX - 6.0, 24.5), rot=90)
part('D', 'Diode:1N4148W', 'Diode_SMD:D_SOD-123', '1N4148W', {'1': 'BUCK_EN', '2': 'PWR_HOLD'}, 'power', pos=(PX + 6.0, 24.5), rot=90, lcsc='C81598')
R('100k', 'BUCK_EN', 'GND', 'power', pos=(PX - 6.0, 28.5), rot=90)
R('100k', 'SW_OUT', 'PWR_SW_SENSE', 'power', pos=(PX + 6.0, 20.0), rot=90)
R('47k', 'PWR_SW_SENSE', 'GND', 'power', pos=(PX + 6.0, 28.5), rot=90)

# --- 5 V / 5 A buck: TPS565208 ---
BX, BY = 120.65, 33.0     # free spot where the piano has no black key between E and F
part('U', 'Regulator_Switching:TPS565208', 'Package_TO_SOT_SMD:SOT-23-6', 'TPS565208',
     {'1': 'GND', '2': 'BUCK_SW', '3': 'VBAT', '4': 'BUCK_FB', '5': 'BUCK_EN', '6': 'BUCK_BST'},
     'power', pos=(BX - 4.0, BY + 9.0), r='U4', mpn='TPS565208DDCR', lcsc='C2650336')
C('10u', 'VBAT', 'GND', 'power', pos=(BX - 8.0, BY + 12.0), fp=FP_C12)
C('10u', 'VBAT', 'GND', 'power', pos=(BX - 8.0, BY + 8.5), fp=FP_C12)
C('100n', 'VBAT', 'GND', 'power', pos=(BX - 8.0, BY + 5.5))
C('100n', 'BUCK_BST', 'BUCK_SW', 'power', pos=(BX - 4.0, BY + 13.0))
part('L', 'Device:L', 'Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm', '3.3uH 6A', {'1': 'BUCK_SW', '2': '+5V'},
     'power', pos=(BX + 3.5, BY + 9.0), mpn='Bourns SRP7028A-3R3M', lcsc='C913186')
R('56k', '+5V', 'BUCK_FB', 'power', pos=(BX - 4.0, BY + 4.0), note='Vout = 0.76*(1+56/10) = 5.02 V')
R('10k', 'BUCK_FB', 'GND', 'power', pos=(BX - 4.0, BY + 1.5))
for i in range(3):
    C('22u', '+5V', 'GND', 'power', pos=(BX + 8.5, BY + 4.0 + 3.5 * i), fp=FP_C12)

# --- 3.3 V rails ---
part('U', 'Regulator_Linear:AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5', 'AP2112K-3.3',
     {'1': '+5V', '2': 'GND', '3': '+5V', '4': None, '5': '+3V3'}, 'power', pos=(BX + 1.0, BY - 6.0), r='U5', lcsc='C51118',
     note='digital 3V3: RP2040, flash, oscillators, DAC/ADC digital, display logic + backlight')
C('1u', '+5V', 'GND', 'power', pos=(BX - 3.5, BY - 6.0))
C('10u', '+3V3', 'GND', 'power', pos=(BX + 5.5, BY - 6.0))
part('U', 'Regulator_Linear:AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5', 'AP2112K-3.3',
     {'1': '+5V', '2': 'GND', '3': '+5V', '4': None, '5': '+3V3A'}, 'power', pos=(172.0, 76.0), r='U6', lcsc='C51118',
     note='analog 3V3 for the DAC (AVDD, CPVDD)')
C('1u', '+5V', 'GND', 'power', pos=(168.0, 76.0))
C('10u', '+3V3A', 'GND', 'power', pos=(176.0, 76.0))
if AUDIO != '5102':    # 5 V analog supply for the PCM1808
    part('FB', 'Device:FerriteBead_Small', 'Inductor_SMD:L_0603_1608Metric', '600R@100MHz', {'1': '+5V', '2': '+5VA'},
         'power', pos=(170.0, 84.0))
    C('10u', '+5VA', 'GND', 'power', pos=(173.5, 84.0))

# battery voltage into RP2040 GP28/ADC2, same divider as the hand-wired unit (120k/33k, ratio 4.64,
# 8.4 V -> 1.81 V), taken after the power switch so it draws nothing when the unit is off.
R('120k', 'SW_OUT', 'ADC_VBAT', 'power', pos=(BX + 6.0, BY - 1.0))
R('33k', 'ADC_VBAT', 'GND', 'power', pos=(BX + 6.0, BY + 1.5))
C('100n', 'ADC_VBAT', 'GND', 'power', pos=(BX + 9.0, BY + 1.5))

# power LED on 5 V (bottom side, debug)
part('D', 'Device:LED', 'LED_SMD:LED_0603_1608Metric', 'PWR (white)', {'1': 'GND', '2': 'PWR5_LED_A'}, 'power', pos=(BX + 9.0, BY - 3.0), lcsc='C2290')
R('2.2k', '+5V', 'PWR5_LED_A', 'power', pos=(BX + 9.0, BY - 5.5))

# =====================================================================
# Sheet: mcu (RP2040 keyboard controller, runs the existing QMK firmware)
# =====================================================================
# passives around the 0.4 mm-pitch RP2040 are 0402, as in Raspberry Pi's reference layout, so its
# pins have room to escape
MX, MY = 209.0, 98.0    # open area above the Pi, right of the header's encoder; the old spot between
                        # the keys (196.85, 41.0) was too tight to route the RP2040's 56 pins out of
# In2 +3V3 island under this block (case coords, clockwise), see gen_pcb.py
V33_ISLAND = [(MX - 14.5, MY + 15.5), (MX + 12.0, MY + 15.5), (MX + 12.0, MY - 13.5), (MX - 14.5, MY - 13.5)]
rp = {'1': '+3V3', '10': '+3V3', '22': '+3V3', '33': '+3V3', '42': '+3V3', '49': '+3V3',
      '2': 'UART_PI_RX', '3': 'UART_PI_TX',          # GP0 = TX -> Pi RXD (pin 10); GP1 = RX <- Pi TXD (pin 8)
      '19': 'GND', '20': 'RP_XIN', '21': 'RP_XOUT', '23': '+1V1', '50': '+1V1',
      '24': 'RP_SWCLK', '25': 'RP_SWDIO', '26': 'RP_RUN',
      '37': 'RP_LED', '40': 'ADC_VBAT', '41': 'AUX_ADC', '35': 'AUX_GP23', '36': 'AUX_GP24',
      '43': '+3V3', '44': '+3V3', '45': '+1V1', '46': 'RP_USB_DN', '47': 'RP_USB_DP', '48': '+3V3',
      '51': 'QSPI_SD3', '52': 'QSPI_SCLK', '53': 'QSPI_SD0', '54': 'QSPI_SD2', '55': 'QSPI_SD1', '56': 'QSPI_SS',
      '57': 'GND'}
gp_pin = {0: '2', 1: '3', 2: '4', 3: '5', 4: '6', 5: '7', 6: '8', 7: '9', 8: '11', 9: '12', 10: '13', 11: '14',
          12: '15', 13: '16', 14: '17', 15: '18', 16: '27', 17: '28', 18: '29', 19: '30', 20: '31', 21: '32',
          22: '34', 23: '35', 24: '36', 25: '37', 26: '38', 27: '39', 28: '40', 29: '41'}
for i in range(5):
    rp[gp_pin[2 + i]] = f'ROW{i}'
for i in range(6):
    rp[gp_pin[12 - i]] = f'COL{i}'     # C0 on GP12 ... C5 on GP7, as the firmware (keyboard.json) has it
# A, B, SW: identical to the hand-wired Pico build, so the same QMK .uf2 runs on this board
ENC_PINS = [(13, 14, 15), (16, 17, 18), (19, 20, 21), (22, 26, 27)]
for e, (a, b, s) in enumerate(ENC_PINS):
    rp[gp_pin[a]] = f'ENC{e+1}_A'; rp[gp_pin[b]] = f'ENC{e+1}_B'; rp[gp_pin[s]] = f'ENC{e+1}_SW'
part('U', 'MCU_RaspberryPi:RP2040', 'Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm', 'RP2040', rp, 'mcu',
     pos=(MX, MY), rot=0, r='U7', lcsc='C2040')
part('U', 'Memory_Flash:W25Q16JVSS', 'Package_SO:SOIC-8_5.3x5.3mm_P1.27mm', 'W25Q16JVSSIQ',
     {'1': 'QSPI_SS', '2': 'QSPI_SD1', '3': 'QSPI_SD2', '4': 'GND', '5': 'QSPI_SD0', '6': 'QSPI_SCLK', '7': 'QSPI_SD3', '8': '+3V3'},
     'mcu', pos=(MX + 4.5, MY + 11.5), rot=90, r='U8', mpn='W25Q16JVSSIQ', lcsc='C131025')   # next to QSPI pins 51-56 (which face +x once U7 is on the underside)
C('100n', '+3V3', 'GND', 'mcu', pos=(MX + 9.5, MY + 11.5), fp=FP_C04)
part('Y', 'Device:Crystal_GND24', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm', '12MHz',
     {'1': 'RP_XIN', '3': 'RP_XTAL', '2': 'GND', '4': 'GND'}, 'mcu', pos=(MX + 7.5, MY - 5.0), r='Y1', mpn='ABM8-272-T3 (or eq.)')
R('1k', 'RP_XOUT', 'RP_XTAL', 'mcu', pos=(MX + 4.5, MY - 7.5), fp=FP_R04)
C('15p', 'RP_XIN', 'GND', 'mcu', pos=(MX + 10.5, MY - 7.5), fp=FP_C04)
C('15p', 'RP_XTAL', 'GND', 'mcu', pos=(MX + 10.5, MY - 2.5), fp=FP_C04)
# IOVDD 100n caps.  Keep them off the pin rows' fronts (the GPIO escapes need those lanes): the one for
# pins 1 / 10 is not on the right side at all (every spot there is in some GPIO's way, and the placer
# nudges it back into the pin row): it sits out on the island, and C31 at the corner covers pin 1;
# the one for pin 22 sits below the RUN parts, not under the SWD pins.  The +3V3 island under them
# keeps the path short.
for i, (dx, dy, rot) in enumerate([(-5.0, -5.5, 0), (-2.0, -10.5, 0), (-11.0, -12.0, 0), (5.5, 4.5, 0), (-0.5, 5.5, 0), (-3.0, 5.5, 0)]):
    C('100n', '+3V3', 'GND', 'mcu', pos=(MX + dx, MY + dy), rot=rot, fp=FP_C04)
C('1u', '+3V3', 'GND', 'mcu', pos=(MX - 5.5, MY + 5.5), fp=FP_C04)        # VREG_VIN
# VREG_VOUT / DVDD 1u at the chip's corner by DVDD (pin 23): in front of a pin row it blocks the key-column escapes
C('1u', '+1V1', 'GND', 'mcu', pos=(MX + 4.0, MY - 4.3), fp=FP_C04)
C('100n', '+1V1', 'GND', 'mcu', pos=(MX + 5.5, MY + 7.0), fp=FP_C04)
R('10k', 'RP_RUN', '+3V3', 'mcu', pos=(MX - 5.0, MY - 8.5), fp=FP_R04)   # RUN is on the bottom pin row
C('100n', 'RP_RUN', 'GND', 'mcu', pos=(MX - 2.0, MY - 8.5), fp=FP_C04)
R('10k', 'QSPI_SS', '+3V3', 'mcu', pos=(MX + 9.5, MY + 14.5), dnp=True)   # by flash pin 1
R('1k', 'QSPI_SS', 'BOOTSEL', 'mcu', pos=(MX + 12.5, MY + 11.5))
part('SW', 'Switch:SW_Push', 'Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2', 'BOOTSEL', {'1': 'BOOTSEL', '2': 'GND'},
     'mcu', pos=(MX + 14.0, MY + 16.0), r='SW31', mpn='KMR221GLFS', lcsc='C72443')
R('27', 'RP_USB_DP', 'USB_DP', 'mcu', pos=(MX - 5.0, MY + 8.0))   # USB pins 46/47 are on the top row
R('27', 'RP_USB_DN', 'USB_DN', 'mcu', pos=(MX - 2.0, MY + 8.0))
part('D', 'Device:LED', 'LED_SMD:LED_0603_1608Metric', 'RP (red)', {'1': 'GND', '2': 'RP_LED_A'}, 'mcu', pos=(MX + 8.0, MY + 8.0), lcsc='C2286')
R('1k', 'RP_LED', 'RP_LED_A', 'mcu', pos=(MX + 8.0, MY + 5.5), fp=FP_R04)

# =====================================================================
# Sheet: keys (30 MX switches + diodes, 4 EC11 encoders)
# =====================================================================
_mcsv = [os.path.join(HERE, 'matrix.csv'), os.path.join(HERE, '..', '..', 'wiring', 'matrix.csv')]
keys = list(csv.DictReader(open([m for m in _mcsv if os.path.exists(m)][0])))
for k in keys:
    x, y = float(k['x_mm_from_case_left']), float(k['y_mm_from_case_front'])
    rr, cc = int(k['row']), int(k['col'])
    name = k['key']
    sw = part('SW', 'Switch:SW_Push', 'Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB', name,
              {'1': f'ROW{rr}', '2': f'KD_{name}'}, 'keys', pos=('MX', x, y), side='F')
    sw['key'] = name
    part('D', 'Diode:1N4148W', 'Diode_SMD:D_SOD-123', '1N4148W', {'2': f'KD_{name}', '1': f'COL{cc}'},
         'keys', pos=('KD', x, y), side='B', lcsc='C81598')

ENC_X = [120.85, 142.44, 164.03, 185.62]
ENC_Y = 99.058
for e, ex in enumerate(ENC_X):
    part('EN', 'Device:RotaryEncoder_Switch_MP', 'Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm',
         f'EC11 #{e+1}', {'A': f'ENC{e+1}_A', 'B': f'ENC{e+1}_B', 'C': 'GND', 'S1': f'ENC{e+1}_SW', 'S2': 'GND', 'MP': 'GND'},
         'keys', pos=('ENC', ex, ENC_Y), side='B', r=f'EN{e+1}',
         mpn='EC11E with switch, 25 mm D shaft (body under the board, shaft up through a 7.5 mm hole)')
    # encoder RC filter caps (QMK uses internal pull-ups), optional
    C('10n', f'ENC{e+1}_A', 'GND', 'keys', pos=(ex - 4.0, ENC_Y - 9.0), dnp=True)
    C('10n', f'ENC{e+1}_B', 'GND', 'keys', pos=(ex - 1.0, ENC_Y - 9.0), dnp=True)

# =====================================================================
# Sheet: audio (PCM5122 DAC as I2S clock master, PCM1808 line-in ADC, MAX98357A speaker amp)
# Mirrors the HiFiBerry DAC+ADC Pro arrangement so the stock "hifiberry-dacplusadc"
# style overlays apply; plain "hifiberry-dacplus" works for DAC only.
# =====================================================================
AX, AY = 134.0, 82.0
if AUDIO == '5102':
    part('U', 'Audio:PCM5102A', 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm', 'PCM5102A',
         {'1': '+3V3A', '2': 'DAC_CAPP', '3': 'GND', '4': 'DAC_CAPM', '5': 'DAC_VNEG', '6': 'DAC_OUTL', '7': 'DAC_OUTR',
          '8': '+3V3A', '9': 'GND', '10': 'GND', '11': 'GND', '12': 'GND', '13': 'I2S_BCK', '14': 'I2S_DAC',
          '15': 'I2S_LRCK', '16': 'GND', '17': 'DAC_XSMT', '18': 'DAC_LDOO', '19': 'GND', '20': '+3V3'},
         'audio', pos=(AX, AY), rot=90, r='U9', mpn='PCM5102APWR', lcsc='C107671',
         note='SCK=GND: internal PLL clocks from BCK. DEMP=FLT=FMT=GND: no de-emphasis, normal filter, I2S')
    C('2.2u', 'DAC_CAPP', 'DAC_CAPM', 'audio', pos=(AX - 6.0, AY + 4.0))
    C('2.2u', 'DAC_VNEG', 'GND', 'audio', pos=(AX - 3.0, AY + 4.0))
    C('10u', '+3V3A', 'GND', 'audio', pos=(AX + 0.0, AY + 4.5))
    C('100n', '+3V3A', 'GND', 'audio', pos=(AX + 3.0, AY + 4.5))
    C('100n', '+3V3A', 'GND', 'audio', pos=(AX - 9.0, AY + 4.0))     # CPVDD
    C('1u', 'DAC_LDOO', 'GND', 'audio', pos=(AX + 6.0, AY - 4.5))
    C('100n', '+3V3', 'GND', 'audio', pos=(AX + 9.0, AY - 4.5))       # DVDD
    R('10k', 'DAC_XSMT', '+3V3', 'audio', pos=(AX - 9.0, AY - 4.5), note='soft-mute released (high)')
else:
    part('U', 'Audio:PCM5122PW', 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm', 'PCM5142PW',
         {'1': '+3V3A', '2': 'DAC_CAPP', '3': 'GND', '4': 'DAC_CAPM', '5': 'DAC_VNEG', '6': 'DAC_OUTL', '7': 'DAC_OUTR',
          '8': '+3V3A', '9': 'GND', '10': 'DAC_VCOM', '11': 'I2C_SDA', '12': 'I2C_SCL', '13': None, '14': None,
          '15': 'OSC44_EN', '16': 'DAC_ADR2', '17': 'DAC_MODE1', '18': 'DAC_MODE2', '19': 'OSC48_EN', '20': 'MCLK',
          '21': 'I2S_BCK', '22': 'I2S_DAC', '23': 'I2S_LRCK', '24': 'DAC_ADR1', '25': 'DAC_XSMT', '26': 'DAC_LDOO',
          '27': 'GND', '28': '+3V3'},
         'audio', pos=(AX, AY), rot=90, r='U9', mpn='PCM5142PWR', lcsc='C180370', note='Pin- and register-compatible PCM5122 (in stock at JLC). '+'I2C address 0x4D (ADR1=1, ADR2=0), master mode')
    C('2.2u', 'DAC_CAPP', 'DAC_CAPM', 'audio', pos=(AX - 6.0, AY + 4.0))
    C('2.2u', 'DAC_VNEG', 'GND', 'audio', pos=(AX - 3.0, AY + 4.0))
    C('10u', '+3V3A', 'GND', 'audio', pos=(AX + 0.0, AY + 4.5))
    C('100n', '+3V3A', 'GND', 'audio', pos=(AX + 3.0, AY + 4.5))
    C('100n', '+3V3A', 'GND', 'audio', pos=(AX - 9.0, AY + 4.0))     # CPVDD
    C('1u', 'DAC_VCOM', 'GND', 'audio', pos=(AX + 6.0, AY + 4.5))
    C('1u', 'DAC_LDOO', 'GND', 'audio', pos=(AX + 6.0, AY - 4.5))
    C('100n', '+3V3', 'GND', 'audio', pos=(AX + 9.0, AY - 4.5))       # DVDD
    R('10k', 'DAC_ADR1', '+3V3', 'audio', pos=(AX + 3.0, AY - 4.5))
    R('10k', 'DAC_ADR2', 'GND', 'audio', pos=(AX + 0.0, AY - 4.5))
    # control-mode straps (datasheet: MODE1 low + MODE2 high = I2C; both low = hardware mode; MODE1 high = SPI)
    R('10k', 'DAC_MODE1', 'GND', 'audio', pos=(AX - 3.0, AY - 4.5), note='MODE1 low: I2C/hardware')
    R('10k', 'DAC_MODE2', '+3V3', 'audio', pos=(AX - 6.0, AY - 4.5), note='MODE2 high: I2C mode')
    R('10k', 'DAC_XSMT', '+3V3', 'audio', pos=(AX - 9.0, AY - 4.5))
    # master clocks: 22.5792 MHz (44.1k family, PCM5122 GPIO3) / 24.576 MHz (48k family, GPIO6), tri-state outputs tied
    for i, (f, en, xl) in enumerate([('22.5792MHz', 'OSC44_EN', 'C2901572'), ('24.576MHz', 'OSC48_EN', 'C2901574')]):
        ox = AX + 12.0
        oy = AY - 4.0 + 7.0 * i
        part('X', 'Oscillator:ASE-xxxMHz', 'Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm', f,
             {'1': en, '2': 'GND', '3': f'OSC{i+1}_OUT', '4': '+3V3'}, 'audio', pos=(ox, oy), r=f'X{i+1}',
             mpn=f'SX3M{f[:-3]}M20F30TNN (3225 CMOS, OE)', lcsc=xl)
        C('100n', '+3V3', 'GND', 'audio', pos=(ox + 4.0, oy))
        R('33', f'OSC{i+1}_OUT', 'MCLK', 'audio', pos=(ox, oy + 3.0))
        R('100k', en, 'GND', 'audio', pos=(ox - 4.0, oy))
    # PCM1808 line-in ADC, slave (MD0=MD1=0), I2S (FMT=0), 512 fs from the same oscillators
    ADX, ADY = 160.0, 80.0
    part('U', 'beepboop:PCM1808', 'Package_SO:TSSOP-14_4.4x5mm_P0.65mm', 'PCM1808PW',
         {'1': 'ADC_VREF', '2': 'GND', '3': '+5VA', '4': '+3V3', '5': 'GND', '6': 'MCLK', '7': 'I2S_LRCK', '8': 'I2S_BCK',
          '9': 'ADC_DOUT', '10': 'GND', '11': 'GND', '12': 'GND', '13': 'ADC_VINL', '14': 'ADC_VINR'},
         'audio', pos=(ADX, ADY), rot=90, r='U10', mpn='PCM1808PWR', lcsc='C55513')
    C('10u', 'ADC_VREF', 'GND', 'audio', pos=(ADX - 5.0, ADY - 4.0))
    C('100n', 'ADC_VREF', 'GND', 'audio', pos=(ADX - 2.0, ADY - 4.0))
    C('10u', '+5VA', 'GND', 'audio', pos=(ADX + 1.0, ADY - 4.0))
    C('100n', '+5VA', 'GND', 'audio', pos=(ADX + 4.0, ADY - 4.0))
    C('100n', '+3V3', 'GND', 'audio', pos=(ADX + 7.0, ADY - 4.0))
    C('10u', '+3V3', 'GND', 'audio', pos=(ADX + 10.0, ADY - 4.0))
    R('33', 'ADC_DOUT', 'I2S_ADC', 'audio', pos=(ADX + 7.0, ADY + 4.0))
    for ch, side in (('L', 0), ('R', 1)):
        bx = ADX - 5.0 + 6.0 * side
        R('100k', f'LINE_{ch}', 'GND', 'audio', pos=(bx, ADY + 4.0))
        R('1k', f'LINE_{ch}', f'LINE_{ch}_S', 'audio', pos=(bx, ADY + 6.5), note='raise to about 10k (with the shunt) to take 2 Vrms sources')
        R('47k', f'LINE_{ch}_S', 'GND', 'audio', pos=(bx + 3.0, ADY + 6.5), dnp=True)
        C('1u', f'LINE_{ch}_S', f'ADC_VIN{ch}', 'audio', pos=(bx, ADY + 9.0), fp=FP_C08)
# output RC filter (same as JustBoom / HiFiBerry), then a headphone amp: the PCM5122 line driver
# is specified for loads of 1 kohm and up, so it can't drive 16-32 ohm headphones on its own.
R('470', 'DAC_OUTL', 'DAC_FL', 'audio', pos=(AX - 6.0, AY + 7.5))
R('470', 'DAC_OUTR', 'DAC_FR', 'audio', pos=(AX - 3.0, AY + 7.5))
C('2.2n', 'DAC_FL', 'GND', 'audio', pos=(AX - 6.0, AY + 10.0))
C('2.2n', 'DAC_FR', 'GND', 'audio', pos=(AX - 3.0, AY + 10.0))
# TPA6132A2: DirectPath (ground-referenced) stereo headphone amp, single-ended inputs, -6 dB
# (G0 = G1 = low) so the 2.1 Vrms DAC full scale stays inside its 3.3 V output swing. Always on.
HX, HY = 116.0, 90.0
part('U', 'Amplifier_Audio:TPA6132A2RTE', 'Package_DFN_QFN:WQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm',
     'TPA6132A2', {'1': 'HPA_INLN', '2': 'HPA_INLP', '3': 'HPA_INRP', '4': 'HPA_INRN', '5': 'HP_R', '6': 'GND', '7': 'GND',
                   '8': 'HPA_VSS', '9': 'HPA_CPN', '10': 'GND', '11': 'HPA_CPP', '12': 'HPA_VDD', '13': '+3V3A',
                   '14': '+3V3A', '15': 'GND', '16': 'HP_L', '17': 'GND'},
     'audio', pos=(HX, HY), r='U10' if AUDIO == '5102' else 'U12', mpn='TPA6132A2RTER', lcsc='C69901',
     note='EP to GND (datasheet: GND or floating, never a supply); SGND (15) is the jack ground reference, tied to GND')
C('1u', 'DAC_FL', 'HPA_INLP', 'audio', pos=(HX - 4.0, HY - 3.0))
C('1u', 'GND', 'HPA_INLN', 'audio', pos=(HX - 4.0, HY - 0.5))
C('1u', 'DAC_FR', 'HPA_INRP', 'audio', pos=(HX - 4.0, HY + 2.0))
C('1u', 'GND', 'HPA_INRN', 'audio', pos=(HX - 4.0, HY + 4.5))
C('1u', 'HPA_CPP', 'HPA_CPN', 'audio', pos=(HX + 4.0, HY - 3.0))
C('2.2u', 'HPA_VSS', 'GND', 'audio', pos=(HX + 4.0, HY - 0.5))
C('2.2u', 'HPA_VDD', 'GND', 'audio', pos=(HX + 4.0, HY + 2.0))
C('2.2u', '+3V3A', 'GND', 'audio', pos=(HX + 4.0, HY + 4.5))
# MAX98357A speaker amp on the same I2S bus, mono (L+R)/2, 9 dB
SPX, SPY = 120.0, 112.5
part('U', 'Audio:MAX98357A', 'Package_DFN_QFN:TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm', 'MAX98357A',
     {'1': 'I2S_DAC', '2': None, '3': 'GND', '4': 'AMP_SD', '5': None, '6': None, '7': '+5V', '8': '+5V',
      '9': 'SPK_P', '10': 'SPK_N', '11': 'GND', '12': None, '13': None, '14': 'I2S_LRCK', '15': 'GND', '16': 'I2S_BCK', '17': 'GND'},
     'audio', pos=(SPX, SPY), r='U11', mpn='MAX98357AETE+T', lcsc='C910544')
C('10u', '+5V', 'GND', 'audio', pos=(SPX - 4.5, SPY - 3.0))
C('100n', '+5V', 'GND', 'audio', pos=(SPX - 4.5, SPY))
# speaker on/off from Pi pin 37 (GPIO26), the MASTER-screen toggle in OTTO. GPIO high: 0.58 V on SD_MODE
# with the internal ~100k pull-down = on, (L+R)/2 mono. GPIO low or floating (boot) = shutdown.
R('470k', 'AMP_EN', 'AMP_SD', 'audio', pos=(SPX + 4.5, SPY - 3.0), note='with the internal 100k: 0.58 V on SD_MODE = (L+R)/2')

# power flags (ERC): nets fed through an inductor / ferrite / connector
for i, n in enumerate(['+5V', '+3V3_PI', 'GND', 'USB_VBUS', 'PROT_VDD', 'BATT_N', 'HPA_VDD', 'HPA_VSS'] + (['+5VA'] if AUDIO != '5102' else [])):
    part('#FLG', 'power:PWR_FLAG', '', 'PWR_FLAG', {'1': n}, 'power', r=f'#FLG{i+1:02d}')

# ---------------------------------------------------------------------
# fill in references for passives created with auto refs and sanity-check
nets = {}
for p in parts:
    for pin, n in p['pins'].items():
        if n:
            nets.setdefault(n, []).append((p['ref'], pin))
if __name__ == '__main__':
    refs = [p['ref'] for p in parts]
    dup = {r for r in refs if refs.count(r) > 1}
    assert not dup, dup
    single = {n: v for n, v in nets.items() if len(v) < 2}
    print(len(parts), 'parts,', len(nets), 'nets')
    print('single-pin nets:', single)
