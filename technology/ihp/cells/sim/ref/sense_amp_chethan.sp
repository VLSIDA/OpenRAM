** sch_path: layouts_by_chethan/xschem/sense_amp.sch
.subckt sense_amp bl br dout en vdd gnd
*.PININFO bl:I br:I dout:O en:I vdd:B gnd:B
XM7 dout tmp vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
XM2 net1 net1 vdd vdd sg13_lv_pmos w=1.2u l=0.13u ng=1
XM1 net1 br net2 gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XM3 tmp bl net2 gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XM5 net2 en gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XM4 tmp net1 vdd vdd sg13_lv_pmos w=1.2u l=0.13u ng=1
XM6 dout tmp gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
.ends
