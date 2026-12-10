# 구조와 CLI 실제 출력

```text
$ python3 coursework/11-guide-cache/verify_structures.py
After middle removal ['manual', 'release', 'making-of'] ['making-of', 'release', 'manual']
After moving to front ['release', 'manual', 'making-of'] ['making-of', 'manual', 'release']
Collision 1 dotch-1 Guide manual-1 Controls
Redistributed 4 to 8 buckets ['manual-1', 'dotch-1', 'making-of', 'shelf']
Minimum heap [(1, 'manual-1'), (2, 'manual-2'), (3, 'manual-3'), (4, 'manual-4'), (5, 'manual-5')]
mini-redis> SET dotch-1 Manual
OK
mini-redis> get dotch-1
"Manual"
mini-redis> EXISTS dotch-1
(integer) 1
mini-redis> DBSIZE
(integer) 1
mini-redis> KEYS
1. "dotch-1"
mini-redis> DEL dotch-1
(integer) 1
mini-redis> GET dotch-1
(nil)
mini-redis> Mystery dotch-1
(error) ERR unknown command 'Mystery'
mini-redis> Keys *
(error) ERR wrong number of arguments for 'Keys' command
```
