// Side-entry harness proxy. Dimensions in mm. Z=0 is the receiver face.
grip_z=9.45;
header_body_length=4.25;
mated_length=6.25;
jst_plug_length=5;
jst_plug_width=5;
jst_plug_height=2.8;
withdrawal=10;
straight_wire=7;
wire_radius=0.4;
bend_radius=6;
jst_y=-4.0;
jst_back=17.0325033;
jst_mouth=jst_back-(mated_length-header_body_length);
function wire_path(i) = let(y=jst_y+i-1.5,x=jst_back+straight_wire)
 concat([[jst_back,y,grip_z]],
 [for(k=[0:32]) [x+bend_radius*sin(k*90/32),y,grip_z-bend_radius*(1-cos(k*90/32))]],
 [[x+bend_radius,y,-5]]);
wire_paths=[for(i=[0:3])wire_path(i)];
