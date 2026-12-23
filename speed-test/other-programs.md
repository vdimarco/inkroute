# Other programs on the card during the speed test

This belongs to the [details of the speed test](../SPEED.md#details-of-the-speed-test).

A watcher looked every 5 seconds for programs that held 1,000 MiB or more, so a shorter visit can be missing. **The watcher started at 08:45.** Before that, during nearly all of the first set, nobody watched for other programs; the start of the game was entered by hand afterwards. The card log shows short jumps in memory during our own runs of the first set, three in pair 1, one in pair 2 and two in pair 3, which look like such visits. There may have been more. Local time, 22 December 2026.

| Time | Length | Program | During |
|---|---:|---|---|
| 06:44:45 to 09:01:34 | 2 h 17 min | a computer game | first set, pairs 1 to 3; other boxes |
| 08:49:05 | 5 s | not recorded | other boxes |
| 09:05:05 | 5 s | not recorded | other boxes |
| 09:26:47 | 5 s | not recorded | other boxes |
| 09:44:33 | 10 s | another project on this machine | other boxes |
| 10:41:56 to 11:13:41 | 32 min | a computer game | other boxes |
| 10:50:58 | 5 s | language-model server | other boxes |
| 10:57:08 | 5 s | language-model server | other boxes |
| 11:09:28 | 10 s | another project on this machine | other boxes |
| 11:24:34 | 5 s | a desktop program | other boxes |
| 11:42:28 | 5 s | language-model server | other boxes |
| 11:46:06 | 10 s | another project on this machine | other boxes |
| 12:09:28 | 5 s | language-model server | second set, pair 1 |
| 12:19:51 | 5 s | language-model server | second set, pair 1 |
| 12:35:02 | 5 s | a desktop program | second set, pair 1 |
| 12:46:45 | 5 s | another project on this machine | second set, pair 1 |
| 12:55:16 | 5 s | a desktop program | second set, pair 2 |
| 13:47:32 | 10 s | another project on this machine | second set, pair 3 |
| 14:48:38 | 15 s | another project on this machine | second set, pair 1 (repeat) |

The last run in `runs.tsv` ended at 15:57:33. The watcher saw seven more programs between then and about 16:08, when it stopped. None of them touched one of these runs.

**A paused service.** A local language-model server caused two of the four visits in pair 1 of the second set. When we paused the service that called it, that pair had three short visits and a fourth would have made it void. A fourth came all the same, from another program.
