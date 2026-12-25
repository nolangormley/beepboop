"""Import the autorouter session, add GND pours on the outer layers, fill zones."""
import pcbnew, sys
pcb, ses = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(pcb)
if ses != '-':
    print('import', pcbnew.ImportSpecctraSES(b, ses))
MM = pcbnew.FromMM

gnd = b.FindNet('GND')
src = [z for z in b.Zones() if z.GetLayer() == pcbnew.In1_Cu][0]
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(gnd); z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.Outline().Append(src.Outline())
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(pcb, b)
print('done')
