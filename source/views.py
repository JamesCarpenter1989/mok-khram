# every place you can look from. pos in Blender metres; head = compass heading in scene degrees (0 = +Y, clockwise)
warm=(1,.62,.30);cool=(1,.86,.68)
VIEWS={
 'house':dict(blend='env2.blend',pos=(-1.0,-7.9,1.75),head=0,lon=66,lo=-34,hi=32,
   lamps=[((-2.7,.55,2.62),26,warm,.04),((-9.3,.35,1.75),14,warm,.04),((9.3,5.0,3.0),18,cool,.04),((-23.12,6.934,2.55),18,cool,.04),((1.2,-.55,3.2),5,warm,.25),((6.6,3.3,6.6),70,cool,.08)]),
 'street':dict(blend='env2.blend',pos=(-1.4,-5.3,1.85),head=-95,lon=70,lo=-34,hi=34,
   lamps=[((-2.7,.55,2.62),26,warm,.04),((-9.3,.35,1.75),14,warm,.04),((-8.132,-8.623,1.45),12,warm,.04),((-8.672,-10.302,1.66),30,cool,.04),((-34.578,1.489,1.75),22,warm,.04),((-44.281,10.224,.22),22,cool,.04),((-23.12,6.934,2.55),18,cool,.04)]),
 'farm':dict(blend='farm.blend',pos=(0,-2.6,1.65),head=0,lon=60,lo=-32,hi=34,lamps=[]),
 'room':dict(blend='room.blend',pos=(3.02,.40,1.42),head=-41,ex=2.6,lon=66,lo=-46,hi=26,lamps=[((1.9,3.45,1.86),1.6,(1,.45,.42),.02),((.9,3.45,1.82),1.6,(1,.60,.30),.02),((.35,3.45,1.86),1.0,(1,.45,.42),.02),((2.5,2.9,.44),.12,(.6,.8,1),.03)]),
 # one eye for yard, washing line and shop: the camera only ever pans
 'village':dict(blend='env2.blend',pos=(-3.8,-5.2,1.65),head=-44,lon=119,lo=-58,hi=62,mid=(-46,32),
   lamps=[((-2.7,.55,2.62),26,warm,.04),((-9.3,.35,1.75),14,warm,.04),((-8.132,-8.623,1.45),12,warm,.04),((-8.672,-10.302,1.66),30,cool,.04),((9.3,5.0,3.0),18,cool,.04),((1.2,-.55,3.2),5,warm,.25),((6.6,3.3,6.6),70,cool,.08),((-34.578,1.489,1.75),22,warm,.04),((-44.281,10.224,.22),22,cool,.04),((-23.12,6.934,2.55),18,cool,.04)]),
 # taller versions of the farm and the room, for zooming right out
 'farm2':dict(blend='farm.blend',pos=(0,-2.6,1.65),head=0,lon=60,lo=-58,hi=62,mid=(-32,34),lamps=[]),
}
VIEWS['room2']=dict(VIEWS['room'],lo=-62,hi=62,mid=(-46,26))
