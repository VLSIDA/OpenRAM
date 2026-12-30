v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {net2 = NAND(D, net6)} 0 -45 0 0 0.3 0.3 {}
T {Q = NAND(net4, net11)} 440 -45 0 0 0.3 0.3 {}
T {net11 = NAND(net6, Q)} 880 -45 0 0 0.3 0.3 {}
T {net6 = NAND3(net4, clk, net2)} 0 635 0 0 0.3 0.3 {}
T {net4 = NAND(clk, net1)} 720 635 0 0 0.3 0.3 {}
T {net1 = NAND(net2, net4)} 1160 635 0 0 0.3 0.3 {}
T {dff -- positive-edge D flip-flop from six NAND gates, drawn like the layout (klayout/dff.gds): row B on top, row A below} -120 -150 0 0 0.35 0.35 {}
T {Each gate: PMOS in parallel under the vdd rail, one straight gate line per P/N pair, the NMOS stack stepping down away from the output.} -120 -115 0 0 0.3 0.3 {}
T {Between the rows of transistors a channel with one track per net; nets that cross between the rows are joined by labels.} -120 -90 0 0 0.3 0.3 {}
N -100 0 40 0 {lab=vdd}
N 40 0 280 0 {lab=vdd}
N 280 0 480 0 {lab=vdd}
N 480 0 720 0 {lab=vdd}
N 720 0 920 0 {lab=vdd}
N 920 0 1160 0 {lab=vdd}
N 1160 0 1700 0 {lab=vdd}
N 280 40 280 70 {lab=vdd}
N 280 0 280 40 {lab=vdd}
N 320 70 320 220 {lab=net6}
N 320 220 320 360 {lab=net6}
N 170 360 280 360 {lab=gnd}
N 40 40 40 70 {lab=vdd}
N 40 0 40 40 {lab=vdd}
N 0 70 0 180 {lab=D}
N 0 180 0 480 {lab=D}
N 280 390 280 420 {lab=net9}
N 40 420 280 420 {lab=net9}
N 40 420 40 450 {lab=net9}
N 40 480 40 510 {lab=gnd}
N 40 510 40 550 {lab=gnd}
N 280 100 280 130 {lab=net2}
N 40 130 280 130 {lab=net2}
N 40 100 40 130 {lab=net2}
N 280 130 280 300 {lab=net2}
N 280 300 280 330 {lab=net2}
N 480 40 480 70 {lab=vdd}
N 480 0 480 40 {lab=vdd}
N 440 70 440 260 {lab=net4}
N 440 260 440 360 {lab=net4}
N 480 360 590 360 {lab=gnd}
N 720 40 720 70 {lab=vdd}
N 720 0 720 40 {lab=vdd}
N 760 70 760 180 {lab=net11}
N 760 180 760 480 {lab=net11}
N 480 390 480 420 {lab=net10}
N 480 420 720 420 {lab=net10}
N 720 420 720 450 {lab=net10}
N 720 480 720 510 {lab=gnd}
N 720 510 720 550 {lab=gnd}
N 480 100 480 130 {lab=Q}
N 480 130 720 130 {lab=Q}
N 720 100 720 130 {lab=Q}
N 480 130 480 260 {lab=Q}
N 480 260 480 330 {lab=Q}
N 1160 40 1160 70 {lab=vdd}
N 1160 0 1160 40 {lab=vdd}
N 1200 70 1200 260 {lab=Q}
N 1200 260 1200 360 {lab=Q}
N 1050 360 1160 360 {lab=gnd}
N 920 40 920 70 {lab=vdd}
N 920 0 920 40 {lab=vdd}
N 880 70 880 220 {lab=net6}
N 880 220 880 480 {lab=net6}
N 1160 390 1160 420 {lab=net12}
N 920 420 1160 420 {lab=net12}
N 920 420 920 450 {lab=net12}
N 920 480 920 510 {lab=gnd}
N 920 510 920 550 {lab=gnd}
N 1160 100 1160 130 {lab=net11}
N 920 130 1160 130 {lab=net11}
N 920 100 920 130 {lab=net11}
N 1160 130 1160 180 {lab=net11}
N 1160 180 1160 330 {lab=net11}
N -100 180 0 180 {lab=D}
N 760 180 1160 180 {lab=net11}
N 260 220 320 220 {lab=net6}
N 320 220 880 220 {lab=net6}
N 380 260 440 260 {lab=net4}
N 480 260 1200 260 {lab=Q}
N 1200 260 1700 260 {lab=Q}
N 280 300 340 300 {lab=net2}
N -100 550 40 550 {lab=gnd}
N 40 550 720 550 {lab=gnd}
N 720 550 920 550 {lab=gnd}
N 920 550 1700 550 {lab=gnd}
N -100 680 40 680 {lab=vdd}
N 40 680 280 680 {lab=vdd}
N 280 680 560 680 {lab=vdd}
N 560 680 760 680 {lab=vdd}
N 760 680 1000 680 {lab=vdd}
N 1000 680 1200 680 {lab=vdd}
N 1200 680 1440 680 {lab=vdd}
N 1440 680 1700 680 {lab=vdd}
N 40 720 40 750 {lab=vdd}
N 40 680 40 720 {lab=vdd}
N 0 750 0 900 {lab=net4}
N 0 900 0 1040 {lab=net4}
N 40 1040 150 1040 {lab=gnd}
N 280 720 280 750 {lab=vdd}
N 280 680 280 720 {lab=vdd}
N 320 750 320 860 {lab=clk}
N 320 860 320 1160 {lab=clk}
N 40 1070 40 1100 {lab=net7}
N 40 1100 280 1100 {lab=net7}
N 280 1100 280 1130 {lab=net7}
N 170 1160 280 1160 {lab=gnd}
N 560 720 560 750 {lab=vdd}
N 560 680 560 720 {lab=vdd}
N 600 750 600 940 {lab=net2}
N 600 940 600 1280 {lab=net2}
N 280 1190 280 1220 {lab=net8}
N 280 1220 560 1220 {lab=net8}
N 560 1220 560 1250 {lab=net8}
N 560 1280 560 1310 {lab=gnd}
N 560 1310 560 1350 {lab=gnd}
N 40 780 40 810 {lab=net6}
N 40 810 280 810 {lab=net6}
N 280 810 560 810 {lab=net6}
N 560 780 560 810 {lab=net6}
N 280 780 280 810 {lab=net6}
N 40 810 40 980 {lab=net6}
N 40 980 40 1010 {lab=net6}
N 1000 720 1000 750 {lab=vdd}
N 1000 680 1000 720 {lab=vdd}
N 1040 750 1040 980 {lab=net1}
N 1040 980 1040 1040 {lab=net1}
N 890 1040 1000 1040 {lab=gnd}
N 760 720 760 750 {lab=vdd}
N 760 680 760 720 {lab=vdd}
N 720 750 720 860 {lab=clk}
N 720 860 720 1160 {lab=clk}
N 1000 1070 1000 1100 {lab=net5}
N 760 1100 1000 1100 {lab=net5}
N 760 1100 760 1130 {lab=net5}
N 760 1160 760 1190 {lab=gnd}
N 760 1190 760 1350 {lab=gnd}
N 1000 780 1000 810 {lab=net4}
N 760 810 1000 810 {lab=net4}
N 760 780 760 810 {lab=net4}
N 1000 810 1000 900 {lab=net4}
N 1000 900 1000 1010 {lab=net4}
N 1200 720 1200 750 {lab=vdd}
N 1200 680 1200 720 {lab=vdd}
N 1160 750 1160 940 {lab=net2}
N 1160 940 1160 1040 {lab=net2}
N 1200 1040 1310 1040 {lab=gnd}
N 1440 720 1440 750 {lab=vdd}
N 1440 680 1440 720 {lab=vdd}
N 1480 750 1480 900 {lab=net4}
N 1480 900 1480 1160 {lab=net4}
N 1200 1070 1200 1100 {lab=net3}
N 1200 1100 1440 1100 {lab=net3}
N 1440 1100 1440 1130 {lab=net3}
N 1440 1160 1440 1190 {lab=gnd}
N 1440 1190 1440 1350 {lab=gnd}
N 1200 780 1200 810 {lab=net1}
N 1200 810 1440 810 {lab=net1}
N 1440 780 1440 810 {lab=net1}
N 1200 810 1200 980 {lab=net1}
N 1200 980 1200 1010 {lab=net1}
N -100 860 320 860 {lab=clk}
N 320 860 720 860 {lab=clk}
N 0 900 1000 900 {lab=net4}
N 1000 900 1480 900 {lab=net4}
N 1480 900 1540 900 {lab=net4}
N 540 940 600 940 {lab=net2}
N 600 940 1160 940 {lab=net2}
N 1040 980 1200 980 {lab=net1}
N 40 980 100 980 {lab=net6}
N -100 1350 560 1350 {lab=gnd}
N 560 1350 760 1350 {lab=gnd}
N 760 1350 1440 1350 {lab=gnd}
N 1440 1350 1700 1350 {lab=gnd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 1040 0 0 {name=MM2
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 1020 1040 0 1 {name=MM4
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 1460 1160 0 1 {name=MM5
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 740 750 0 0 {name=MM6
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 740 1160 0 0 {name=MM7
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1020 750 0 1 {name=MM8
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 20 1040 0 0 {name=MM9
l=0.13u
w=0.9u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 300 1160 0 1 {name=MM10
l=0.13u
w=0.9u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 20 750 0 0 {name=MM11
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 580 1280 0 1 {name=MM12
l=0.13u
w=0.9u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 300 750 0 1 {name=MM13
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 580 750 0 1 {name=MM14
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 300 360 0 1 {name=MM15
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 750 0 0 {name=MM1
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1460 750 0 1 {name=MM3
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 20 70 0 0 {name=MM16
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 20 480 0 0 {name=MM17
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 300 70 0 1 {name=MM18
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 460 360 0 0 {name=MM19
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 740 70 0 1 {name=MM20
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 740 480 0 1 {name=MM21
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 460 70 0 0 {name=MM22
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 1180 360 0 1 {name=MM23
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 900 70 0 0 {name=MM24
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} 900 480 0 0 {name=MM25
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 1180 70 0 1 {name=MM26
l=0.13u
w=0.6u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {lab_pin.sym} 170 360 0 0 {name=l1 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 590 360 2 0 {name=l2 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 1050 360 0 0 {name=l3 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 260 220 0 0 {name=l4 sig_type=std_logic lab=net6}
C {lab_pin.sym} 380 260 0 0 {name=l5 sig_type=std_logic lab=net4}
C {lab_pin.sym} 340 300 2 0 {name=l6 sig_type=std_logic lab=net2}
C {lab_pin.sym} 150 1040 2 0 {name=l7 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 170 1160 0 0 {name=l8 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 890 1040 0 0 {name=l9 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 1310 1040 2 0 {name=l10 sig_type=std_logic lab=gnd}
C {lab_pin.sym} 1540 900 2 0 {name=l11 sig_type=std_logic lab=net4}
C {lab_pin.sym} 540 940 0 0 {name=l12 sig_type=std_logic lab=net2}
C {lab_pin.sym} 100 980 2 0 {name=l13 sig_type=std_logic lab=net6}
C {lab_pin.sym} 1700 680 2 0 {name=l14 sig_type=std_logic lab=vdd}
C {lab_pin.sym} 1700 1350 2 0 {name=l15 sig_type=std_logic lab=gnd}
C {lab_wire.sym} 1320 810 0 0 {name=l16 sig_type=std_logic lab=net1}
C {lab_wire.sym} 600 420 0 0 {name=l17 sig_type=std_logic lab=net10}
C {lab_wire.sym} 960 180 0 0 {name=l18 sig_type=std_logic lab=net11}
C {lab_wire.sym} 1040 420 0 0 {name=l19 sig_type=std_logic lab=net12}
C {lab_wire.sym} 1320 1100 0 0 {name=l20 sig_type=std_logic lab=net3}
C {lab_wire.sym} 880 1100 0 0 {name=l21 sig_type=std_logic lab=net5}
C {lab_wire.sym} 160 1100 0 0 {name=l22 sig_type=std_logic lab=net7}
C {lab_wire.sym} 420 1220 0 0 {name=l23 sig_type=std_logic lab=net8}
C {lab_wire.sym} 160 420 0 0 {name=l24 sig_type=std_logic lab=net9}
C {ipin.sym} -100 180 0 0 {name=p0 lab=D}
C {opin.sym} 1700 260 0 0 {name=p1 lab=Q}
C {ipin.sym} -100 860 0 0 {name=p2 lab=clk}
C {iopin.sym} 1700 0 0 0 {name=p3 lab=vdd}
C {iopin.sym} 1700 550 0 0 {name=p4 lab=gnd}
