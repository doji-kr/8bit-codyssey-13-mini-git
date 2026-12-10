#!/usr/bin/env bash
set -euo pipefail

if [[ ! -e /.dockerenv || -e /srv/practice ]]; then
  printf '%s\n' 'Run this in a fresh Docker container.'
  exit 1
fi

export LC_ALL=C
groupadd devteam
useradd --create-home --shell /bin/bash learner
useradd --create-home --shell /bin/bash --groups devteam devuser
useradd --create-home --shell /bin/bash guestuser
install -d -m 0755 -o learner /srv/practice
install -d -m 2770 -o learner -g devteam /srv/practice/shared
printf 'learner ALL=(root) NOPASSWD: /usr/bin/sleep 30\n' > /etc/sudoers.d/8bit-lab
chmod 0440 /etc/sudoers.d/8bit-lab
visudo -cf /etc/sudoers.d/8bit-lab

learner() { runuser -u learner -- bash -c "$1"; }
denied() {
  local user=$1 cmd=$2 expected=$3 status
  printf '$ [%s] %s\n' "$user" "$cmd"
  if runuser -u "$user" -- bash -c "$cmd"; then
    printf '%s\n' 'Expected a failure, but the command succeeded.' >&2
    return 1
  else
    status=$?
    printf 'exit=%s\n' "$status"
    [[ "$status" == "$expected" ]]
  fi
}

printf '\n$ id devuser; id guestuser; runuser -u devuser -- whoami\n'
id devuser
id guestuser
runuser -u devuser -- whoami

printf '\n%s\n' '$ [learner] unlink a 444 file from a writable directory'
learner 'printf "8bit manual\n" > /srv/practice/manual.txt; chmod 444 /srv/practice/manual.txt;
  stat -c "%a %n" /srv/practice /srv/practice/manual.txt;
  rm -f /srv/practice/manual.txt; test ! -e /srv/practice/manual.txt && echo "manual.txt removed";
  printf "8bit manual\n" > /srv/practice/manual.txt; chmod 444 /srv/practice/manual.txt; chmod 555 /srv/practice'
denied learner 'rm -f /srv/practice/manual.txt' 1
learner 'stat -c "%a %n" /srv/practice /srv/practice/manual.txt; test -f /srv/practice/manual.txt && echo "manual.txt remains"; chmod 755 /srv/practice'

printf '\n$ [devuser] write and read within the shared group\n'
runuser -u devuser -- bash -ec 'cd /srv/practice/shared; whoami; printf "Dotch-1\n" > release.txt; cat release.txt'
denied guestuser 'cd /srv/practice/shared' 1

learner 'printf "secret-content\n" > /srv/practice/read.txt;
  printf "#!/bin/sh\nwhoami\n" > /srv/practice/run.sh;
  mkdir /srv/practice/section;
  chmod 000 /srv/practice/read.txt;
  chmod 644 /srv/practice/run.sh;
  chmod 644 /srv/practice/section;
  stat -c "%a %A %U %n" /srv/practice/read.txt /srv/practice/run.sh /srv/practice/section'
denied learner 'cat /srv/practice/read.txt' 1
denied learner '/srv/practice/run.sh' 126
denied learner 'cd /srv/practice/section' 1
printf '\n$ [learner] recover all three permissions\n'
learner 'chmod 600 /srv/practice/read.txt; chmod 700 /srv/practice/run.sh /srv/practice/section;
  cat /srv/practice/read.txt; /srv/practice/run.sh; cd /srv/practice/section; pwd'

printf '\n$ [learner] start one user process and one sudo process\n'
runuser -u learner -- bash -se <<'INNER'
sleep 30 &
own=$!
sudo /usr/bin/sleep 30 &
sudo_pid=$!
sleep 1
root_pid=$(pgrep -u root -x sleep | head -n 1)
test -n "$root_pid"
ps -o user:20,pid,comm -p "$own,$root_pid"
if kill "$root_pid"; then
  echo "Expected the root process signal to be denied." >&2
  exit 1
else
  printf 'signal exit=%s\n' "$?"
fi
kill "$own"
kill "$sudo_pid" 2>/dev/null || true
INNER
