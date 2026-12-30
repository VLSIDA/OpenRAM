* dummy_cell_1rw (simulation netlist, X devices) -- netlisted from dummy_cell_1rw.sch by check.sh
.subckt dummy_cell_1rw bl br wl vdd gnd
XMM5 q wl bl_noconn gnd sg13_lv_nmos w=0.35u l=0.13u ng=1
XMM1 q qb gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
XMM2 q qb vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM3 qb q gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
XMM4 qb q vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM6 br_noconn wl qb gnd sg13_lv_nmos w=0.35u l=0.13u ng=1
.ends
