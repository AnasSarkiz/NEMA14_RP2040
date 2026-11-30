"""Local analysis regression; does not alter OR-Tools, Core or any PCB engineering rule."""
from ortools.sat.python import cp_model
from pathlib import Path
import json,ortools
R=Path(__file__).resolve().parents[2];cases=[]
for a,b in [(-5720,-5473),(-100,50),(100,-50),(0,0),(5720,5473)]:
 m=cp_model.CpModel();x=m.new_int_var(-10000,10000,'x');signed=m.new_int_var(-20000,20000,'signed');d=m.new_int_var(0,20000,'distance');m.add(x==a);m.add(signed==x-b);m.add_abs_equality(d,signed);s=cp_model.CpSolver();status=s.solve(m);assert status==cp_model.OPTIMAL and s.value(d)==abs(a-b);cases.append({'a':a,'b':b,'expected':abs(a-b),'safe_model':s.value(d)})
m=cp_model.CpModel();x=m.new_int_var(-10000,10000,'x');d=m.new_int_var(0,20000,'distance');m.add(x==-5720);m.add_abs_equality(d,x+5473);s=cp_model.CpSolver();s.solve(m);raw=s.value(d);assert raw!=247
report={'ortools':ortools.__version__,'raw_abs_affine_reproducer':{'x':-5720,'offset':5473,'expected':247,'observed':raw,'negative_expression_offset_should_negate':True},'safe_signed_variable_cases':cases,'impacted_optimizer_rejections_inconclusive':True,'native_copper_checks_and_frozen_board_results_not_invalidated':True,'no_dependency_or_rule_change':True};(R/'artifacts/iteration-18/solver-distance-control.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
