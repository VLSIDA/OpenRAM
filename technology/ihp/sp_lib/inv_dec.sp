* inv_dec (simulation netlist, X devices) -- netlisted from inv_dec.sch by check.sh
.subckt inv_dec A Y VDD GND
XMM2 Y A GND GND sg13_lv_nmos w=0.3u l=0.13u ng=1
XMM1 Y A VDD VDD sg13_lv_pmos w=0.6u l=0.13u ng=1
.ends
