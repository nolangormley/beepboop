# writes beepboop.kicad_sym with the three parts KiCad's library lacks
def pin(num, name, typ, x, y, ang, length=2.54):
    return f'''      (pin {typ} line (at {x} {y} {ang}) (length {length})
        (name "{name}" (effects (font (size 1.27 1.27))))
        (number "{num}" (effects (font (size 1.27 1.27)))))'''
def sym(name, ref, fp, desc, left, right, w=15.24):
    n = max(len(left), len(right))
    h = n * 2.54 + 2.54
    top = (n - 1) * 2.54 / 2
    ps = []
    for i, (num, nm, t) in enumerate(left):
        if num: ps.append(pin(num, nm, t, -w/2 - 2.54, round(top - i*2.54, 2), 0))
    for i, (num, nm, t) in enumerate(right):
        if num: ps.append(pin(num, nm, t, w/2 + 2.54, round(top - i*2.54, 2), 180))
    return f'''  (symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at 0 {round(h/2+1.27,2)} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{name}" (at 0 {round(-h/2-1.27,2)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "{name}_0_1"
      (rectangle (start {-w/2} {round(h/2,2)}) (end {w/2} {round(-h/2,2)}) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name}_1_1"
{chr(10).join(ps)})
  )
'''
out = '(kicad_symbol_lib (version 20241209) (generator "beepboop") (generator_version "9.0")\n'
out += sym('PCM1808', 'U', 'Package_SO:TSSOP-14_4.4x5mm_P0.65mm', 'TI PCM1808 24-bit stereo audio ADC, pins per SLES177',
    [('13','VINL','input'),('14','VINR','input'),('1','VREF','passive'),('',None,None),('3','VCC','power_in'),('4','VDD','power_in'),('2','AGND','power_in'),('5','DGND','power_in')],
    [('6','SCKI','input'),('8','BCK','bidirectional'),('7','LRCK','bidirectional'),('9','DOUT','output'),('10','MD0','input'),('11','MD1','input'),('12','FMT','input')])
out += sym('HY2120', 'U', 'Package_TO_SOT_SMD:SOT-23-6', 'HYCON HY2120 2-cell Li-ion protection IC (SOT-23-6)',
    [('5','VDD','power_in'),('4','VC','input'),('6','VSS','power_in')],
    [('1','OD','output'),('2','OC','output'),('3','CS','input')])
out += sym('FS8205A', 'Q', 'Package_SO:TSSOP-8_4.4x3mm_P0.65mm', 'Fortune FS8205A dual N-MOSFET, common drain (TSSOP-8)',
    [('2','S1','passive'),('3','S1','passive'),('4','G1','input'),('1','D','passive')],
    [('7','S2','passive'),('6','S2','passive'),('5','G2','input'),('8','D','passive')])
out += ')\n'
open('beepboop.kicad_sym','w').write(out)
