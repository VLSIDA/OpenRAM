* nand2_dec (LVS netlist, M devices) -- netlisted from nand2_dec.sch by check.sh
.subckt nand2_dec A B Y VDD GND
MM2 Y A net1 GND sg13_lv_nmos w=0.6u l=0.13u ng=1
MM3 Y B VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
MM5 net1 B GND GND sg13_lv_nmos w=0.6u l=0.13u ng=1
MM1 Y A VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
.ends
