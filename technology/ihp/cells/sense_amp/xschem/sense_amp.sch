v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {sense_amp -- drawn like the layout (klayout/sense_amp.gds)} -340 -510 0 0 0.35 0.35 {}
T {en=0: bl/br pass onto q/qb.  en=1: isolation off, tail on, the latch regenerates; dout = !qb = (bl > br)} -340 -475 0 0 0.3 0.3 {}
T {en poly bar} -190 -135 0 0 0.25 0.25 {}
T {en riser} -190 160 0 0 0.25 0.25 {}
T {cross-coupling channel} 250 -10 0 0 0.25 0.25 {}
T {output stage, upside down as in the cell;} 500 -350 0 0 0.25 0.25 {}
T {MP8/MN7: gate-only dummies, give q the load of qb} 500 -330 0 0 0.25 0.25 {}
N 140 -160 180 -160 {lab=vdd}
N 180 -160 260 -160 {lab=vdd}
N 260 -160 420 -160 {lab=vdd}
N 420 -160 900 -160 {lab=vdd}
N 140 320 300 320 {lab=gnd}
N 300 320 900 320 {lab=gnd}
N 180 -420 260 -420 {lab=gnd}
N 260 -420 420 -420 {lab=gnd}
N 420 -420 460 -420 {lab=gnd}
N 180 -70 180 -40 {lab=vdd}
N 180 -160 180 -70 {lab=vdd}
N 420 -70 420 -40 {lab=vdd}
N 420 -160 420 -70 {lab=vdd}
N 220 -40 220 20 {lab=qb}
N 220 20 220 120 {lab=qb}
N 380 -40 380 50 {lab=q}
N 380 50 380 120 {lab=q}
N 180 -10 180 50 {lab=q}
N 180 50 180 90 {lab=q}
N 420 -10 420 20 {lab=qb}
N 420 20 420 90 {lab=qb}
N -20 -10 -20 50 {lab=q}
N -20 50 180 50 {lab=q}
N 180 50 280 50 {lab=q}
N 280 50 380 50 {lab=q}
N 620 -10 620 20 {lab=qb}
N 420 20 620 20 {lab=qb}
N 220 20 320 20 {lab=qb}
N 320 20 420 20 {lab=qb}
N 180 150 180 180 {lab=tail}
N 180 180 300 180 {lab=tail}
N 300 180 420 180 {lab=tail}
N 420 150 420 180 {lab=tail}
N 300 180 300 210 {lab=tail}
N 300 240 300 270 {lab=gnd}
N 300 270 300 320 {lab=gnd}
N -280 240 -200 240 {lab=en}
N -200 240 260 240 {lab=en}
N -200 -110 -200 240 {lab=en}
N -200 -110 20 -110 {lab=en}
N 20 -110 580 -110 {lab=en}
N 580 -110 580 -40 {lab=en}
N 20 -110 20 -40 {lab=en}
N -20 -90 -20 -70 {lab=bl}
N -300 -90 -20 -90 {lab=bl}
N 620 -90 620 -70 {lab=br}
N 620 -90 900 -90 {lab=br}
N -110 -40 -20 -40 {lab=vdd}
N 620 -40 710 -40 {lab=vdd}
N 100 120 180 120 {lab=gnd}
N 420 120 500 120 {lab=gnd}
N 260 -260 260 -230 {lab=vdd}
N 260 -230 260 -200 {lab=vdd}
N 260 -200 260 -160 {lab=vdd}
N 260 -340 260 -310 {lab=gnd}
N 260 -370 260 -340 {lab=gnd}
N 260 -420 260 -370 {lab=gnd}
N 420 -230 420 -200 {lab=vdd}
N 420 -200 420 -160 {lab=vdd}
N 420 -370 420 -340 {lab=gnd}
N 420 -420 420 -370 {lab=gnd}
N 220 -340 220 -285 {lab=q}
N 220 -285 220 -230 {lab=q}
N 380 -340 380 -285 {lab=qb}
N 380 -285 380 -230 {lab=qb}
N 420 -310 420 -285 {lab=dout}
N 420 -285 420 -260 {lab=dout}
N 160 -285 220 -285 {lab=q}
N 330 -285 380 -285 {lab=qb}
N 420 -285 900 -285 {lab=dout}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 -40 2 0 {name=MP5
l=0.13u
w=0.8u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 -40 0 1 {name=MP1
l=0.26u
w=0.8u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 -40 0 0 {name=MP2
l=0.26u
w=0.8u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 -40 2 1 {name=MP6
l=0.13u
w=0.8u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 120 0 1 {name=MN1
l=0.26u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 120 0 0 {name=MN2
l=0.26u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 280 240 0 0 {name=MN5
l=0.13u
w=1u
ng=2
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 240 -230 2 1 {name=MP8
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 -230 2 1 {name=MP7
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 240 -340 2 1 {name=MN7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 -340 2 1 {name=MN6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {lab_pin.sym} -110 -40 0 0 {name=l1 sig_type=std_logic lab=vdd}
C {lab_pin.sym} 710 -40 2 0 {name=l2 sig_type=std_logic lab=vdd}
C {lab_pin.sym} 100 120 0 0 {name=l3 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 500 120 2 0 {name=l4 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 180 -420 0 0 {name=l5 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 160 -285 0 0 {name=l6 sig_type=std_logic lab=q}
C {lab_pin.sym} 330 -285 0 0 {name=l7 sig_type=std_logic lab=qb}
C {lab_wire.sym} 280 50 0 0 {name=l8 sig_type=std_logic lab=q}
C {lab_wire.sym} 320 20 0 0 {name=l9 sig_type=std_logic lab=qb}
C {lab_wire.sym} 240 180 0 0 {name=l10 sig_type=std_logic lab=tail}
C {ipin.sym} -300 -90 0 0 {name=p0 lab=bl}
C {ipin.sym} 900 -90 2 0 {name=p1 lab=br}
C {opin.sym} 900 -285 0 0 {name=p2 lab=dout}
C {ipin.sym} -280 240 0 0 {name=p3 lab=en}
C {iopin.sym} 900 -160 0 0 {name=p4 lab=vdd}
C {iopin.sym} 900 320 0 0 {name=p5 lab=gnd}
