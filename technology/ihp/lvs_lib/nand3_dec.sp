* nand3_dec (LVS netlist, M devices) -- netlisted from nand3_dec.sch by check.sh
.subckt nand3_dec A B C Y VDD GND
MM1 Y A VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
MM2 Y B VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
MM3 Y C VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
MM4A Y A net1 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
MM5A net1 B net2 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
MM6A net2 C GND GND sg13_lv_nmos w=0.45u l=0.13u ng=1
MM4B Y A net3 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
MM5B net3 B net4 GND sg13_lv_nmos w=0.45u l=0.13u ng=1
MM6B net4 C GND GND sg13_lv_nmos w=0.45u l=0.13u ng=1
.ends
