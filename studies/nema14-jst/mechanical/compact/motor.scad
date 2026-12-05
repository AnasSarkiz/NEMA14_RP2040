// 14HM11-0404S-C14 drawing. Shaft face points away from the electronics.
// Installed orientation is conditional. The receiver remains the independent bench fixture.
motor_side=35.2; motor_length=28.2; motor_rear=-6;
motor_face=motor_rear-motor_length;
shaft_length=24; shaft_tip=motor_face-shaft_length;
module motor_frame(){
 difference(){
  union(){
   translate([-motor_side/2,-motor_side/2,motor_face])cube([motor_side,motor_side,motor_length]);
   translate([0,0,motor_face-2])cylinder(d=22,h=2.01);
  }
  // Blind minor-diameter proxies on the shaft face only, minimum 4 mm thread depth.
  for(x=[-13,13],y=[-13,13])translate([x,y,motor_face-.01])cylinder(d=2.5,h=4.01);
  translate([0,0,motor_face-2.01])cylinder(d=5.02,h=2.03);
 }
}
module motor_shaft(){
 difference(){
  translate([0,0,shaft_tip])cylinder(d=5,h=shaft_length);
  translate([2,-3,shaft_tip-.01])cube([2,6,15.01]);
 }
}
module installed_lead(i){
 // The exit side and tail bend illustrate one installation. Excess lead is omitted.
 p=wire_path(i); end=p[len(p)-1]; r=bend_radius;
 tail=concat([for(k=[0:16]) [end[0]-r+r*cos(k*90/16),end[1],end[2]-r*sin(k*90/16)]],
             [[motor_side/2,end[1],end[2]-r]]);
 points=concat(p,[for(k=[1:len(tail)-1])tail[k]]);
 for(k=[1:len(points)-1])hull()for(v=[points[k-1],points[k]])translate(v)sphere(r=wire_radius,$fn=12);
}
module installed_motor(){
 color("#48515a")motor_frame();
 color("silver")motor_shaft();
 for(i=[0:3])color(["#303030","#388859","#b7423d","#315f9d"][i])installed_lead(i);
}
