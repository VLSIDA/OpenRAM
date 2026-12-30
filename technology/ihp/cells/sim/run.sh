#!/usr/bin/env bash
# Re-run the sizing evidence for the cells in this directory against the original
# ones (Chethan Ravish's thesis cells; their netlists are kept in sim/ref/).
#
#   sim/run.sh            -> results in sim/out/, summary on stdout and in sim/results.txt
#
# Needs ngspice; PDK as everywhere else (IHP_PDK_ROOT -> PDK_ROOT -> ~/IHP-Open-PDK).
# Netlists are the X-prefixed simulation netlists; cells are typical corner, 1.2 V.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
pdk="${IHP_PDK_ROOT:-${PDK_ROOT:-$HOME/IHP-Open-PDK}}"
ng="$pdk/ihp-sg13g2/libs.tech/ngspice"
ref="$here/ref"
out="$here/out"; rm -rf "$out"; mkdir -p "$out"; cd "$out"
cat > .spiceinit <<EOT
set ngbehavior=hsa
set ng_nomodcheck
set num_threads=1
setcs sourcepath = ( \$sourcepath $ng/models )
osdi '$ng/osdi/psp103.osdi'
osdi '$ng/osdi/psp103_nqs.osdi'
EOT
mm() { sed -E '/^X/ s/$/ mm_ok=1/' "$1"; }      # enable mismatch on every device
cp "$here/../sense_amp/xschem/sense_amp.spice" sa_new.sp
cp "$ref/sense_amp_chethan.sp" sa_old.sp
mm sa_new.sp > sa_new_mm.sp; mm sa_old.sp > sa_old_mm.sp
cp "$here/../write_driver/xschem/write_driver.spice" wd_new.sp
cp "$ref/write_driver_chethan.sp" wd_old.sp
cp "$here/../cell_1rw/xschem/cell_1rw.spice" cell.sp
# jobs run in parallel, one thread each (ngspice's default is one thread per core)
run() { ngspice -b "$1" > "${1%.cir}.log" 2>&1 & }

# ---- sense amp: en -> dout delay (+50 mV split) and Monte-Carlo error rate -------
N_MC=1000
for v in new old; do
  for dv in 0.02 0.03; do
    sed -e "s/@LIB@/mos_tt_mismatch/" -e "s/@INC@/sa_${v}_mm.sp/" -e "s/@DV@/$dv/" \
        -e "s/@N@/$N_MC/" "$here/tb_sense_amp.cir" > sa_${v}_$dv.cir
    run sa_${v}_$dv.cir
  done
  sed -e "s/@LIB@/mos_tt/" -e "s/@INC@/sa_$v.sp/" -e "s/@DV@/0.05/" -e "s/@N@/1/" \
      "$here/tb_sense_amp.cir" > sa_${v}_nom.cir
  run sa_${v}_nom.cir
done

# ---- write driver: write 0 and 1 into a bitcell on a 128-row bitline ----------
for v in new old; do
  for d in 0 1; do
    sed -e "s/@INC@/wd_$v.sp/" -e "s/@DIN@/$d/" "$here/tb_write.cir" > w_${v}_$d.cir
    run w_${v}_$d.cir
  done
done

# ---- write with the write driver, read back with the sense amp ----------------
for v in new old; do
  for d in 0 1; do
    sed -e "s/@WD@/wd_$v.sp/" -e "s/@SA@/sa_$v.sp/" -e "s/@DIN@/$d/" \
        "$here/tb_readback.cir" > rb_${v}_$d.cir
    run rb_${v}_$d.cir
  done
done

wait

{
echo "sense amp, en->dout delay at +50 mV split (bitline 2k/50f, dout 10 fF), typical:"
for v in new old; do
  awk -v v=$v '/^RES/{printf "  %-4s %6.0f ps   supply current while enabled %5.1f uA\n", v, $3*1e12, -$4*1e6}' sa_${v}_nom.log
done
echo "sense amp, wrong decisions out of $N_MC Monte-Carlo samples (mismatch):"
for v in new old; do
  for dv in 0.02 0.03; do
    awk -v v=$v -v dv=$dv '/^RES/{n++; if ($2 < 0.6) f++} END{printf "  %-4s split %4.0f mV: %3d / %d wrong\n", v, dv*1000, f, n}' sa_${v}_$dv.log
  done
done
echo "write driver, 128-row bitline (100 fF): stored q after the write, en -> q flip time:"
for v in new old; do
  for d in 0 1; do
    awk -v v=$v -v d=$d '/^RES/{q=($2>0.6)?1:0; t=($3=="")?"   -":sprintf("%4.0f ps",$3*1e12);
         printf "  %-4s din=%d -> q=%d  %s%s\n", v, d, q, t, (q==d)?"":"   <-- wrong value"}' w_${v}_$d.log
  done
done
echo "write then read back through the sense amp (dout should equal din):"
for v in new old; do
  for d in 0 1; do
    awk -v v=$v -v d=$d '/^RES/{o=($2>0.6)?1:0; printf "  %-4s din=%d -> dout=%d%s\n", v, d, o, (o==d)?"":"   <-- wrong"}' rb_${v}_$d.log
  done
done
} | tee "$here/results.txt"
