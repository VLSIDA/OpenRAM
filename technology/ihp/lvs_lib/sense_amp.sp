* sense_amp (LVS netlist, M devices) -- netlisted from sense_amp.sch by check.sh
.subckt sense_amp bl br dout en vdd gnd
MP5 bl en q vdd sg13_lv_pmos w=0.8u l=0.13u ng=1
MP1 q qb vdd vdd sg13_lv_pmos w=0.8u l=0.26u ng=1
MP2 qb q vdd vdd sg13_lv_pmos w=0.8u l=0.26u ng=1
MP6 br en qb vdd sg13_lv_pmos w=0.8u l=0.13u ng=1
MN1 q qb tail gnd sg13_lv_nmos w=2u l=0.26u ng=1
MN2 qb q tail gnd sg13_lv_nmos w=2u l=0.26u ng=1
MN5 tail en gnd gnd sg13_lv_nmos w=1u l=0.13u ng=2
MP8 vdd q vdd vdd sg13_lv_pmos w=1u l=0.13u ng=1
MP7 dout qb vdd vdd sg13_lv_pmos w=1u l=0.13u ng=1
MN7 gnd q gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
MN6 dout qb gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
.ends
