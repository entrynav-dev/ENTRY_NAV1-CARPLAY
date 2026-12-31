#!/bin/sh
# Auto-restore the stock HMI after a test run.  Armed with a timeout in
# seconds; write /tmp/carplay130-sw/watchdog.cancel to disarm.  The script
# stops only the test daemon, removes only the CarPlay plugin directory that
# points at /tmp/carplay130-sw, restarts HMI, and removes only firewall rules
# whose markers were created by the test runner.
SECS="$1"
LOG=/tmp/carplay130-sw/watchdog.log
CANCEL=/tmp/carplay130-sw/watchdog.cancel
PLUGIN=/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay
EXIT=/tmp/carplay130-sw/exit-request
[ -n "$SECS" ] || SECS=180
i=0
echo "[$(date)] watchdog armed secs=$SECS"
while [ "$i" -lt "$SECS" ]; do
  if [ -f "$CANCEL" ]; then
    echo "[$(date)] watchdog cancelled"
    exit 0
  fi
  if [ -f "$EXIT" ]; then
    echo "[$(date)] watchdog exit requested"
    break
  fi
  sleep 1
  i=$((i+1))
done
if [ "$i" -ge "$SECS" ]; then
  echo "[$(date)] watchdog timeout firing"
else
  echo "[$(date)] watchdog firing"
fi

# Stop only the exact test daemon command.
for d in /proc/[0-9]*; do
  [ -r "$d/cmdline" ] || continue
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null)
  case "$c" in
    "./entrynav_carplayd_entrynav.alloc4m "*|"/tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m "*)
      P=${d#/proc/}
      echo "[$(date)] stop daemon pid=$P"
      kill -TERM "$P" 2>/dev/null || true
      ;;
  esac
done
sleep 2
for d in /proc/[0-9]*; do
  [ -r "$d/cmdline" ] || continue
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null)
  case "$c" in
    "./entrynav_carplayd_entrynav.alloc4m "*|"/tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m "*)
      echo "[$(date)] kill daemon pid=${d#/proc/}"
      kill -KILL "${d#/proc/}" 2>/dev/null || true
      ;;
  esac
done

# Also stop the optional diagnostic proxy, if running.
for d in /proc/[0-9]*; do
  [ -r "$d/cmdline" ] || continue
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null)
  case "$c" in
    "/tmp/carplay130-sw/rhmi_proxy "*|"/tmp/carplay130-sw/vmost_bridge "*|"./vmost_bridge "*)
      kill -TERM "${d#/proc/}" 2>/dev/null || true
      ;;
  esac
done

# Clean any surviving helper process whose comm is h264sb.
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  if [ "$c" = h264sb ]; then
    kill -TERM "${d#/proc/}" 2>/dev/null || true
  fi
done

# Remove only the plugin directory installed by this test.
if [ -d "$PLUGIN" ]; then
  if [ -f /tmp/carplay130-sw/plugin_installed ] || \
     grep -q '/tmp/carplay130-sw/libEntryNavCarPlay.so' "$PLUGIN/EntryNavCarPlay.manifest" 2>/dev/null; then
    DEST="/tmp/EntryNavCarPlay.disabled.$(date +%s)"
    if [ -e "$DEST" ]; then
      echo "[$(date)] destination exists: $DEST"
    elif mv "$PLUGIN" "$DEST"; then
      echo "[$(date)] plugin moved to $DEST"
      rm -f /tmp/carplay130-sw/plugin_installed
    else
      echo "[$(date)] plugin move failed"
    fi
  else
    echo "[$(date)] plugin dir is not ours; leaving it"
  fi
fi

# If the plugin that captured the HMI is gone, restart the HMI.
if [ ! -d "$PLUGIN" ]; then
  systemctl restart HMI.service
  echo "[$(date)] HMI restart rc=$?"
  i=0
  while [ "$i" -lt 40 ]; do
    st=$(systemctl is-active HMI.service 2>&1)
    [ "$st" = active ] && break
    sleep 1
    i=$((i+1))
  done
  echo "[$(date)] HMI_STATE=$(systemctl is-active HMI.service 2>&1) WAIT=$i"
else
  echo "[$(date)] WARNING: plugin dir still present; HMI not restarted"
fi

# Remove only firewall rules that the test runner marked as its own.
if [ -f /tmp/carplay130-sw/fw_input_added ]; then
  ip6tables -D INPUT -i usb0 -j ACCEPT 2>/dev/null && rm -f /tmp/carplay130-sw/fw_input_added && echo "[$(date)] fw input removed"
fi
if [ -f /tmp/carplay130-sw/fw_output_added ]; then
  ip6tables -D OUTPUT -o usb0 -j ACCEPT 2>/dev/null && rm -f /tmp/carplay130-sw/fw_output_added && echo "[$(date)] fw output removed"
fi
rm -f /tmp/carplay130-sw/daemon.pid /tmp/carplay130-sw/exit-request
echo "[$(date)] WATCHDOG_DONE"
