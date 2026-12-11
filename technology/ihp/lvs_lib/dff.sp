* dff (LVS netlist, M devices) -- netlisted from dff.sch by check.sh
.subckt dff D Q clk vdd gnd
MM2 net1 net2 net3 gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM4 net4 net1 net5 gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM5 net3 net4 gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM6 net4 clk vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM7 net5 clk gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM8 net4 net1 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM9 net6 net4 net7 gnd sg13_lv_nmos w=0.9u l=0.13u ng=1
MM10 net7 clk net8 gnd sg13_lv_nmos w=0.9u l=0.13u ng=1
MM11 net6 net4 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM12 net8 net2 gnd gnd sg13_lv_nmos w=0.9u l=0.13u ng=1
MM13 net6 clk vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM14 net6 net2 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM15 net2 net6 net9 gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM1 net1 net2 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM3 net1 net4 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM16 net2 D vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM17 net9 D gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM18 net2 net6 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM19 Q net4 net10 gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM20 Q net11 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM21 net10 net11 gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM22 Q net4 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM23 net11 Q net12 gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM24 net11 net6 vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
MM25 net12 net6 gnd gnd sg13_lv_nmos w=0.6u l=0.13u ng=1
MM26 net11 Q vdd vdd sg13_lv_pmos w=0.6u l=0.13u ng=1
.ends
