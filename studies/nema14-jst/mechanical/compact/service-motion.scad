include <harness-paths.scad>
// Local tool dimensions are millimetres. +X is the direction of withdrawal.
opening_style="tool"; // tool or fingers
throat_w=5.8; throat_h=3.6; throat_r=.20;
relief_w=7.40; relief_h=2.20; relief_r=.15;
jaw_t=.55; jaw_h=1.20; jaw_open=.25; bite=1.65;
module opening(w,h,r,y=0){
 hull()for(a=[-1,1],b=[-1,1])
  translate([15.8,jst_y+y+a*(w/2-r),grip_z+b*(h/2-r)])
   rotate([0,90,0])cylinder(r=r,h=2,$fn=32);
}
module motor_window(){
 opening(throat_w,throat_h,throat_r);
 if(opening_style=="old")opening(15.5,7.3,1);
 else if(opening_style=="tool")opening(relief_w,relief_h,relief_r);
 else for(s=[-1,1])opening(5.8,7.3,.35,s*4.85);
}
module motor_grip_plastic(){
 color("#eae4d2")difference(){
  union(){translate([jst_back-2,jst_y-2.5,grip_z-1.4])cube([2,5,2.8]);
   translate([jst_back-5,jst_y-2.25,grip_z-1.03])cube([3,4.5,2.06]);}
  for(i=[0:3])translate([jst_back-.5,jst_y+i-1.5,grip_z])rotate([0,90,0])cylinder(r=.42,h=.55,$fn=18);
 }
}
module motor_cable(){
 cols=["#303030","#388859","#b7423d","#315f9d"];
 for(i=[0:3])color(cols[i])for(k=[1:len(wire_paths[i])-1])
  hull()for(v=[wire_paths[i][k-1],wire_paths[i][k]])translate(v)sphere(r=wire_radius,$fn=12);
}
module jaw_piece(s,spread,part){
 // Straight working ends; thicker handles begin outside the case.
 translate([0,jst_y,grip_z])scale([1,s,1])translate([0,spread,0])union(){
  if(part==0)translate([jst_back-bite,2.5,-jaw_h/2])cube([6,jaw_t,jaw_h]);
  // 0.35 mm shoulder pushes the outboard plastic rim clear of the wire array.
  if(part==1)translate([jst_back,2.15,-.5])cube([.6,.35,1.0]);
  if(part==2)hull(){translate([jst_back-bite+5.6,2.5,-.6])cube([.4,.55,1.2]);
   translate([jst_back+10,4,-1.6])cube([4,1.3,3.2]);}
 }
}
module jaw(s,spread){for(part=[0:2])jaw_piece(s,spread,part);}
module service_motion(t=0,show_grip=false,spread=0){
 translate([t,0,0]){motor_grip_plastic();motor_cable();
  if(show_grip)color("#39869c")for(s=[-1,1])jaw(s,spread);}
}
module motion_envelope(){
 translate([jst_back-5,jst_y-2.5,grip_z-1.4])cube([5+withdrawal,5,2.8]);
 for(s=[-1,1],part=[0:2])hull()for(t=[0,withdrawal],spread=[0,jaw_open])translate([t,0,0])jaw_piece(s,spread,part);
 for(i=[0:3],k=[1:len(wire_paths[i])-1])hull()for(t=[0,withdrawal],v=[wire_paths[i][k-1],wire_paths[i][k]])
  translate([v[0]+t,v[1],v[2]])sphere(r=wire_radius,$fn=12);
}
