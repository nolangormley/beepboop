"""Write bom.csv (all parts) and fab/BOM_JLC.csv + fab/CPL_JLC.csv (JLC assembly, SMD only).
usage: python3 gen/bom.py <pos.csv from kicad-cli pcb export pos>"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
# JLC basic passives (value, package) -> LCSC, checked against JLC's parts library Dec 2026
BASIC = {('100n','0603'):'C14663',('1u','0603'):'C15849',('10u','0805'):'C15850',('22u','1206'):'C12891',('10u','1206'):'C13585',
 ('4.7u','0805'):'C1779',('47n','0603'):'C1622',('15p','0603'):'C1644',('2.2u','0603'):'C23630',('2.2n','0603'):'C1604',('1u','0805'):'C28323',
 ('100k','0603'):'C25803',('10k','0603'):'C25804',('5.1k','0603'):'C23186',('750','0603'):'C23241',('300','0603'):'C23025',('100','1206'):'C17901',
 ('2.2k','0603'):'C4190',('330','0603'):'C23138',('2k','0603'):'C22975',('0','0603'):'C21189',('47k','0603'):'C25819',('56k','0603'):'C23206',
 ('33k','0603'):'C4216',('1k','0603'):'C21190',('27','0603'):'C25190',('470','0603'):'C23179',('33','0603'):'C23140',('470k','0603'):'C23178',
 ('600R@100MHz','0603'):'C1015',('12MHz','3225'):'C9002',
 # 0402, around the RP2040 (JLC basic; re-check stock at upload)
 ('100n','0402'):'C1525',('1u','0402'):'C52923',('15p','0402'):'C1548',('1k','0402'):'C11702',('10k','0402'):'C25744'}
HAND = ('SW', 'EN', 'J1', 'J2', 'J5', 'J6', 'J7', 'J8', 'J10', 'J11', 'TP', 'MH', 'H')
def pkg(fp): return next((p for p in ('0402', '0603', '0805', '1206', '3225') if p in fp), '')
def lcsc(p): return p['lcsc'] or BASIC.get((p['value'], pkg(p['fp'])), '')
def hand(p): return p['ref'] != 'SW31' and (p['ref'].startswith(HAND) or not p['fp'] or p['fp'].startswith('Mechanical'))
parts = [p for p in design.parts if not p['ref'].startswith('#')]
def groups(ps):
    g = {}
    for p in ps: g.setdefault((p['value'], p['fp'], p['mpn'], lcsc(p), p['dnp']), []).append(p['ref'])
    return g
with open('bom.csv', 'w', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(['Refs', 'Value', 'Footprint', 'MPN', 'LCSC', 'Qty', 'DNP'])
    for (v, fp, mpn, lc, dnp), refs in groups(parts).items():
        w.writerow([','.join(refs), v, fp, mpn, lc, len(refs), 'DNP' if dnp else ''])
os.makedirs('fab', exist_ok=True)
smt = [p for p in parts if not p['dnp'] and not hand(p)]
with open('fab/BOM_JLC.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for (v, fp, mpn, lc, dnp), refs in groups(smt).items():
        w.writerow([mpn or v, ','.join(refs), fp.split(':')[-1], lc])
keep = {p['ref'] for p in smt}
with open('fab/CPL_JLC.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in csv.DictReader(open(sys.argv[1])):
        if r['Ref'] in keep:
            w.writerow([r['Ref'], r['PosX'] + 'mm', r['PosY'] + 'mm', 'Bottom' if r['Side'] == 'bottom' else 'Top', r['Rot']])
print(len(smt), 'SMT parts;', sum(1 for p in smt if not lcsc(p)), 'without LCSC:', [p['ref'] for p in smt if not lcsc(p)])
