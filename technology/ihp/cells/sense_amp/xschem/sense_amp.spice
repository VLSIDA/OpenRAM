* sense_amp (simulation netlist, X devices) -- netlisted from sense_amp.sch by check.sh
.subckt sense_amp bl br dout en vdd gnd
XMP5 bl en q vdd sg13_lv_pmos w=0.8u l=0.13u ng=1
XMP1 q qb vdd vdd sg13_lv_pmos w=0.8u l=0.26u ng=1
XMP2 qb q vdd vdd sg13_lv_pmos w=0.8u l=0.26u ng=1
XMP6 br en qb vdd sg13_lv_pmos w=0.8u l=0.13u ng=1
XMN1 q qb tail gnd sg13_lv_nmos w=2u l=0.26u ng=1
XMN2 qb q tail gnd sg13_lv_nmos w=2u l=0.26u ng=1
XMN5 tail en gnd gnd sg13_lv_nmos w=1u l=0.13u ng=2
XMP8 vdd q vdd vdd sg13_lv_pmos w=1u l=0.13u ng=1
XMP7 dout qb vdd vdd sg13_lv_pmos w=1u l=0.13u ng=1
XMN7 gnd q gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
XMN6 dout qb gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1
.ends
