# IHP SG13G2 SRAM Configuration
# 4 Kbyte: 1024 words x 32 bits, write_size=8, 1 RW port

word_size = 32
num_words = 1024
write_size = 8


num_rw_ports = 1
num_r_ports = 0
num_w_ports = 0

tech_name = "ihp"
nominal_corner_only = True
process_corners = ["TT"]
supply_voltages = [1.2]
temperatures = [25]

route_supplies = True
check_lvsdrc = True
check_lvs = False
use_nix = False

output_name = "sram_{0}rw{1}r{2}w_{3}_{4}_{5}".format(num_rw_ports,
                                                      num_r_ports,
                                                      num_w_ports,
                                                      word_size,
                                                      num_words,
                                                      tech_name)
output_path = "macro/{}".format(output_name)

# sram_char.py: s_en0 is a top-level net (a bank port), so ngspice names it at the top
sen_format = "X{name}{hier_sep}s_en"
