#!/bin/bash
# refine_F2 render chain (detached; Dec 12 2026). Renders f2_final.blend in plain frame-range jobs through the GPU queue, split with
# the second Mac (tools/gpuq.sh --split), then finishes every landed chunk into build/cut2/seg/F2 (f2_comp.py: the 2D pieces).
# Resumable: rerun it; frames already in frames/final are skipped (Blender no-overwrite) and finished chunks are skipped here.
# Gate: no job is submitted before NOTBEFORE (HHMM, default 1700: the queue is Cut 2's until then), unless work/F2/GO_NOW exists.
# Stop: touch work/F2/CHAIN_STOP. Log: build/cut2/logs/refine_F2.log. Writes build/cut2/refine_F2_DONE when 5237-5930 are all in seg/F2.
cd ~/Projects/deadletter-studio || exit 1
FILM=songs/algorithm-bleeds-ultraviolet; C2=$FILM/build/cut2; F2=$C2/work/F2
BL=/Applications/Blender.app/Contents/MacOS/Blender; BLEND=$PWD/$F2/f2_final.blend; OUTD=$PWD/$F2/frames/final; SEG=$C2/seg/F2
LOG=$C2/logs/refine_F2.log; PY=.venv/bin/python3
mkdir -p $OUTD $SEG $C2/logs $F2/logs _run
echo $$ > _run/cut2_refine_F2.pid
log() { echo "[F2chain $(date '+%m-%d %T')] $*" >> $LOG; }
CHUNKS=${CHUNKS:-"5237-5292 5312-5360 5361-5410 5411-5460 5461-5505 5506-5550 5551-5590 5591-5630 5631-5680 5681-5730 5731-5780 5781-5830 5831-5880 5881-5930"}
STALL=${STALL:-900}
log "chain start (pid $$), not before ${NOTBEFORE:-1700}, chunks: $CHUNKS"
while [ "$(date +%H%M)" -lt "${NOTBEFORE:-1700}" ] && [ ! -f $F2/GO_NOW ]; do
  [ -f $F2/CHAIN_STOP ] && { log "CHAIN_STOP"; exit 0; }
  sleep 60
done
log "gate open"
missing() { local a=$1 b=$2 f; for f in $(seq $a $b); do [ -s $OUTD/$(printf %05d $f).jpg ] || { echo $f; return; }; done; }
run_chunk() { # a b try
  local a=$1 b=$2 name=f2_$1 jl=$F2/logs/chain_$1_$3.log
  COLLIDE_STEP=${COLLIDE_STEP:-10} tools/gpuq.sh --split "$name" $BL -b $BLEND --python $PWD/$F2/s_f2.py -s $a -e $b -a -- $OUTD > $jl 2>&1 &
  local GP=$! last="" t=$(date +%s) L=""
  while kill -0 $GP 2>/dev/null; do
    sleep 30
    [ -n "$L" ] || L=$(grep -o "logs/gpuq/[^ ]*\.log" $jl | head -1)
    if [ -n "$L" ] && [ -f "$L" ]; then
      s=$(stat -f %z "$L"); [ "$s" != "$last" ] && { last=$s; t=$(date +%s); }
      if [ $(( $(date +%s) - t )) -ge $STALL ]; then
        for bp in $(pgrep -f "^$BL -b $BLEND --python"); do log "WATCHDOG: $L silent ${STALL}s, stopping our local Blender $bp"; kill $bp; done
        t=$(date +%s)
      fi
    fi
  done
  wait $GP; return $?
}
for c in $CHUNKS; do
  [ -f $F2/CHAIN_STOP ] && { log "CHAIN_STOP"; exit 0; }
  a=${c%-*}; b=${c#*-}
  for try in 1 2 3; do
    m=$(missing $a $b); [ -z "$m" ] && break
    log "chunk $c try $try (first missing $m)"; t0=$(date +%s)
    run_chunk $a $b $try; rc=$?
    log "chunk $c try $try rc=$rc in $(( ($(date +%s) - t0) / 60 )) min; $(ls $OUTD | awk -v a=$a -v b=$b '{f=substr($0,1,5)+0; if (f>=a && f<=b) n++} END {print n+0}') frames on disk"
  done
  m=$(missing $a $b); [ -n "$m" ] && log "chunk $c STILL MISSING from $m after 3 tries (left as a gap; rerun the chain)"
  $PY $F2/f2_comp.py $OUTD --only $c >> $LOG 2>&1
  [ $a -le 5312 ] && [ $b -ge 5312 ] && $PY $F2/f2_comp.py $OUTD --only 5293-5311 >> $LOG 2>&1
done
# the M join last (M's own cut 2 frame 5236 may have landed by now)
$PY $F2/f2_comp.py $OUTD --only 5237-5249 >> $LOG 2>&1
$PY $F2/check_f2.py >> $LOG 2>&1 && { touch $C2/refine_F2_DONE; log "ALL 5237-5930 in seg/F2: refine_F2_DONE"; } || log "check failed: see above (rerun the chain to fill gaps)"
