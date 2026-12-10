# 실행 출력

```text
$ docker run --rm --network none … 8bit-codyssey-lab:local bash /lab/practice.sh
/etc/sudoers.d/8bit-lab: parsed OK

$ id devuser; id guestuser; runuser -u devuser -- whoami
uid=1002(devuser) gid=1003(devuser) groups=1003(devuser),1001(devteam)
uid=1003(guestuser) gid=1004(guestuser) groups=1004(guestuser)
devuser

$ [learner] unlink a 444 file from a writable directory
755 /srv/practice
444 /srv/practice/manual.txt
manual.txt removed
$ [learner] rm -f /srv/practice/manual.txt
rm: cannot remove '/srv/practice/manual.txt': Permission denied
exit=1
555 /srv/practice
444 /srv/practice/manual.txt
manual.txt remains

$ [devuser] write and read within the shared group
devuser
Dotch-1
$ [guestuser] cd /srv/practice/shared
bash: line 1: cd: /srv/practice/shared: Permission denied
exit=1
0 ---------- learner /srv/practice/read.txt
644 -rw-r--r-- learner /srv/practice/run.sh
644 drw-r--r-- learner /srv/practice/section
$ [learner] cat /srv/practice/read.txt
cat: /srv/practice/read.txt: Permission denied
exit=1
$ [learner] /srv/practice/run.sh
bash: line 1: /srv/practice/run.sh: Permission denied
exit=126
$ [learner] cd /srv/practice/section
bash: line 1: cd: /srv/practice/section: Permission denied
exit=1

$ [learner] recover all three permissions
secret-content
learner
/srv/practice/section

$ [learner] start one user process and one sudo process
sudo: unable to resolve host 2731ce6dba75: Temporary failure in name resolution
USER                   PID COMMAND
learner                 82 sleep
root                    85 sleep
signal exit=1
bash: line 9: kill: (85) - Operation not permitted
```
