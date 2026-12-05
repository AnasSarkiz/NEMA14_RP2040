// Straight-cable envelope. The metal nose mates with its intended receptacle.
usb_shift=[0,0];
plug_dims=[[12.7,30.8,7.3,4.8],[13.0,41.0,7.75,5.4]];
module usb_plug(i,t=0){
 d=plug_dims[i]; w=d[0]; h=d[2]; length=d[1]-6.75;
 translate([usb[i],mouth+t,axis_z])union(){
  block(-w/2,0,-h/2,w,length,h);
  block(-4.125,-6.65,-1.2,8.25,6.66,2.4);
  translate([0,length,0])rotate([-90,0,0])cylinder(d=d[3],h=8);
 }
}
module access_ports(){for(i=[0:1])color(i==0?"#417e9b":"#cf8654")usb_plug(i,usb_shift[i]);}
module coupon_strip(){
 // True port walls and nearest two screw seats. Join along the original +X/+Y corner.
 union(){block(-18,9,-.1,36,10,17);block(10,-18,-.1,9,36,17);}
}
module service_tool_sweep(){
 for(s=[-1,1],part=[0:2])hull()for(t=[0,25],spread=[0,jaw_open])
  translate([t,0,0])jaw_piece(s,spread,part);
}
