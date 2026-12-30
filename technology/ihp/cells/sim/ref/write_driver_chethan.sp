** sch_path: layouts_by_chethan/write_driver/xschem/write_driver.sch
.subckt write_driver din bl br en vdd gnd
*.PININFO din:I bl:O br:O en:I vdd:B gnd:B
XMM18 net7 din gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM19 net3 en vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM20 net3 net1 vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM21 net3 en net6 gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM22 net6 net1 gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM23 bl net4 gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
XMM24 br net5 gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
XMM7 net1 din vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM1 net4 net2 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM2 net4 net2 gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM3 net5 net3 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM4 net5 net3 gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM6 net1 din gnd gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM15 net2 en vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM16 net2 din vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM17 net2 en net7 gnd sg13_lv_nmos w=0.3u l=0.13u ng=1
.ends
