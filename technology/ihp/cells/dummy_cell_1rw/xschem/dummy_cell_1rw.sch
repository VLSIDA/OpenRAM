v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {dummy_cell_1rw -- drawn like the layout (klayout/dummy_cell_1rw.gds)} -100 -340 0 0 0.35 0.35 {}
T {dummy: access devices not connected to bl / br} -100 -305 0 0 0.3 0.3 {}
N 220 -200 260 -200 {lab=vdd}
N 260 -200 340 -200 {lab=vdd}
N 340 -200 380 -200 {lab=vdd}
N 380 -200 660 -200 {lab=vdd}
N 220 200 260 200 {lab=gnd}
N 260 200 340 200 {lab=gnd}
N 340 200 380 200 {lab=gnd}
N 380 200 660 200 {lab=gnd}
N 220 -200 220 -130 {lab=vdd}
N 220 -100 260 -100 {lab=vdd}
N 260 -200 260 -100 {lab=vdd}
N 380 -200 380 -130 {lab=vdd}
N 340 -100 380 -100 {lab=vdd}
N 340 -200 340 -100 {lab=vdd}
N 220 130 220 200 {lab=gnd}
N 220 100 260 100 {lab=gnd}
N 260 100 260 200 {lab=gnd}
N 380 130 380 200 {lab=gnd}
N 340 100 380 100 {lab=gnd}
N 340 100 340 200 {lab=gnd}
N 220 -70 220 -40 {lab=q}
N 220 -40 220 -20 {lab=q}
N 220 -20 220 70 {lab=q}
N 380 -70 380 20 {lab=qb}
N 380 20 380 40 {lab=qb}
N 380 40 380 70 {lab=qb}
N 180 -100 180 20 {lab=qb}
N 180 20 180 100 {lab=qb}
N 420 -100 420 -20 {lab=q}
N 420 -20 420 100 {lab=q}
N 220 -20 420 -20 {lab=q}
N 180 20 380 20 {lab=qb}
N 20 -40 20 -30 {lab=q}
N 20 -40 220 -40 {lab=q}
N 580 30 580 40 {lab=qb}
N 380 40 580 40 {lab=qb}
N -60 0 -20 0 {lab=wl}
N -60 0 -60 280 {lab=wl}
N -60 280 700 280 {lab=wl}
N 700 0 700 280 {lab=wl}
N 620 0 700 0 {lab=wl}
N 20 0 60 0 {lab=gnd}
N 540 0 580 0 {lab=gnd}
N 20 30 20 60 {lab=bl_noconn}
N 580 -60 580 -30 {lab=br_noconn}
N -120 60 -120 340 {lab=bl}
N 740 -260 740 -60 {lab=br}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 0 0 0 {name=MM5
l=0.13u
w=0.35u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 100 0 0 {name=MM1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 -100 0 0 {name=MM2
l=0.13u
w=0.3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 100 0 1 {name=MM3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 -100 0 1 {name=MM4
l=0.13u
w=0.3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 1 {name=MM6
l=0.13u
w=0.35u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {lab_pin.sym} 60 0 2 0 {name=l1 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 540 0 0 0 {name=l2 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 20 60 3 0 {name=l3 sig_type=std_logic lab=bl_noconn}
C {lab_pin.sym} 580 -60 1 0 {name=l4 sig_type=std_logic lab=br_noconn}
C {lab_wire.sym} 320 -20 0 0 {name=l5 sig_type=std_logic lab=q}
C {lab_wire.sym} 280 20 0 0 {name=l6 sig_type=std_logic lab=qb}
C {iopin.sym} -120 340 1 0 {name=p0 lab=bl}
C {iopin.sym} 740 -260 3 0 {name=p1 lab=br}
C {ipin.sym} -60 280 0 0 {name=p2 lab=wl}
C {iopin.sym} 660 -200 0 0 {name=p3 lab=vdd}
C {iopin.sym} 660 200 0 0 {name=p4 lab=gnd}
