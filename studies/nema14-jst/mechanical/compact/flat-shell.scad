// Adapted from tscircuit/motorcontrol#58 section geometry. Coordinates are in the NEMA14 PCB frame.
include <flat-interfaces.scad>
phase_a_winding=false;
side=35; wall=1.5; pcb=31.4; bottom=6.3; thick=1.6; ceiling=14.2;
crown=15.8; seat=13.45; boss_bottom=12.70; seam=bottom+thick; split_gap=.2;
jst_seam=6.10; key_height=1; panel_open=14.1; panel_h=9.1; recess=mouth-.75; pitch=usb[1]-usb[0];
b=mirror_b?13:-13;
$fn=48;
module block(x,y,z,w,d,h){translate([x,y,z])cube([w,d,h]);}
module roundat(x,y,z,d,h){translate([x,y,z])cylinder(d=d,h=h);}
module B(){for(i=[-1,1])translate([i*b,i*13,0])children();}
module A(){for(i=[-1,1])translate([-i*b,i*13,0])children();}
// The square board limits corner clipping through its height. Larger corner flats return above and below it.
module outline2(half,clip,r=.50){
 points=[[half-clip,half],[half,half-clip],[half,-half+clip],[half-clip,-half],
         [-half+clip,-half],[-half,-half+clip],[-half,half-clip],[-half+clip,half]];
 offset(r=r)offset(delta=-r)polygon(points);
}
module slice(z,half,clip){translate([0,0,z])linear_extrude(.001)outline2(half,clip);}
module outer(){
 stations=[[0,17.2,2.70],[.30,17.5,2.88],[3.6,17.5,2.88],[5.85,17.5,.90],
           [8.20,17.5,.90],[10.65,17.5,2.88],[crown-.50,17.5,2.88],[crown-.001,17,2.58]];
 for(i=[1:len(stations)-1])hull(){s=stations[i-1];slice(s[0],s[1],s[2]);t=stations[i];slice(t[0],t[1],t[2]);}
}
module cavity(){
 // Offset corner planes in the deeper flats retain the nominal wall through the main shell.
 stations=[[2,2.04],[3.60,2.04],[5.85,.08],[8.20,.08],[10.65,2.04],[ceiling-.001,2.04]];
 for(i=[1:len(stations)-1])hull(){s=stations[i-1];slice(s[0],16,s[1]);t=stations[i];slice(t[0],16,t[1]);}
}
module enclosure_skin(){difference(){outer();cavity();}}
module zone_jst(g=0){block(14,-9-g,0,5,10+2*g,20);}
// Three full-wall keys. Slot end faces constrain X/Y and yaw. Compression goes through the sleeves.
module key_space(g=0){
 for(x=[-7,7])block(x-2-g,-18,0,4+2*g,3,20);
 block(-18,8-g,0,3,4+2*g,20);
}
module lower_mask(g=0){
 origin_z=seam-split_gap/2;
 difference(){
  union(){block(-18,-18,-.01,36,36,origin_z+.01+g);
   intersection(){key_space(g);block(-18,-18,0,36,36,origin_z+key_height+g);}}
  intersection(){zone_jst(-g);block(-18,-18,jst_seam-split_gap/2+g,36,36,20);}
 }
}
module connector_openings(){
 for(x=usb){
  // Inner slot passes the measured shell and its downward approach over the PCB.
  block(x-usb_shell_w/2-.25,14.50,axis_z-usb_shell_h/2-.25,usb_shell_w+.5,4,usb_shell_h+.5);
  // Recess passes an overmold during the full translation; central panel web remains.
  block(x-panel_open/2,recess,axis_z-panel_h/2,panel_open,4,panel_h);
 }
 // The 13.0 mm outboard overmold reaches X16.85 nominal. Terminate its recess cleanly at +X;
 // the full-depth return behind the plug plane and the top/bottom rails carry the edge.
 block(16.20,recess,axis_z-panel_h/2,3,4,panel_h);
 motor_window();
}
module base(){
 difference(){union(){
  intersection(){enclosure_skin();lower_mask();}
  block(1.45,13,2,2.7,3.1,bottom-2);block(1.45,15.75,2,2.7,.5,1.6+bottom-2);
  block(-3,-16.1,2,6,.36,5.78);block(-16.1,-6.5,2,.35,5,5.9);
  for(y=[-13.25,3.8])block(15.75,y,2,.35,1.45,5.9);
  for(y=[-6.5,-2.9])block(13.8,y,2,1.6,1.4,bottom-2);
  B()cylinder(d=4.6,h=bottom);
 }
 A()translate([0,0,-.01])cylinder(d=3.4,h=3);
 B()translate([0,0,-.01])cylinder(d=3.4,h=bottom+.02);
 connector_openings();roundat(0,0,-.01,10.5,2.02);}
}
module lid(){
 difference(){
  union(){difference(){enclosure_skin();lower_mask(split_gap);}
   block(1.45,14.75,seam+.1,2.70,1.6,ceiling+.05-seam-.1);
   B()translate([0,0,boss_bottom])cylinder(d=7.15,h=ceiling-boss_bottom+.05);}
  connector_openings();
  // Clear the top-side enable pull-up beneath the central USB backing rib.
  // Supplier body maximum (X, Y, Z) is (1.900, 15.091, 8.260) mm.
  if (phase_a_winding) block(.59,14.28,7.59,1.62,1.12,.98);
  B(){translate([0,0,boss_bottom-.02])cylinder(d=3.4,h=4);
   translate([0,0,seat])cylinder(d=5.9,h=4);
   translate([0,0,crown-.24])cylinder(d1=5.9,d2=6.40,h=.25);}
  for(p=led_xy)roundat(p[0],p[1],ceiling-.1,1.5,2);
  // Only D_PWR has a clear lateral sight line; the status LED is behind U_PD.
  hull(){for(dy=[-.85,.85])translate([-18,led_xy[0][1]+dy,9.65])rotate([0,90,0])cylinder(r=.65,h=3);
         block(-18,led_xy[0][1]-1.50,7.5,3,3,.1);}
 }
}
