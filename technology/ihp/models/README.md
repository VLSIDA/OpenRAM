# IHP SG13G2 SPICE Models

This directory contains SPICE models for IHP SG13G2 130nm BiCMOS technology.

## Files

- `sg13g2_moslv_mod.lib` - Low-voltage MOS transistor models (sg13_lv_nmos, sg13_lv_pmos)
- `cornerMOSlv.lib` - Corner library with TT, FF, SS, SF, FS corners

## Usage

Models are referenced in tech.py using corner sections:
- TT (Typical-Typical): `.LIB mos_tt`
- FF (Fast-Fast): `.LIB mos_ff`
- SS (Slow-Slow): `.LIB mos_ss`
- SF (Slow NMOS, Fast PMOS): `.LIB mos_sf`
- FS (Fast NMOS, Slow PMOS): `.LIB mos_fs`

## Source

Models copied from IHP-Open-PDK:
`IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/`

## License

Apache License 2.0 (see IHP-Open-PDK for full license)
