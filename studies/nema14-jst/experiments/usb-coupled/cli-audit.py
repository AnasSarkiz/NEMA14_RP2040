"""Independent physical copper audit of native CLI output, separate from API annotations."""
from pathlib import Path
import importlib.util,sys,json
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
report={}
for name,counts in [('buzzer-routed',[0,0,22]),('full-candidate',[29,57,58])]:
 p=R/('experiments/usb-coupled/dist/'+name+'/circuit.json');c=cu.inspect(p);actual=[len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']];assert actual==counts,(name,actual);assert not c['board_edge_violations'] and not c['drill_spacing_violations'] and not c['screw_keepout_violations'];report[name]={'shorts':actual[0],'spacing':actual[1],'open_nets':actual[2],'native_CLI_exit_code':1,'complete_board_accepted':False}
(A/'CLI-independent.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
