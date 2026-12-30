v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {nand3_dec -- layout: klayout/nand3_dec.gds} -140 -400 0 0 0.35 0.35 {}
T {NMOS 0.9 series stack folded into two parallel stacks of 0.45} -140 -365 0 0 0.3 0.3 {}
N 560 -280 620 -280 {lab=VDD}
N 620 -280 720 -280 {lab=VDD}
N 720 -280 820 -280 {lab=VDD}
N 820 -280 900 -280 {lab=VDD}
N 120 320 180 320 {lab=GND}
N 180 320 420 320 {lab=GND}
N 420 320 900 320 {lab=GND}
N 620 -250 620 -220 {lab=VDD}
N 620 -280 620 -250 {lab=VDD}
N 720 -250 720 -220 {lab=VDD}
N 720 -280 720 -250 {lab=VDD}
N 820 -250 820 -220 {lab=VDD}
N 820 -280 820 -250 {lab=VDD}
N 180 -20 180 10 {lab=Y}
N 180 -20 420 -20 {lab=Y}
N 420 -20 620 -20 {lab=Y}
N 620 -20 720 -20 {lab=Y}
N 720 -20 820 -20 {lab=Y}
N 820 -20 900 -20 {lab=Y}
N 420 -20 420 10 {lab=Y}
N 620 -190 620 -20 {lab=Y}
N 720 -190 720 -20 {lab=Y}
N 820 -190 820 -20 {lab=Y}
N 580 -220 580 -160 {lab=A}
N -100 -160 340 -160 {lab=A}
N 340 -160 580 -160 {lab=A}
N 340 -160 340 40 {lab=A}
N 680 -220 680 -120 {lab=B}
N -100 -120 300 -120 {lab=B}
N 300 -120 680 -120 {lab=B}
N 300 -120 300 140 {lab=B}
N 780 -220 780 -80 {lab=C}
N -100 -80 260 -80 {lab=C}
N 260 -80 780 -80 {lab=C}
N 260 -80 260 240 {lab=C}
N 180 70 180 90 {lab=net1}
N 180 90 180 110 {lab=net1}
N 180 170 180 190 {lab=net2}
N 180 190 180 210 {lab=net2}
N 180 270 180 320 {lab=GND}
N 140 90 180 90 {lab=net1}
N 140 190 180 190 {lab=net2}
N 140 40 180 40 {lab=GND}
N 140 140 180 140 {lab=GND}
N 140 240 180 240 {lab=GND}
N 420 70 420 90 {lab=net3}
N 420 90 420 110 {lab=net3}
N 420 170 420 190 {lab=net4}
N 420 190 420 210 {lab=net4}
N 420 270 420 320 {lab=GND}
N 420 90 460 90 {lab=net3}
N 420 190 460 190 {lab=net4}
N 420 40 460 40 {lab=GND}
N 420 140 460 140 {lab=GND}
N 420 240 460 240 {lab=GND}
N 220 40 340 40 {lab=A}
N 340 40 380 40 {lab=A}
N 220 140 300 140 {lab=B}
N 300 140 380 140 {lab=B}
N 220 240 260 240 {lab=C}
N 260 240 380 240 {lab=C}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 -220 0 0 {name=MM1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 700 -220 0 0 {name=MM2
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 -220 0 0 {name=MM3
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 40 0 1 {name=MM4A
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 140 0 1 {name=MM5A
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 240 0 1 {name=MM6A
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 40 0 0 {name=MM4B
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 140 0 0 {name=MM5B
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 240 0 0 {name=MM6B
l=0.13u
w=0.45u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {lab_pin.sym} 140 90 0 0 {name=l1 sig_type=std_logic lab=net1}
C {lab_pin.sym} 140 190 0 0 {name=l2 sig_type=std_logic lab=net2}
C {lab_pin.sym} 140 40 0 0 {name=l3 sig_type=std_logic lab=GND}
C {lab_pin.sym} 140 140 0 0 {name=l4 sig_type=std_logic lab=GND}
C {lab_pin.sym} 140 240 0 0 {name=l5 sig_type=std_logic lab=GND}
C {lab_pin.sym} 460 90 2 0 {name=l6 sig_type=std_logic lab=net3}
C {lab_pin.sym} 460 190 2 0 {name=l7 sig_type=std_logic lab=net4}
C {lab_pin.sym} 460 40 2 0 {name=l8 sig_type=std_logic lab=GND}
C {lab_pin.sym} 460 140 2 0 {name=l9 sig_type=std_logic lab=GND}
C {lab_pin.sym} 460 240 2 0 {name=l10 sig_type=std_logic lab=GND}
C {ipin.sym} -100 -160 0 0 {name=p0 lab=A}
C {ipin.sym} -100 -120 0 0 {name=p1 lab=B}
C {ipin.sym} -100 -80 0 0 {name=p2 lab=C}
C {opin.sym} 900 -20 0 0 {name=p3 lab=Y}
C {iopin.sym} 900 -280 0 0 {name=p4 lab=VDD}
C {iopin.sym} 900 320 0 0 {name=p5 lab=GND}
