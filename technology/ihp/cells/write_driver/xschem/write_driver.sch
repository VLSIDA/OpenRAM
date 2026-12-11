v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {write_driver -- layout: klayout/write_driver.gds} -240 -570 0 0 0.35 0.35 {}
T {en=1: din=1 pulls br low, din=0 pulls bl low; the other bitline keeps its precharge} -240 -535 0 0 0.3 0.3 {}
T {en strap (Metal1), risers to the en gate lines} -60 275 0 0 0.25 0.25 {}
T {row B (upside down):} -240 -240 0 0 0.25 0.25 {}
T {buffers + bitline pull-downs} -240 -220 0 0 0.25 0.25 {}
T {row A: din inverter,} -240 110 0 0 0.25 0.25 {}
T {NAND(en, dinb), NAND(din, en)} -240 130 0 0 0.25 0.25 {}
T {nbl riser} 350 -180 0 0 0.25 0.25 {}
T {nbr riser} 1090 -180 0 0 0.25 0.25 {}
N -60 200 20 200 {lab=gnd}
N 20 200 180 200 {lab=gnd}
N 180 200 920 200 {lab=gnd}
N 920 200 1340 200 {lab=gnd}
N -60 -150 20 -150 {lab=vdd}
N 20 -150 180 -150 {lab=vdd}
N 180 -150 420 -150 {lab=vdd}
N 420 -150 500 -150 {lab=vdd}
N 500 -150 920 -150 {lab=vdd}
N 920 -150 1020 -150 {lab=vdd}
N 1020 -150 1240 -150 {lab=vdd}
N 1240 -150 1340 -150 {lab=vdd}
N 340 -480 420 -480 {lab=gnd}
N 420 -480 620 -480 {lab=gnd}
N 620 -480 860 -480 {lab=gnd}
N 860 -480 1020 -480 {lab=gnd}
N 1020 -480 1340 -480 {lab=gnd}
N -200 260 540 260 {lab=en}
N 540 260 1280 260 {lab=en}
N 20 -70 20 -40 {lab=vdd}
N 20 -150 20 -70 {lab=vdd}
N 20 120 20 150 {lab=gnd}
N 20 150 20 200 {lab=gnd}
N 180 -70 180 -40 {lab=vdd}
N 180 -150 180 -70 {lab=vdd}
N 180 120 180 150 {lab=gnd}
N 180 150 180 200 {lab=gnd}
N 500 -70 500 -40 {lab=vdd}
N 500 -150 500 -70 {lab=vdd}
N 920 -70 920 -40 {lab=vdd}
N 920 -150 920 -70 {lab=vdd}
N 920 120 920 150 {lab=gnd}
N 920 150 920 200 {lab=gnd}
N 1240 -70 1240 -40 {lab=vdd}
N 1240 -150 1240 -70 {lab=vdd}
N -20 -40 -20 30 {lab=din}
N -20 30 -20 120 {lab=din}
N 140 -40 140 30 {lab=dinb}
N 140 30 140 120 {lab=dinb}
N 880 -40 880 30 {lab=din}
N 880 30 880 120 {lab=din}
N 540 -40 540 120 {lab=en}
N 540 120 540 260 {lab=en}
N 1280 -40 1280 120 {lab=en}
N 1280 120 1280 260 {lab=en}
N -200 30 -20 30 {lab=din}
N 20 -10 20 30 {lab=dinb}
N 20 30 20 90 {lab=dinb}
N 20 30 80 30 {lab=dinb}
N 80 30 140 30 {lab=dinb}
N 840 30 880 30 {lab=din}
N 180 -10 180 10 {lab=nbl}
N 180 10 280 10 {lab=nbl}
N 280 10 340 10 {lab=nbl}
N 340 10 500 10 {lab=nbl}
N 500 -10 500 10 {lab=nbl}
N 500 10 500 90 {lab=nbl}
N 180 70 180 90 {lab=x1}
N 180 70 220 70 {lab=x1}
N 220 70 300 70 {lab=x1}
N 300 70 300 170 {lab=x1}
N 300 170 500 170 {lab=x1}
N 500 150 500 170 {lab=x1}
N 920 -10 920 10 {lab=nbr}
N 920 10 1020 10 {lab=nbr}
N 1020 10 1080 10 {lab=nbr}
N 1080 10 1240 10 {lab=nbr}
N 1240 -10 1240 10 {lab=nbr}
N 1240 10 1240 90 {lab=nbr}
N 920 70 920 90 {lab=x2}
N 920 70 960 70 {lab=x2}
N 960 70 1040 70 {lab=x2}
N 1040 70 1040 170 {lab=x2}
N 1040 170 1240 170 {lab=x2}
N 1240 150 1240 170 {lab=x2}
N 420 120 500 120 {lab=gnd}
N 1160 120 1240 120 {lab=gnd}
N 340 -290 340 10 {lab=nbl}
N 340 -290 380 -290 {lab=nbl}
N 1080 -290 1080 10 {lab=nbr}
N 1060 -290 1080 -290 {lab=nbr}
N 420 -230 420 -200 {lab=vdd}
N 420 -200 420 -150 {lab=vdd}
N 420 -430 420 -400 {lab=gnd}
N 420 -480 420 -430 {lab=gnd}
N 1020 -230 1020 -200 {lab=vdd}
N 1020 -200 1020 -150 {lab=vdd}
N 1020 -430 1020 -400 {lab=gnd}
N 1020 -480 1020 -430 {lab=gnd}
N 380 -400 380 -290 {lab=nbl}
N 380 -290 380 -230 {lab=nbl}
N 1060 -400 1060 -290 {lab=nbr}
N 1060 -290 1060 -230 {lab=nbr}
N 420 -330 420 -260 {lab=gbl}
N 420 -370 420 -330 {lab=gbl}
N 1020 -330 1020 -260 {lab=gbr}
N 1020 -370 1020 -330 {lab=gbr}
N 420 -330 580 -330 {lab=gbl}
N 580 -400 580 -330 {lab=gbl}
N 900 -330 1020 -330 {lab=gbr}
N 900 -400 900 -330 {lab=gbr}
N 620 -430 620 -400 {lab=gnd}
N 620 -480 620 -430 {lab=gnd}
N 860 -430 860 -400 {lab=gnd}
N 860 -480 860 -430 {lab=gnd}
N 620 -370 620 -340 {lab=bl}
N 860 -370 860 -340 {lab=br}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 -40 0 0 {name=MP0
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 160 -40 0 0 {name=MP1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 520 -40 0 1 {name=MP2
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 900 -40 0 0 {name=MP3
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1260 -40 0 1 {name=MP4
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 120 0 0 {name=MN0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 160 120 0 0 {name=MN2
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 520 120 0 1 {name=MN1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 900 120 0 0 {name=MN4
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 1260 120 0 1 {name=MN3
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 -230 2 1 {name=MP5
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1040 -230 2 0 {name=MP6
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 -400 2 1 {name=MN5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 1040 -400 2 0 {name=MN6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 -400 2 1 {name=MN7
l=0.13u
w=1.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 880 -400 2 0 {name=MN8
l=0.13u
w=1.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {lab_pin.sym} 840 30 0 0 {name=l1 sig_type=std_logic lab=din}
C {lab_pin.sym} 420 120 0 0 {name=l2 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 1160 120 0 0 {name=l3 sig_type=std_logic lab=gnd}
C {lab_pin.sym} -60 200 0 0 {name=l4 sig_type=std_logic lab=gnd}
C {lab_pin.sym} -60 -150 0 0 {name=l5 sig_type=std_logic lab=vdd}
C {lab_wire.sym} 80 30 0 0 {name=l6 sig_type=std_logic lab=dinb}
C {lab_wire.sym} 280 10 0 0 {name=l7 sig_type=std_logic lab=nbl}
C {lab_wire.sym} 1020 10 0 0 {name=l8 sig_type=std_logic lab=nbr}
C {lab_wire.sym} 220 70 0 0 {name=l9 sig_type=std_logic lab=x1}
C {lab_wire.sym} 960 70 0 0 {name=l10 sig_type=std_logic lab=x2}
C {lab_wire.sym} 500 -330 0 0 {name=l11 sig_type=std_logic lab=gbl}
C {lab_wire.sym} 960 -330 0 0 {name=l12 sig_type=std_logic lab=gbr}
C {ipin.sym} -200 30 0 0 {name=p0 lab=din}
C {iopin.sym} 620 -340 1 0 {name=p1 lab=bl}
C {iopin.sym} 860 -340 1 0 {name=p2 lab=br}
C {ipin.sym} -200 260 0 0 {name=p3 lab=en}
C {iopin.sym} 1340 -150 0 0 {name=p4 lab=vdd}
C {iopin.sym} 1340 -480 0 0 {name=p5 lab=gnd}
