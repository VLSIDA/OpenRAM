v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {nand2_dec -- layout: klayout/nand2_dec.gds} -140 -300 0 0 0.35 0.35 {}
N -60 -160 20 -160 {lab=VDD}
N 20 -160 220 -160 {lab=VDD}
N 220 -160 360 -160 {lab=VDD}
N -60 200 220 200 {lab=GND}
N 220 200 360 200 {lab=GND}
N 20 -150 20 -120 {lab=VDD}
N 20 -160 20 -150 {lab=VDD}
N 220 -150 220 -120 {lab=VDD}
N 220 -160 220 -150 {lab=VDD}
N 220 140 220 170 {lab=GND}
N 220 170 220 200 {lab=GND}
N 220 40 260 40 {lab=GND}
N 220 70 220 90 {lab=net1}
N 220 90 220 110 {lab=net1}
N 20 -90 20 -60 {lab=Y}
N 20 -60 220 -60 {lab=Y}
N 220 -90 220 -60 {lab=Y}
N 220 -60 220 -30 {lab=Y}
N 220 -30 220 10 {lab=Y}
N 220 -30 360 -30 {lab=Y}
N 180 -120 180 -20 {lab=A}
N 180 -20 180 40 {lab=A}
N -100 -20 180 -20 {lab=A}
N -20 -120 -20 60 {lab=B}
N -20 60 -20 140 {lab=B}
N -20 140 180 140 {lab=B}
N -100 60 -20 60 {lab=B}
N 220 90 260 90 {lab=net1}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 40 0 0 {name=MM2
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 -120 0 0 {name=MM3
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 140 0 0 {name=MM5
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 -120 0 0 {name=MM1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {lab_pin.sym} 260 40 2 0 {name=l1 sig_type=std_logic lab=GND}
C {lab_pin.sym} 260 90 2 0 {name=l2 sig_type=std_logic lab=net1}
C {ipin.sym} -100 -20 0 0 {name=p0 lab=A}
C {ipin.sym} -100 60 0 0 {name=p1 lab=B}
C {opin.sym} 360 -30 0 0 {name=p2 lab=Y}
C {iopin.sym} 360 -160 0 0 {name=p3 lab=VDD}
C {iopin.sym} 360 200 0 0 {name=p4 lab=GND}
