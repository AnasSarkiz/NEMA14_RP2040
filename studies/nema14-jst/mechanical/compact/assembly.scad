// NEMA14 JST. All lengths in mm. +Y is the port edge. Z=0 is the bench receiver.
mode="exploded"; // assembled, exploded, top, base, lid, coupon
mirror_b=false;
plug_width=12.7;
plug_height=7.0;
show_plugs=true;
service_travel=0; // mm outward along +X, 10 shows the withdrawn position
show_grip=false;
include <service-motion.scad>
pitch=15.1;
offset=2.8;
usb=[offset-pitch/2,offset+pitch/2];
side=35; wall=1.5; pcb=31.4; bottom=6.3; thick=1.6; ceiling=14.2;
panel_open=13.4; mouth=16.1655961; axis_z=9.5;
b=mirror_b?13:-13;
$fn=56;
module block(x,y,z,w,d,h){translate([x,y,z])cube([w,d,h]);}
module roundat(x,y,z,d,h){translate([x,y,z])cylinder(d=d,h=h);}
module B(){for(i=[-1,1])translate([i*b,i*13,0])children();}
module A(){for(i=[-1,1])translate([-i*b,i*13,0])children();}
module panelholes(){for(x=usb)block(x-panel_open/2,15.85,axis_z-4, panel_open,2,12);}
module base(){
 difference(){
  union(){
   difference(){block(-side/2,-side/2,0,side,side,ceiling);block(-side/2+wall,-side/2+wall,2,side-2*wall,side-2*wall,ceiling);}
   // Lands support the USB edge from below. End stops at the opposite edge take insertion.
   for(x=[2.1])block(x,13,2,1.4,3.1,bottom-2);
   for(x=[2.1])block(x,15.75,2,1.4,0.5,thick+bottom-2);
   block(-3,-16.1,2,6,.36,6.2);
   // JST insertion and withdrawal stops bear on the PCB edges; ribs support it from below.
   block(-16.1,-6.5,2,.35,5,5.9);
   for(y=[-13.25,3.8])block(15.75,y,2,.35,1.45,5.9);
   for(y=[-6.5,-2.9])block(13.8,y,2,1.6,1.4,bottom-2);
   B()cylinder(d=4.6,h=bottom);
  }
  A()translate([0,0,-.01])cylinder(d=3.4,h=3);
  B()translate([0,0,-.01])cylinder(d=3.4,h=bottom+.02);
  panelholes();
  motor_window();
  roundat(0,0,-.01,10.5,2.02);
 }
}
module lid(){difference(){
 block(-17.5,-17.5,ceiling,35,35,3.0);
 B(){translate([0,0,ceiling-.02])cylinder(d=3.4,h=3.05);translate([0,0,ceiling+.8])cylinder(d=5.8,h=2.25);}
}}
module board(){difference(){
 block(-pcb/2,-pcb/2,bottom,pcb,pcb,thick);
 B()translate([0,0,bottom-.01])cylinder(d=4.4,h=thick+.02);
}}
module sleeves(){B()difference(){
 union(){translate([0,0,bottom])cylinder(d=4.0,h=1.75);translate([0,0,bottom+1.75])cylinder(d=4.2,h=ceiling-bottom-1.75);}
 translate([0,0,bottom-.01])cylinder(d=3.18,h=ceiling-bottom+.02);
}}
module head(z,d,h){difference(){cylinder(d=d,h=h);translate([0,0,h-.8])cylinder(d=2.6,h=.9,$fn=6);}}
module short(){A(){translate([0,0,-3])cylinder(d=3,h=5);translate([0,0,2])head(2,5.5,2.5);}}
module long(){B(){translate([0,0,-3])cylinder(d=3,h=ceiling+3.8);translate([0,0,ceiling+.8])head(ceiling+.8,5.5,2);}}
module receiver(){difference(){
 block(-17.5,-17.5,-5,35,35,5);
 for(x=[-13,13],y=[-13,13])roundat(x,y,-5.01,2.5,5.02);
 roundat(0,0,-5.01,12,5.02);
}} // Bench fixture only. Pilot bores symbolize tapped receivers.
module connectorboard(){color("seagreen")board();color("#364950")import("electronics.stl");color("silver")for(x=usb)translate([x,0,0])import("usb.stl");color("ivory")import("jst.stl");}
module plugs(){for(x=usb){
 color([.32,.46,.52,.75])block(x-plug_width/2,mouth,axis_z-plug_height/2,plug_width,25,plug_height);
 color("silver")block(x-4.125,mouth-6.65,axis_z-1.2,8.25,6.65,2.4);
}}
e=mode=="exploded";
if(mode=="interference" || mode=="control"){
 intersection(){
  union(){base();lid();board();sleeves();short();long();receiver();}
  union(){motion_envelope();if(mode=="control")block(16.2,-4,4,.8,.8,.8);}
 }
}
else if(mode=="coupon")intersection(){base();block(-17.51,8,-.01,35.02,10,ceiling+.02);}
else if(mode=="service-coupon") intersection(){base();block(13.6,-14,0,4,20,ceiling+.01);}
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
 if(!e)service_motion(service_travel,show_grip);
 if(show_plugs && !e)plugs();
}
