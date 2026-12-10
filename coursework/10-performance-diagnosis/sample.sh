#!/usr/bin/env bash
# Observe a supplied Codyssey workload in an isolated Ubuntu container.
set -euo pipefail
if [[ ! -e /.dockerenv || $# -ne 4 ]]; then
    echo "Usage inside a fresh container: sample.sh MEMORY_LIMIT CPU_MAX_OCCUPY MULTI_THREAD_ENABLE SECONDS" >&2
    exit 2
fi
export LC_ALL=C
groupadd agent-core
useradd --create-home --gid agent-core --shell /bin/bash agent-admin
home=/home/agent-admin/agent-app
install -d -o agent-admin -g agent-core -m 750 "$home" "$home/upload_files" "$home/api_keys" "$home/logs"
install -m 750 -o agent-admin -g agent-core /inputs/agent-app-leak "$home/agent-app-leak"
printf '%s\n' 'agent_api_key_test' > "$home/api_keys/secret.key"
chown agent-admin:agent-core "$home/api_keys/secret.key"
chmod 640 "$home/api_keys/secret.key"
printf 'MEMORY_LIMIT=%s CPU_MAX_OCCUPY=%s MULTI_THREAD_ENABLE=%s sampling=%ss\n' "$1" "$2" "$3" "$4"
printf 'sec pid tid cpu_percent rss_KiB state wait_channel executable\n'
runuser -u agent-admin -- env AGENT_HOME="$home" AGENT_PORT=15034 \
    AGENT_UPLOAD_DIR="$home/upload_files" AGENT_KEY_PATH="$home/api_keys" AGENT_LOG_DIR="$home/logs" \
    MEMORY_LIMIT="$1" CPU_MAX_OCCUPY="$2" MULTI_THREAD_ENABLE="$3" \
    "$home/agent-app-leak" > /tmp/agent-app-leak.log 2>&1 &
wrapper=$!
for ((sec=1; sec<=$4; sec++)); do
    sleep 1
    if ! kill -0 "$wrapper" 2>/dev/null; then
        printf 'process exited at sample %s\n' "$sec"
        break
    fi
    ps -L -u agent-admin -o pid=,tid=,pcpu=,rss=,stat=,wchan=,comm= | sed "s/^/$sec /" || true
done
if kill -0 "$wrapper" 2>/dev/null; then
    echo "process still present at observation deadline"
    ps -u agent-admin -o pid,comm,args || true
fi
printf '\nApplication log\n'
tail -n 80 /tmp/agent-app-leak.log
