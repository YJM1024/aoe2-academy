#!/bin/bash
# prints free MB, inactive+free GB, pressure level
VM=$(vm_stat); PS=16384
PG=$(sysctl -n vm.pagesize 2>/dev/null || echo 16384)
free=$(echo "$VM" | awk -v ps=$PG '/Pages free/{gsub(/\./,"",$3); print int($3*ps/1048576)}')
inact=$(echo "$VM" | awk -v ps=$PG '/Pages inactive/{gsub(/\./,"",$3); print int($3*ps/1048576)}')
spec=$(echo "$VM" | awk -v ps=$PG '/Pages speculative/{gsub(/\./,"",$3); print int($3*ps/1048576)}')
lvl=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo NA)
echo "free_MB=$free inactive_MB=$inact spec_MB=$spec free+inactive_GB=$(echo "scale=2; ($free+$inact)/1024" | bc) pressure_level=$lvl"
