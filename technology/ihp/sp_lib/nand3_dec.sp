* nand3_dec (simulation netlist, X devices) -- netlisted from nand3_dec.sch by check.sh
.subckt nand3_dec A B C Y VDD GND
XMM1 Y A VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM2 Y B VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM3 Y C VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
XMM4A Y A net1 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
XMM5A net1 B net2 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
XMM6A net2 C GND GND sg13_lv_nmos w=0.45u l=0.13u ng=1
XMM4B Y A net3 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
XMM5B net3 B net4 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
XMM6B net4 C GND GND sg13_lv_nmos w=0.45u l=0.13u ng=1
.ends
