// NEMA14 JST. All lengths in mm. +Y is the port edge. Z=0 is the bench receiver.
mode="exploded"; // assembled, exploded, top, base, lid, coupon
mirror_b=false;
plug_width=12.7;
plug_height=7.0;
show_plugs=true;
service_travel=0; // mm outward along +X, 10 shows the withdrawn position
show_grip=false;
include <service-motion.scad>
include <flat-shell.scad>
include <reach-plugs.scad>
include <motor.scad>
module board(){difference(){
 block(-pcb/2,-pcb/2,bottom,pcb,pcb,thick);
 B()translate([0,0,bottom-.01])cylinder(d=4.4,h=thick+.02);
}}
module sleeves(){B()difference(){
 union(){translate([0,0,bottom])cylinder(d=4.0,h=1.75);translate([0,0,bottom+1.75])cylinder(d=4.2,h=boss_bottom-bottom-1.75);}
 translate([0,0,bottom-.01])cylinder(d=3.18,h=ceiling-bottom+.02);
}}
module head(z,d,h){difference(){cylinder(d=d,h=h);translate([0,0,h-.8])cylinder(d=2.6,h=.9,$fn=6);}}
module short(){A(){translate([0,0,-3])cylinder(d=3,h=5);translate([0,0,2])head(2,5.5,2.5);}}
module long(){B(){translate([0,0,-3])cylinder(d=3,h=seat+3);translate([0,0,seat])head(seat,5.5,2);}}
module receiver(){difference(){
 block(-17.5,-17.5,-5,35,35,5);
 for(x=[-13,13],y=[-13,13])roundat(x,y,-5.01,2.5,5.02);
 roundat(0,0,-5.01,12,5.02);
}} // Bench fixture only. Pilot bores symbolize tapped receivers.
module connectorboard(){color("seagreen")board();color("#364950")import("electronics.stl");color("silver")for(x=usb)translate([x,0,0])import("usb.stl");color("ivory")import("jst.stl");}
e=mode=="exploded";
actual_bounds=[];
module fitted_boxes(sweep=false){
 for(bb=actual_bounds)let(x=bb[0],y=bb[1],z=bb[2],lo=sweep?-20:z[0]+.002)
  block(x[0]+.002,y[0]+.002,lo,x[1]-x[0]-.004,y[1]-y[0]-.004,z[1]-.002-lo);
}
if(mode=="board-fit") intersection(){union(){base();lid();}union(){fitted_boxes();intersection(){board();block(-15.698,-15.698,6.302,31.396,31.396,1.596);}}}
else if(mode=="cover-approach") intersection(){lid();union(){fitted_boxes(true);block(-15.7,-15.7,-20,31.4,31.4,27.898);}}
else if(mode=="registration") intersection(){base();lid();}
else if(mode=="usb-travel") intersection(){
 union(){base();lid();sleeves();short();long();}
 union(){for(x=usb){block(x-6.35,mouth,axis_z-3.5,12.7,35,7);
 block(x-4.125,mouth-6.65,axis_z-1.2,8.25,40,2.4);}}
}
else if(mode=="interference" || mode=="control"){
 intersection(){
  union(){base();lid();board();sleeves();short();long();receiver();}
  union(){motion_envelope();if(mode=="control")block(16.2,-4,4,.8,.8,.8);}
 }
}
else if(mode=="coupon")intersection(){base();block(-17.51,8,-.01,35.02,10,ceiling+.02);}
else if(mode=="service-coupon") intersection(){union(){base();lid();}block(13.6,-14,0,4,20,crown+.01);}
else if(mode=="shells") {color("#607089")base();color("#364453")lid();}
else if(mode=="usb-pd")usb_plug(0);
else if(mode=="usb-data")usb_plug(1);
else if(mode=="housing-travel")motion_envelope();
else if(mode=="tool-travel")service_tool_sweep();
else if(mode=="reach-tray")intersection(){base();coupon_strip();}
else if(mode=="reach-cover")intersection(){lid();coupon_strip();}
else if(mode=="motor-frame")motor_frame();
else if(mode=="motor-shaft")motor_shaft();
else if(mode=="lead-a-plus")installed_lead(0);
else if(mode=="lead-a-minus")installed_lead(1);
else if(mode=="lead-b-plus")installed_lead(2);
else if(mode=="lead-b-minus")installed_lead(3);
else if(mode=="motor-fit")intersection(){
 union(){motor_frame();motor_shaft();}
 union(){receiver();base();lid();short();long();sleeves();motion_envelope();service_tool_sweep();access_ports();}
}
else if(mode=="receiver")receiver();else if(mode=="sleeves")sleeves();
else if(mode=="short")short();else if(mode=="long")long();else if(mode=="housing")motor_grip_plastic();
else if(mode=="base")base();else if(mode=="lid")lid();
else{
 color("#777c82")translate([0,0,e?-7:0])receiver();
 color("#b5caca")base();color("#bc773e")short();
 translate([0,0,e?16:0])connectorboard();
 color("#9a7aaf")translate([0,0,e?17:0])sleeves();
 if(mode!="top"){
 color("#d8dfdc")translate([0,0,e?34:0])lid();
 color("#347389")translate([0,0,e?40:0])long();}
 if(mode=="motor-assembly"){installed_motor();motor_grip_plastic();}
 else if(!e)service_motion(service_travel,show_grip);
 if(show_plugs && !e)access_ports();
}
