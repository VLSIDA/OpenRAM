v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {inv_dec -- layout: klayout/inv_dec.gds} -140 -260 0 0 0.35 0.35 {}
N -60 -160 20 -160 {lab=VDD}
N 20 -160 100 -160 {lab=VDD}
N -60 160 20 160 {lab=GND}
N 20 160 100 160 {lab=GND}
N 20 -110 20 -80 {lab=VDD}
N 20 -160 20 -110 {lab=VDD}
N 20 80 20 110 {lab=GND}
N 20 110 20 160 {lab=GND}
N -20 -80 -20 0 {lab=A}
N -20 0 -20 80 {lab=A}
N -100 0 -20 0 {lab=A}
N 20 -50 20 0 {lab=Y}
N 20 0 20 50 {lab=Y}
N 20 0 100 0 {lab=Y}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 80 0 0 {name=MM2
l=0.13u
w=0.3u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 -80 0 0 {name=MM1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {ipin.sym} -100 0 0 0 {name=p0 lab=A}
C {opin.sym} 100 0 0 0 {name=p1 lab=Y}
C {iopin.sym} 100 -160 0 0 {name=p2 lab=VDD}
C {iopin.sym} 100 160 0 0 {name=p3 lab=GND}
