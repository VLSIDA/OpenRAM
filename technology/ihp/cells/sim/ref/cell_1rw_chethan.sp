** sch_path: layouts_by_chethan/6T_cell/xschem/cell_1rw.sch
.subckt cell_1rw bl br wl vdd gnd
*.PININFO bl:I br:I wl:I vdd:B gnd:B
XMM6 br wl qb gnd sg13_lv_nmos w=0.35u l=0.13u ng=1
XMM4 qb q vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM1 q qb gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
XMM2 q qb vdd vdd sg13_lv_pmos w=0.3u l=0.13u ng=1
XMM5 q wl bl gnd sg13_lv_nmos w=0.35u l=0.13u ng=1
XMM3 qb q gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
.ends
