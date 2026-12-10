#!/usr/bin/env bash
# Completed from the Codyssey monitor.sh skeleton.
set -u
export PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C
AGENT_HOME=/home/agent-admin/agent-app
LOG_FILE=/var/log/agent-app/monitor.log
WARN_FILE=/var/log/agent-app/monitor-warn.log
PORT=15034
CPU_LIMIT=20
MEM_LIMIT=10
DISK_LIMIT=80
MAX_BYTES=10000000

PID="" CPU="" MEM="" DISK=""

check_process() {
    local binary
    case "$(uname -m)" in
        x86_64) binary=agent-app-linux-x86 ;;
        aarch64|arm64) binary=agent-app-linux-arm64 ;;
        *) return 1 ;;
    esac
    PID=$(pgrep -u agent-admin -of "^$AGENT_HOME/$binary([[:space:]]|$)")
}

check_port() {
    local listeners
    listeners=$(ss -Hltn "sport = :$PORT") && [[ -n $listeners ]]
}

check_firewall() {
    local status
    status=$(sudo -n /usr/sbin/ufw status 2>/dev/null) &&
        [[ $status == 'Status: active'* ]]
}

cpu_ticks() {
    local label user nice system idle wait irq softirq steal rest
    read -r label user nice system idle wait irq softirq steal rest < /proc/stat
    [[ $label == cpu ]] || return 1
    printf '%s %s\n' "$((user + nice + system + idle + wait + irq + softirq + steal))" "$((idle + wait))"
}

collect_usage() {
    local a_total a_idle b_total b_idle delta
    read -r a_total a_idle < <(cpu_ticks) || return 1
    sleep 1
    read -r b_total b_idle < <(cpu_ticks) || return 1
    delta=$((b_total - a_total))
    ((delta > 0)) || return 1
    CPU=$((100 * (delta - b_idle + a_idle) / delta))
    MEM=$(awk '/^MemTotal:/ { t=$2 } /^MemAvailable:/ { a=$2 }
       END { if (t>0 && a>0) printf "%d", 100*(t-a)/t; else exit 1 }' /proc/meminfo) || return 1
    DISK=$(df -P / | awk 'NR==2 { sub(/%/, "", $5); print $5 }')
    [[ $CPU =~ ^[0-9]+$ && $MEM =~ ^[0-9]+$ && $DISK =~ ^[0-9]+$ ]]
}

warn() {
    printf '[WARNING] %s\n' "$*" >&2
    printf '[%s] [WARNING] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$WARN_FILE"
}

write_log() {
    local file=$1 line=$2 current=0 n
    exec 9>"$file.lock" || return 1
    flock -x 9 || return 1
    if [[ -f $file ]]; then
        current=$(stat -c '%s' "$file") || return 1
    fi
    if ((current + ${#line} + 1 > MAX_BYTES)); then
        for ((n=8;n>=1;n--)); do
            if [[ -f $file.$n ]]; then
                mv -f "$file.$n" "$file.$((n+1))" || return 1
            fi
        done
        mv -f "$file" "$file.1" || return 1
    fi
    printf '%s\n' "$line" >> "$file"
}

if ! check_process; then
    warn 'agent process not found'
    exit 1
fi
if ! check_port; then
    warn "port $PORT is not listening"
    exit 1
fi
if ! check_firewall; then
    warn 'firewall is inactive or its status cannot be read'
fi
if ! collect_usage; then
    warn 'system resource collection failed'
    exit 1
fi
if ((CPU > CPU_LIMIT)); then warn "CPU $CPU% exceeds $CPU_LIMIT%"; fi
if ((MEM > MEM_LIMIT)); then warn "memory $MEM% exceeds $MEM_LIMIT%"; fi
if ((DISK > DISK_LIMIT)); then warn "root disk $DISK% exceeds $DISK_LIMIT%"; fi

printf -v line '[%s] PID:%s CPU:%s%% MEM:%s%% DISK_USED:%s%%' \
    "$(date '+%Y-%m-%d %H:%M:%S')" "$PID" "$CPU" "$MEM" "$DISK"
write_log "$LOG_FILE" "$line"
