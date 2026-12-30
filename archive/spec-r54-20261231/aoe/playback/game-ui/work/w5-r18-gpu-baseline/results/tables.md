### Per-run (main arms)

| label | env | source | start | load1 s→e | hostCPU% | winMs | raf n | p50 | p90 | p99 | max | >50/>100/>250 | steady n | steady p50 | steady p90 | steady max | fps steady | draws | draws/s | activePaint | trueDraw ms | minimap ms | GPU cores | render cores | rss seek | rss pause | mainR seek | mainR pause | JSHeap seek | JSHeap pause | shot sha8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hq-gpu-r1 | headless=new | frozen-snapshot | 13:19:58 | 9.63→13.56 | 86.5 | 30025 | 1136 | 33.3 | 33.4 | 33.5 | 50.1 | 1/0/0 | 911 | 33.3 | 33.4 | 50.1 | 36.47 | 1136 | 37.84 | 0.9991 | 18.351 | 0.138 | 1.69 | 0.98 | 1545.6 | 1916.9 | 483.7 | 1071 | 33.81 | 56.1 | c9d97013 |
| hq-gpu-r2 | headless=new | frozen-snapshot | 13:20:41 | 13.56→55.52 | 99.9 | 30010 | 1155 | 33.3 | 33.4 | 50 | 50.1 | 1/0/0 | 960 | 33.3 | 33.4 | 50.1 | 38.43 | 1154 | 38.46 | 0.9584 | 18.366 | 0.144 | 1.75 | 0.96 | 1288.6 | 1570 | 375 | 849.4 | 46.14 | 54.57 | c9d97013 |
| hq-gpu-r3 | headless=new | frozen-snapshot | 13:21:36 | 66.75→79.06 | 99.2 | 30115 | 1031 | 33.3 | 33.4 | 50 | 83.3 | 5/0/0 | 837 | 33.3 | 33.4 | 83.3 | 33.46 | 1030 | 34.3 | 0.9942 | 20.229 | 0.155 | 1.68 | 0.97 | 1318.8 | 1493.6 | 389.9 | 768.2 | 44.56 | 48.78 | c9d97013 |
| hq-gpu-r4 | headless=new | frozen-snapshot | 13:22:31 | 90.5→104.91 | 99.8 | 30013 | 1019 | 33.3 | 33.4 | 50 | 50.1 | 6/0/0 | 827 | 33.3 | 33.4 | 50.1 | 33.1 | 1018 | 33.93 | 0.9607 | 19.742 | 0.156 | 1.65 | 0.94 | 1565.9 | 1552.8 | 528 | 842.8 | 41.97 | 58.26 | c9d97013 |
| hq-gpu-r5 | headless=new | frozen-snapshot | 13:23:25 | 125.16→120.5 | 100 | 30628 | 1155 | 33.3 | 33.4 | 50 | 50.1 | 3/0/0 | 949 | 33.3 | 33.4 | 50.1 | 37.76 | 1155 | 38.29 | 0.8355 | 18.191 | 0.171 | 1.69 | 0.97 | 1195.7 | 1504.8 | 346.9 | 818 | 45.05 | 67.13 | c9d97013 |
| hl-gpu-r1 | headless=new | frozen-snapshot | 13:02:13 | 12.87→12.25 | 64.4 | 30025 | 1210 | 16.8 | 33.4 | 33.4 | 50 | 0/0/0 | 992 | 33.2 | 33.4 | 50 | 39.66 | 1209 | 40.27 | 0.9967 | 16.958 | 0.131 | 1.65 | 0.94 | 1533.3 | 1840 | 479.9 | 1024.8 | 37.23 | 61.19 | c9d97013 |
| hl-gpu-r2 | headless=new | frozen-snapshot | 13:02:56 | 12.25→32.8 | 96.7 | 30064 | 1009 | 33.3 | 33.4 | 50.1 | 66.6 | 13/0/0 | 810 | 33.3 | 33.4 | 66.6 | 32.42 | 1009 | 33.61 | 0.9445 | 20.575 | 0.156 | 1.64 | 0.98 | 1289.7 | 1610.6 | 354.7 | 844 | 41.91 | 64.15 | c9d97013 |
| hl-gpu-r3 | headless=new | frozen-snapshot | 13:03:42 | 32.17→42.51 | 97.7 | 30018 | 1048 | 33.3 | 33.4 | 50.1 | 66.8 | 14/0/0 | 863 | 33.3 | 33.4 | 66.8 | 34.59 | 1049 | 34.95 | 0.9247 | 19.89 | 0.159 | 1.64 | 0.98 | 1528.6 | 1543.2 | 478.6 | 826.4 | 44.07 | 57.59 | c9d97013 |
| hn-gpu-r1 | headless=new | frozen-snapshot | 13:09:45 | 41.04→32.36 | 83.4 | 30011 | 1164 | 33.3 | 33.4 | 50 | 50.1 | 2/0/0 | 979 | 33.2 | 33.4 | 50.1 | 39.19 | 1164 | 38.8 | 1 | 18.422 | 0.142 | 1.7 | 0.97 | 1533.2 | 1950.8 | 481.5 | 1093.9 | 37.19 | 71.71 | c9d97013 |
| hn-gpu-r2 | headless=new | frozen-snapshot | 13:10:28 | 34.01→54.93 | 98.8 | 30030 | 1033 | 33.3 | 33.4 | 50 | 66.7 | 10/0/0 | 846 | 33.3 | 33.4 | 66.7 | 33.84 | 1032 | 34.37 | 0.9826 | 19.679 | 0.16 | 1.66 | 0.97 | 1520 | 1568.3 | 531.3 | 822.9 | 40.57 | 59.64 | c9d97013 |
| hn-gpu-r3 | headless=new | frozen-snapshot | 13:11:14 | 54.3→59.65 | 98.5 | 30009 | 1035 | 33.3 | 33.4 | 50.1 | 83.4 | 19/0/0 | 844 | 33.3 | 33.4 | 83.4 | 33.76 | 1034 | 34.46 | 0.9797 | 19.65 | 0.162 | 1.65 | 0.96 | 1588.5 | 1483 | 483 | 746.7 | 42.83 | 58.96 | c9d97013 |
| hn-sw-r1 | headless=new | frozen-snapshot | 13:12:05 | 57.03→58.73 | 79.9 | 30114 | 283 | 100 | 116.7 | 133.4 | 133.4 | 282/131/0 | 232 | 100.1 | 116.7 | 133.4 | 9.28 | 282 | 9.37 | 0.7199 | 14.615 | 0.163 | 0.07 | 1.11 | 1625.1 | 1915.5 | 656.3 | 1147.8 | 36.91 | 36.2 | 047d6317 |
| hn-sw-r2 | headless=new | frozen-snapshot | 13:12:51 | 58.73→43.75 | 74.9 | 30100 | 287 | 100 | 116.7 | 116.8 | 133.4 | 286/126/0 | 240 | 100 | 116.7 | 116.8 | 9.58 | 286 | 9.5 | 0.7378 | 14.373 | 0.155 | 0.07 | 1.11 | 1616.6 | 1600.6 | 651.7 | 961.9 | 33.84 | 50.47 | 047d6317 |
| hn-sw-r3 | headless=new | frozen-snapshot | 13:13:37 | 43.75→25.85 | 57 | 30074 | 297 | 100 | 116.7 | 116.8 | 133.4 | 296/95/0 | 243 | 100 | 116.7 | 133.4 | 9.71 | 296 | 9.85 | 0.8649 | 13.764 | 0.154 | 0.07 | 1.11 | 1611.2 | 1902.1 | 642.6 | 1142 | 33.69 | 50.65 | 047d6317 |
| hl-sw-r1 | headless=new | frozen-snapshot | 13:04:27 | 42.51→28.29 | 54 | 30015 | 306 | 100 | 116.6 | 116.7 | 116.8 | 305/64/0 | 251 | 100 | 116.6 | 116.8 | 10.05 | 305 | 10.16 | 0.941 | 13.164 | 0.155 | 0.07 | 1.1 | 1613.2 | 1870.7 | 645.4 | 1123.4 | 33.82 | 80.36 | 047d6317 |
| hl-sw-r2 | headless=new | frozen-snapshot | 13:05:10 | 28.29→21.99 | 55.5 | 30080 | 297 | 100 | 116.7 | 116.7 | 116.8 | 296/88/0 | 244 | 100 | 116.7 | 116.8 | 9.77 | 296 | 9.84 | 0.8919 | 13.885 | 0.182 | 0.07 | 1.11 | 1610.9 | 1887.4 | 643 | 1141.4 | 33.82 | 36.08 | 047d6317 |
| hl-sw-r3 | headless=new | frozen-snapshot | 13:05:53 | 20.23→14.88 | 49.6 | 30036 | 304 | 100 | 116.6 | 116.7 | 516.6 | 304/67/1 | 253 | 100 | 116.6 | 116.7 | 10.15 | 304 | 10.12 | 0.9145 | 14.545 | 1.613 | 0.07 | 1.11 | 1611.5 | 1884.2 | 646 | 1140.1 | 43.75 | 60.11 | 047d6317 |
| hf-gpu-r1 | headful | frozen-snapshot | 12:57:52 | 9.13→9.32 | 65.9 | 30012 | 1241 | 25 | 33.3 | 34.2 | 58.9 | 3/0/0 | 1021 | 25 | 33.3 | 58.9 | 40.89 | 1242 | 41.39 | 0.9928 | 17.192 | 0.137 | 1.69 | 0.97 | 1574.6 | 2002.7 | 500.9 | 1115.5 | 34.27 | 47.56 | 0bb377e6 |
| hf-gpu-r2 | headful | frozen-snapshot | 12:58:35 | 9.32→19.5 | 69.8 | 30009 | 1198 | 25 | 33.3 | 41.2 | 66.7 | 5/0/0 | 966 | 25 | 33.4 | 66.7 | 38.7 | 1198 | 39.93 | 0.9908 | 17.135 | 0.143 | 1.67 | 0.93 | 1572.9 | 1830.1 | 490.2 | 1002.6 | 36.29 | 62.66 | 0bb377e6 |
| hf-gpu-r3 | headful | frozen-snapshot | 12:59:19 | 18.18→13.23 | 68.7 | 30008 | 1195 | 25 | 33.3 | 34.3 | 58.4 | 2/0/0 | 985 | 25 | 33.3 | 58.4 | 39.48 | 1195 | 39.83 | 0.9975 | 17.432 | 0.137 | 1.69 | 0.95 | 1494.9 | 1759.1 | 482.6 | 978 | 44.05 | 53.17 | 0bb377e6 |
| hf-sw-r1 | headful | frozen-snapshot | 13:00:02 | 12.73→9.94 | 46.6 | 30057 | 301 | 100 | 108.4 | 116.7 | 125.3 | 300/118/0 | 247 | 100 | 108.4 | 125.3 | 9.9 | 300 | 9.98 | 0.91 | 13.506 | 0.17 | 0.07 | 1.11 | 1631.8 | 1922.6 | 645.4 | 1152.8 | 33.82 | 47.41 | 5c86f7e4 |
| hf-sw-r2 | headful | frozen-snapshot | 13:00:46 | 9.94→13.06 | 45.5 | 30078 | 311 | 99.4 | 108.3 | 109 | 116.7 | 310/81/0 | 256 | 99.9 | 108.3 | 116.7 | 10.23 | 310 | 10.31 | 0.9419 | 13.061 | 0.169 | 0.07 | 1.11 | 1627.9 | 1909 | 640.3 | 1135.4 | 43.72 | 60.3 | 5c86f7e4 |
| hf-sw-r3 | headful | frozen-snapshot | 13:01:30 | 13.37→12.51 | 47.7 | 30097 | 306 | 100 | 108.3 | 116 | 125 | 305/98/0 | 252 | 100 | 108.3 | 125 | 10.07 | 305 | 10.14 | 0.9574 | 13.341 | 0.181 | 0.07 | 1.11 | 1635.7 | 1959.6 | 645.5 | 1185.4 | 33.79 | 36.09 | 5c86f7e4 |
| hf-gpu-no2dcanvas-r1 | headful | frozen-snapshot | 13:06:36 | 14.88→90.7 | 92.4 | 30315 | 269 | 108.3 | 142.5 | 166.6 | 175.2 | 269/179/0 | 223 | 108.4 | 149.8 | 175.2 | 8.89 | 269 | 8.93 | 0.3011 | 18.328 | 0.172 | 0.11 | 1.07 | 1538.4 | 1307.2 | 584.2 | 731.5 | 33.84 | 62.04 | b7d7f558 |
| hf-gpu-no2dcanvas-r2 | headful | frozen-snapshot | 13:07:30 | 104.4→74.77 | 71.6 | 30025 | 264 | 116.4 | 133 | 141.7 | 142.6 | 263/229/0 | 218 | 116.6 | 133.3 | 142.6 | 8.75 | 263 | 8.76 | 0.4943 | 24.868 | 0.165 | 0.14 | 1.06 | 1531.6 | 1677.2 | 586.2 | 965.3 | 33.86 | 36.16 | b7d7f558 |
| hf-gpu-live-r1 | headful | live-prod-url | 13:08:14 | 69.98→55.33 | 83.9 | 30027 | 1046 | 25.5 | 33.9 | 49.4 | 58.4 | 9/0/0 | 862 | 25.6 | 33.9 | 58.4 | 34.49 | 1046 | 34.84 | 0.9847 | 20.374 | 0.158 | 1.68 | 0.97 | 1567 | 1993.1 | 492.7 | 1116.4 | 37.21 | 52.63 | 0bb377e6 |
| hn-gpu-live-r1 | headless=new | live-prod-url | 13:14:20 | 25.85→22.53 | 78.8 | 30020 | 1197 | 16.8 | 33.4 | 33.4 | 50 | 0/0/0 | 981 | 33.3 | 33.4 | 50 | 39.32 | 1198 | 39.91 | 0.9967 | 18.094 | 0.14 | 1.7 | 0.96 | 1588.3 | 1944.1 | 521.5 | 1080.9 | 38.12 | 48.78 | c9d97013 |

### Per-arm medians (all runs ITT)

| arm | n | hostCPU% med [range] | load1 start med [range] | raf p50 med [range] | raf p90 med [range] | steady p50 med [range] | steady p90 med [range] | fps steady med [range] | draws/s med [range] | activePaint med [range] | trueDraw ms/draw med [range] | minimap ms med [range] | GPU cores med [range] | renderer cores med [range] | rss afterSeek med [range] MB | rss afterPause med [range] MB | main renderer afterSeek→afterPause med MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hq-gpu | 5 | 99.8 [86.5, 100.0] | 66.75 [9.63, 125.16] | 33.3 [33.3, 33.3] | 33.4 [33.4, 33.4] | 33.3 [33.3, 33.3] | 33.4 [33.4, 33.4] | 36.47 [33.1, 38.43] | 37.84 [33.93, 38.46] | 0.96 [0.84, 1.0] | 18.37 [18.19, 20.23] | 0.15 [0.14, 0.17] | 1.69 [1.65, 1.75] | 0.97 [0.94, 0.98] | 1318.8 [1195.7, 1565.9] | 1552.8 [1493.6, 1916.9] | 389.9 → 842.8 |
| hl-gpu | 3 | 96.7 [64.4, 97.7] | 12.87 [12.25, 32.17] | 33.3 [16.8, 33.3] | 33.4 [33.4, 33.4] | 33.3 [33.2, 33.3] | 33.4 [33.4, 33.4] | 34.59 [32.42, 39.66] | 34.95 [33.61, 40.27] | 0.94 [0.92, 1.0] | 19.89 [16.96, 20.57] | 0.16 [0.13, 0.16] | 1.64 [1.64, 1.65] | 0.98 [0.94, 0.98] | 1528.6 [1289.7, 1533.3] | 1610.6 [1543.2, 1840.0] | 478.6 → 844.0 |
| hn-gpu | 3 | 98.5 [83.4, 98.8] | 41.04 [34.01, 54.3] | 33.3 [33.3, 33.3] | 33.4 [33.4, 33.4] | 33.3 [33.2, 33.3] | 33.4 [33.4, 33.4] | 33.84 [33.76, 39.19] | 34.46 [34.37, 38.8] | 0.98 [0.98, 1.0] | 19.65 [18.42, 19.68] | 0.16 [0.14, 0.16] | 1.66 [1.65, 1.7] | 0.97 [0.96, 0.97] | 1533.2 [1520.0, 1588.5] | 1568.3 [1483.0, 1950.8] | 483.0 → 822.9 |
| hn-sw | 3 | 74.9 [57.0, 79.9] | 57.03 [43.75, 58.73] | 100.0 [100.0, 100.0] | 116.7 [116.7, 116.7] | 100.0 [100.0, 100.1] | 116.7 [116.7, 116.7] | 9.58 [9.28, 9.71] | 9.5 [9.37, 9.85] | 0.74 [0.72, 0.86] | 14.37 [13.76, 14.62] | 0.15 [0.15, 0.16] | 0.07 [0.07, 0.07] | 1.11 [1.11, 1.11] | 1616.6 [1611.2, 1625.1] | 1902.1 [1600.6, 1915.5] | 651.7 → 1142.0 |
| hl-sw | 3 | 54.0 [49.6, 55.5] | 28.29 [20.23, 42.51] | 100.0 [100.0, 100.0] | 116.6 [116.6, 116.7] | 100.0 [100.0, 100.0] | 116.6 [116.6, 116.7] | 10.05 [9.77, 10.15] | 10.12 [9.84, 10.16] | 0.91 [0.89, 0.94] | 13.88 [13.16, 14.54] | 0.18 [0.15, 1.61] | 0.07 [0.07, 0.07] | 1.11 [1.1, 1.11] | 1611.5 [1610.9, 1613.2] | 1884.2 [1870.7, 1887.4] | 645.4 → 1140.1 |
| hf-gpu | 3 | 68.7 [65.9, 69.8] | 9.32 [9.13, 18.18] | 25.0 [25.0, 25.0] | 33.3 [33.3, 33.3] | 25.0 [25.0, 25.0] | 33.3 [33.3, 33.4] | 39.48 [38.7, 40.89] | 39.93 [39.83, 41.39] | 0.99 [0.99, 1.0] | 17.19 [17.14, 17.43] | 0.14 [0.14, 0.14] | 1.69 [1.67, 1.69] | 0.95 [0.93, 0.97] | 1572.9 [1494.9, 1574.6] | 1830.1 [1759.1, 2002.7] | 490.2 → 1002.6 |
| hf-sw | 3 | 46.6 [45.5, 47.7] | 12.73 [9.94, 13.37] | 100.0 [99.4, 100.0] | 108.3 [108.3, 108.4] | 100.0 [99.9, 100.0] | 108.3 [108.3, 108.4] | 10.07 [9.9, 10.23] | 10.14 [9.98, 10.31] | 0.94 [0.91, 0.96] | 13.34 [13.06, 13.51] | 0.17 [0.17, 0.18] | 0.07 [0.07, 0.07] | 1.11 [1.11, 1.11] | 1631.8 [1627.9, 1635.7] | 1922.6 [1909.0, 1959.6] | 645.4 → 1152.8 |
| hf-gpu-no2dcanvas | 2 | 82.0 [71.6, 92.4] | 59.64 [14.88, 104.4] | 112.35 [108.3, 116.4] | 137.75 [133.0, 142.5] | 112.5 [108.4, 116.6] | 141.55 [133.3, 149.8] | 8.82 [8.75, 8.89] | 8.84 [8.76, 8.93] | 0.4 [0.3, 0.49] | 21.6 [18.33, 24.87] | 0.17 [0.17, 0.17] | 0.12 [0.11, 0.14] | 1.06 [1.06, 1.07] | 1535.0 [1531.6, 1538.4] | 1492.2 [1307.2, 1677.2] | 585.2 → 848.4 |

### Pooled strata (all runs ITT; sensitivity only, not a substitute for the primary hq arm)

| stratum | n | raf p50 med [range] | raf p90 med [range] | steady fps med [range] | draws/s med [range] | activePaint med [range] | trueDraw ms med [range] | GPU cores med [range] | renderer cores med [range] | rss afterSeek med [range] | rss afterPause med [range] | load1 start range |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| headless_gpu_all | 11 | 33.3 [16.8, 33.3] | 33.4 [33.4, 33.4] | 34.59 [32.42, 39.66] | 34.95 [33.61, 40.27] | 0.98 [0.84, 1.0] | 19.65 [16.96, 20.57] | 1.66 [1.64, 1.75] | 0.97 [0.94, 0.98] | 1528.6 [1195.7, 1588.5] | 1568.3 [1483.0, 1950.8] | [9.63, 125.16] |
| headless_sw_all | 6 | 100.0 [100.0, 100.0] | 116.7 [116.6, 116.7] | 9.74 [9.28, 10.15] | 9.84 [9.37, 10.16] | 0.88 [0.72, 0.94] | 14.13 [13.16, 14.62] | 0.07 [0.07, 0.07] | 1.11 [1.1, 1.11] | 1612.35 [1610.9, 1625.1] | 1885.8 [1600.6, 1915.5] | [20.23, 58.73] |
| headful_gpu_control | 3 | 25.0 [25.0, 25.0] | 33.3 [33.3, 33.3] | 39.48 [38.7, 40.89] | 39.93 [39.83, 41.39] | 0.99 [0.99, 1.0] | 17.19 [17.14, 17.43] | 1.69 [1.67, 1.69] | 0.95 [0.93, 0.97] | 1572.9 [1494.9, 1574.6] | 1830.1 [1759.1, 2002.7] | [9.13, 18.18] |
| headful_sw_control | 3 | 100.0 [99.4, 100.0] | 108.3 [108.3, 108.4] | 10.07 [9.9, 10.23] | 10.14 [9.98, 10.31] | 0.94 [0.91, 0.96] | 13.34 [13.06, 13.51] | 0.07 [0.07, 0.07] | 1.11 [1.11, 1.11] | 1631.8 [1627.9, 1635.7] | 1922.6 [1909.0, 1959.6] | [9.94, 13.37] |

### GPU facts per arm

| arm/run | deviceString | webgl | feature 2d_canvas/gpu_compositing/rasterization/webgl/multi_raster/skia_graphite | chromeGpuTextLen |
|---|---|---|---|---|
| hq-gpu-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hq-gpu-r2 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hq-gpu-r3 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hq-gpu-r4 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hq-gpu-r5 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hl-gpu-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hl-gpu-r2 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hl-gpu-r3 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hn-gpu-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hn-gpu-r2 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hn-gpu-r3 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hn-sw-r1 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hn-sw-r2 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hn-sw-r3 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hl-sw-r1 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hl-sw-r2 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hl-sw-r3 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 22032 |
| hf-gpu-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hf-gpu-r2 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hf-gpu-r3 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hf-sw-r1 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 21734 |
| hf-sw-r2 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 21734 |
| hf-sw-r3 |  | ok=false | disabled_software/disabled_software/disabled_software/disabled_off/disabled_off/disabled_off | 21734 |
| hf-gpu-no2dcanvas-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | disabled_software/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hf-gpu-no2dcanvas-r2 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | disabled_software/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hf-gpu-live-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |
| hn-gpu-live-r1 | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version) | enabled/enabled/enabled/enabled/enabled_on/enabled_on | 30000 |

### Live production :54420 parity (single run each; read-only; separate from snapshot arms)

| label | mode | raf n | p50 | p90 | steady p50 | steady p90 | fps steady | draws | draws/s | activePaint | trueDraw ms | GPU cores | render cores | liveAssets | shot sha256 | load1 s→e |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hf-gpu-live-r1 | headful | 1046 | 25.5 | 33.9 | 25.6 | 33.9 | 34.49 | 1046 | 34.84 | 0.9847 | 20.374 | 1.68 | 0.97 | {"appBytes": 250927, "appSha256": "c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b", "indexSha256": "a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd", "appCssSha256": "0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835"} | 0bb377e68e4014fa | 69.98→55.33 |
| hn-gpu-live-r1 | headless=new | 1197 | 16.8 | 33.4 | 33.3 | 33.4 | 39.32 | 1198 | 39.91 | 0.9967 | 18.094 | 1.7 | 0.96 | {"appBytes": 250927, "appSha256": "c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b", "indexSha256": "a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd", "appCssSha256": "0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835"} | c9d97013c2de2a48 | 25.85→22.53 |

### Smoke runs (harness validation only, NOT in sample)

| label | mode | disableGpu | extra | gpu device | raf n | p50 | p90 | steady p50 | steady p90 | fps steady | draws | draws/s | activePaint | trueDraw ms | minimap ms | GPU cores | render cores | rss seek | rss pause | shot sha8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| smoke-hf-gpu-no2dcanvas | headful | False | --disable-accelerated-2d-canvas | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | 77 | 108.2 | 108.6 | 100.6 | 108.3 | 9.72 | 77 | 9.52 | 0.7792 | 20.888 | 0.142 | 0.12 | 1.06 | 1539.3 | 1852.8 |  |
| smoke-hf-sw | headful | True |  | NONE | 86 | 91.7 | 100 | 91.7 | 100 | 10.61 | 85 | 10.56 | 0.9765 | 11.668 | 0.228 | 0.07 | 1.1 | 1629 | 1896.6 |  |
| smoke-hf | headful | False |  | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | 449 | 24.8 | 25.6 | 25 | 25.6 | 43.95 | 448 | 44.79 | 0.9933 | 14.857 | 0.132 | 1.64 | 0.98 | 1563.6 | 1973.8 | 0bb377e6 |
| smoke-hl-gpu | headless | False |  | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | 364 | 16.7 | 33.4 | 16.7 | 33.4 | 43.91 | 364 | 45.49 | 1 | 14.698 | 0.127 | 1.63 | 0.98 | 1549.5 | 1940.5 |  |
| smoke-hn-gpu | headless | False |  | ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62)) | 201 | 16.8 | 33.4 |  |  |  | 200 | 39.91 | 1 | 16.568 | 0.155 | 1.66 | 1 | 1411.8 | 1545.9 | c9d97013 |

### Long memory run (`hf-gpu-long`): 300 s play + GC + jumps + 30 s post-jump play

perf: raf n=6693 p50=33.2 p90=116.6 max=466.6 steady p50=33.3 steady p90=116.6 fpsSteady=21.91 draws=6693 draws/s=22.31 activePaint=0.1221 trueDraw=34.087ms minimap=0.321ms GPUcores=1.42 rendererCores=0.94 load1 175.12→176.34 windowMs=300399 pageWindowMs=300018.8 frames 1200→6237

| checkpoint | wall s | play s | total RSS | browser | gpu | main renderer | other renderers | utility all | CDP JS used | embedder | backing | perf JSHeap | nodes | listeners | app.heap | ap loadedImgs | ap pixelsMB | peakPixelsMB | evicted | frame | rows | load1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| afterLoad | 0.0 | -7.3 | 1103.9 | 200.9 | 170.1 | 263.6 | 380.6 | 88.5 | 35.45 | 4.28 | 97.06 | 35.45 | 869 | 248 | 132.8 | 70 | 44.3 | 44.3 | 0 | 0 | 3877 | 183.64 |
| afterSeek | 3.5 | -3.8 | 1181 | 201.9 | 159.9 | 308.9 | 381.1 | 129.3 | 37.96 | 8.06 | 100.89 | 37.96 | 1778 | 456 | 139.1 | 151 | 46.6 | 46.6 | 0 | 1200 | 2354 | 183.64 |
| prePlay | 7.3 | 0.0 | 1173.8 | 206.8 | 147.5 | 309 | 381.1 | 129.3 | 38.49 | 8.06 | 100.89 | 38.49 | 1778 | 456 | 139.6 | 151 | 46.6 | 46.6 | 0 | 1200 | 2354 | 187.28 |
| play_10s | 17.8 | 10.5 | 1593.9 | 203.2 | 195.3 | 685.6 | 381.2 | 128.7 | 77.7 | 52.55 | 160.69 | 90.74 | 11632 | 558 | 253.0 | 459 | 44.9 | 48 | 0 | 1425 | 2402 | 197.18 |
| play_20s | 27.8 | 20.5 | 1572.8 | 206.6 | 206.6 | 824.3 | 205.1 | 130.0 | 59.11 | 18.33 | 110.51 | 50.96 | 4797 | 418 | 150.3 | 1180 | 45.9 | 48 | 0 | 1811 | 2506 | 199.86 |
| play_30s | 40.9 | 33.6 | 1623 | 202.9 | 236.7 | 847.8 | 205.1 | 130.6 | 58.33 | 6.82 | 99.33 | 52.61 | 1945 | 310 | 175.9 | 1521 | 37.6 | 48 | 0 | 2058 | 2596 | 188.99 |
| play_40s | 54.4 | 47.1 | 1605.2 | 181.3 | 219.3 | 885.1 | 192.0 | 127.5 | 54.73 | 8.14 | 98.93 | 64.05 | 5634 | 480 | 226.4 | 2051 | 46.6 | 48 | 0 | 2438 | 2675 | 182.24 |
| play_50s | 75.1 | 67.8 | 1492.6 | 163.1 | 228.8 | 792.1 | 187.3 | 121.3 | 40.39 | 10.41 | 98.93 | 63.99 | 8854 | 478 | 218.8 | 2591 | 39.7 | 48 | 0 | 2833 | 2748 | 190.17 |
| play_60s | 93.7 | 86.4 | 1462.1 | 160.2 | 205.6 | 790.7 | 183.5 | 122.0 | 70.8 | 28.9 | 130.05 | 43.41 | 10689 | 638 | 171.1 | 2852 | 45.3 | 48 | 0 | 2979 | 2786 | 206.88 |
| play_70s | 97.8 | 90.6 | 1518.1 | 160.3 | 209.4 | 842.6 | 183.5 | 122.2 | 63.99 | 24.88 | 120.5 | 67.11 | 5818 | 404 | 199.2 | 2873 | 42.9 | 48 | 0 | 3008 | 2789 | 206.88 |
| play_80s | 99.1 | 91.8 | 1502.7 | 160.1 | 220.3 | 818.6 | 181.7 | 122.0 | 66.48 | 32.31 | 129.68 | 58.09 | 3753 | 362 | 249.8 | 3023 | 46.2 | 48 | 0 | 3121 | 2872 | 208.89 |
| play_90s | 105.4 | 98.1 | 1482.8 | 159.5 | 216.8 | 803.7 | 181.7 | 121.2 | 59.34 | 12.4 | 105 | 67.03 | 4092 | 412 | 192.6 | 3089 | 45.1 | 48 | 0 | 3155 | 2884 | 214.58 |
| play_100s | 107.8 | 100.5 | 1498.2 | 159.5 | 219.4 | 815.5 | 182.4 | 121.4 | 63.53 | 44.65 | 157.85 | 69.14 | 8392 | 584 | 230.2 | 3160 | 46.1 | 48 | 0 | 3188 | 2900 | 214.58 |
| play_110s | 117.8 | 110.5 | 1629.7 | 165.9 | 243.4 | 908.4 | 188.4 | 123.6 | 69.99 | 31.6 | 142.17 | 73.57 | 5693 | 500 | 220.4 | 3576 | 46.8 | 48 | 0 | 3388 | 2982 | 213.74 |
| play_120s | 127.8 | 120.5 | 1722.1 | 166.3 | 232 | 1011.8 | 188.4 | 123.6 | 53.68 | 12.93 | 108.38 | 56.36 | 8643 | 378 | 170.6 | 3967 | 46 | 48 | 0 | 3589 | 3080 | 202.01 |
| play_130s | 137.8 | 130.5 | 1728.7 | 165.8 | 215.9 | 1035.8 | 187.9 | 123.4 | 61.11 | 23.68 | 121.08 | 58.23 | 5365 | 472 | 193.5 | 4385 | 44.9 | 48 | 0 | 3792 | 3148 | 189.26 |
| play_140s | 147.8 | 140.5 | 1684.3 | 163.3 | 228.7 | 985.6 | 184.6 | 122.2 | 72.66 | 38.63 | 163.07 | 83.85 | 6878 | 602 | 255.1 | 4717 | 46.6 | 48 | 0 | 3989 | 3229 | 182.71 |
| play_150s | 157.8 | 150.5 | 1718.4 | 164.6 | 237.7 | 1010.4 | 183.8 | 122.0 | 57.57 | 18.07 | 120.96 | 62.44 | 3234 | 436 | 190.3 | 5013 | 37.8 | 48 | 0 | 4189 | 3317 | 165.96 |
| play_160s | 167.8 | 160.5 | 1727.6 | 169.7 | 216.6 | 1036.7 | 183.4 | 121.1 | 71.55 | 28.07 | 144.48 | 82.39 | 4622 | 424 | 219.5 | 5244 | 46.3 | 48 | 0 | 4387 | 3404 | 147.57 |
| play_170s | 177.8 | 170.5 | 1706.9 | 166.5 | 217.9 | 963.2 | 185.0 | 174.3 | 74.01 | 30.88 | 148.29 | 83.46 | 5349 | 502 | 240.9 | 5419 | 42.4 | 48 | 0 | 4585 | 3468 | 134.32 |
| play_180s | 187.8 | 180.5 | 1741.2 | 166.8 | 207.5 | 1006.9 | 184.1 | 175.9 | 51.65 | 11.53 | 98.93 | 56.06 | 5702 | 438 | 217.6 | 5714 | 45.2 | 48 | 0 | 4798 | 3568 | 124.07 |
| play_190s | 197.8 | 190.5 | 1692.3 | 166.3 | 219.2 | 957.4 | 184.1 | 165.2 | 65.92 | 22.05 | 124.51 | 60.51 | 4567 | 522 | 200.4 | 5948 | 42.2 | 48 | 0 | 4929 | 3623 | 120.6 |
| play_200s | 207.8 | 200.5 | 1790.7 | 166.2 | 210 | 1065.4 | 183.6 | 165.5 | 76.34 | 18.02 | 117.16 | 73.51 | 3613 | 428 | 206.4 | 6151 | 44.4 | 48 | 0 | 5086 | 3716 | 119.41 |
| play_210s | 217.8 | 210.5 | 1639.3 | 163.5 | 202.5 | 925.7 | 183.2 | 164.5 | 74.57 | 36.5 | 162.02 | 88.75 | 6219 | 552 | 256.7 | 6364 | 44.3 | 48 | 0 | 5235 | 3796 | 119.64 |
| play_220s | 227.8 | 220.5 | 1699.4 | 161 | 225.4 | 965 | 183.4 | 164.4 | 49.96 | 16.01 | 106.93 | 70.87 | 3446 | 436 | 195.8 | 6633 | 40.9 | 48 | 0 | 5351 | 3886 | 121.54 |
| play_230s | 237.8 | 230.5 | 1771.8 | 164.2 | 225.6 | 1030.8 | 186.2 | 165.0 | 87.7 | 33.47 | 146.25 | 99.3 | 7933 | 610 | 161.2 | 6916 | 40.6 | 48 | 0 | 5510 | 4008 | 127.22 |
| play_240s | 247.8 | 240.5 | 1795.8 | 163.6 | 208.4 | 1077.2 | 185.8 | 160.8 | 45.97 | 12.91 | 98.94 | 53.42 | 2618 | 392 | 157.0 | 7127 | 47.7 | 48 | 0 | 5638 | 4075 | 130.02 |
| play_250s | 257.8 | 250.5 | 1812.4 | 163.8 | 214.3 | 1087.7 | 185.5 | 161.1 | 104.52 | 20.19 | 114.3 | 108.06 | 3530 | 464 | 225.5 | 7579 | 43.1 | 48 | 0 | 5760 | 4181 | 131.37 |
| play_260s | 267.8 | 260.5 | 1797.6 | 162 | 221.2 | 1071.5 | 185.5 | 157.4 | 50.08 | 12.03 | 98.96 | 63.6 | 2916 | 452 | 182.0 | 7938 | 43.9 | 48 | 0 | 5846 | 4252 | 131.43 |
| play_270s | 277.8 | 270.5 | 1736.5 | 162.1 | 212.3 | 1018.7 | 185.7 | 157.5 | 69.3 | 30.47 | 140.65 | 74.75 | 5587 | 608 | 231.8 | 8242 | 43.6 | 48 | 0 | 5951 | 4413 | 136.62 |
| play_280s | 287.8 | 280.5 | 1815.8 | 162 | 248.2 | 1061.9 | 185.5 | 158.1 | 69.89 | 36.17 | 146.16 | 81.2 | 6398 | 716 | 241.6 | 8669 | 46.3 | 48 | 0 | 6035 | 4552 | 138.18 |
| play_290s | 297.8 | 290.5 | 1842.8 | 165.5 | 249.4 | 1081.4 | 188.2 | 158.2 | 67.21 | 13.19 | 98.94 | 70.79 | 3802 | 426 | 193.4 | 9232 | 37.8 | 48 | 0 | 6145 | 4752 | 142.21 |
| afterPause | 309.4 | 302.1 | 1747.2 | 167 | 218.4 | 1018.7 | 186.2 | 157.0 | 68.82 | 24.81 | 128.14 | 68.82 | 3455 | 484 | 197.2 | 9572 | 47.6 | 48 | 0 | 6237 | 4842 | 158.17 |
| afterGc | 310.4 | 303.1 | 1574.1 | 167.2 | 181.6 | 881.4 | 186.2 | 157.7 | 43.8 | 11.3 | 98.93 | 43.8 | 1966 | 408 | 143.0 | 9572 | 47.6 | 48 | 0 | 6237 | 4842 | 158.17 |
| jump_600 | 312.3 | 305.1 | 1644.9 | 168.1 | 217.7 | 912.7 | 186.2 | 160.2 | 46.17 | 13.61 | 100.72 | 46.17 | 2737 | 546 | 147.1 | 9638 | 45.7 | 48 | 0 | 600 | 2195 | 158.17 |
| jump_2400 | 313.4 | 306.1 | 1662.8 | 165.5 | 219.6 | 933.9 | 183.5 | 160.2 | 46.39 | 15.35 | 103.21 | 46.39 | 3336 | 690 | 149.8 | 9710 | 46.9 | 48 | 0 | 2400 | 2671 | 158.17 |
| jump_3600 | 315.2 | 308.0 | 1663.1 | 165.5 | 225.3 | 929.6 | 183.5 | 159.2 | 47.47 | 18.92 | 110.26 | 47.47 | 3694 | 776 | 158.0 | 9753 | 47.3 | 48 | 0 | 3600 | 3077 | 159.28 |
| jump_4800 | 317.5 | 310.2 | 1591.5 | 162.7 | 214.3 | 876.3 | 181.2 | 156.9 | 48.32 | 16.09 | 109.82 | 48.32 | 1978 | 424 | 158.4 | 9788 | 47.9 | 48 | 0 | 4800 | 3565 | 159.28 |
| jump_6000 | 320.1 | 312.8 | 1520.7 | 163.2 | 208.1 | 810.3 | 181.2 | 157.8 | 44.58 | 19.59 | 114.36 | 44.58 | 2689 | 572 | 159.2 | 9862 | 47.9 | 48 | 0 | 6000 | 4481 | 161.58 |
| jump_9000 | 322.7 | 315.5 | 1601.1 | 164.1 | 281 | 815 | 181.4 | 159.5 | 47.34 | 24.57 | 120.58 | 47.34 | 3459 | 828 | 168.2 | 9985 | 47.8 | 48 | 0 | 9000 | 5235 | 161.58 |
| postJumpPlay_10s | 332.9 | 325.7 | 1717.7 | 165 | 230.4 | 980.6 | 183.0 | 158.6 | 57.44 | 17.37 | 103.9 | 55.68 | 2841 | 540 | 163.5 | 10423 | 46 | 48 | 0 | 9053 | 5304 | 167.15 |
| postJumpPlay_20s | 343.1 | 335.9 | 1794.5 | 183.4 | 257.3 | 1014.8 | 181.4 | 157.6 | 58.08 | 24.12 | 114.15 | 68.62 | 4484 | 690 | 212.6 | 10833 | 45.5 | 48 | 0 | 9112 | 5208 | 170.9 |
| postJumpPlayEnd | 353.4 | 346.2 | 1666.3 | 165.3 | 222.2 | 934.5 | 186.3 | 157.9 | 57.66 | 21.74 | 112.42 | 57.66 | 2994 | 558 | 170.3 | 11200 | 47.1 | 48 | 0 | 9157 | 5427 | 176.34 |

jumps: [{"target": 600, "elapsedMs": 1896, "frame": 600, "rows": 2195, "timeMs": 30138, "waitAssetsOk": true, "rssMB": 1644.9, "jsHeapMB": 46.17, "renders": 6763}, {"target": 2400, "elapsedMs": 1205, "frame": 2400, "rows": 2671, "timeMs": 120772, "waitAssetsOk": true, "rssMB": 1662.8, "jsHeapMB": 46.39, "renders": 6774}, {"target": 3600, "elapsedMs": 1743, "frame": 3600, "rows": 3077, "timeMs": 180944, "waitAssetsOk": true, "rssMB": 1663.1, "jsHeapMB": 47.47, "renders": 6783}, {"target": 4800, "elapsedMs": 2552, "frame": 4800, "rows": 3565, "timeMs": 242446, "waitAssetsOk": true, "rssMB": 1591.5, "jsHeapMB": 48.32, "renders": 6790}, {"target": 6000, "elapsedMs": 2481, "frame": 6000, "rows": 4481, "timeMs": 336372, "waitAssetsOk": true, "rssMB": 1520.7, "jsHeapMB": 44.58, "renders": 6801}, {"target": 9000, "elapsedMs": 2426, "frame": 9000, "rows": 5235, "timeMs": 680728, "waitAssetsOk": true, "rssMB": 1601.1, "jsHeapMB": 47.34, "renders": 6829}]

postJumpPlay: {"wallMs": 30068, "frameAdvance": 157, "raf": {"n": 612, "min": 16.6, "p50": 50, "p90": 66.7, "p99": 83.2, "max": 83.4, "mean": 48.94, "sd": 13.38, "over50": 179, "over100": 0, "over250": 0}, "playingCallbacks": 613, "draws": 692}

long perf row: {"label": "hq-gpu-long", "arm": "hq-gpu-long", "generated_at": "2026-12-22T13:25:05.662Z", "finishedAt": "2026-12-22T13:31:12.024Z", "fatal": null, "mode": "headless", "disableGpu": false, "envKind": "headless=new", "source": "frozen-snapshot", "consoleErrors": [], "errorsState": null, "visibility": "visible", "hasFocus": true, "inner": [1920, 1080], "liveAssetsError": null, "extraFlags": [], "url": "http://127.0.0.1:53437/", "live": false, "load1Start": 175.12, "load1End": 176.34, "loadavgEnd": [176.34375, 141.54248046875, 91.84130859375], "hostCpuPctWindow": 99.9, "windowMs": 300399, "pageWindowMs": 300018.8, "rafN": 6693, "rafP50": 33.2, "rafP90": 116.6, "rafP99": 166.7, "rafMax": 466.6, "rafMean": 44.82, "rafOver50": 1783, "rafOver100": 780, "rafOver250": 1, "steadyN": 6462, "steadyP50": 33.3, "steadyP90": 116.6, "steadyMax": 216.6, "fpsOverall": 22.31, "fpsSteady": 21.91, "activeRafRate": 0.3715, "traceN": 6700, "playingDraws": 6693, "activeDraws": 817, "activePaintRate": 0.1221, "fallbackReasons": {"noLook": 4156, "tZero": 0, "active": 817, "other": 1720}, "frameBefore": 1200, "frameAtPause": 6237, "frameAdvance": 5037, "contentAdvanceMs": 299894, "draws": 6693, "drawsPerSec": 22.31, "trueDrawMsPerDraw": 34.087, "trueDrawMsInWindow": 228146.3, "legacyMsPerDraw": 33.765, "minimapMsPerDraw": 0.321, "gpuCores": 1.42, "rendererCores": 0.94, "browserCores": 0.05, "coresTotal": 2.47, "cpuByType": {"GPU": 426.069, "renderer": 282.752, "network.mojom.NetworkService": 18.486, "browser": 13.581, "on_device_model.mojom.OnDeviceModelService": 0.142, "audio.mojom.AudioService": 0.103}, "rssAfterLoadMB": 1103.9, "rssAfterSeekMB": 1181, "rssPrePlayMB": 1173.8, "rssAfterPauseMB": 1747.2, "rssAfterGcMB": 1574.1, "mainRendererAfterSeekMB": 308.9, "mainRendererAfterPauseMB": 1018.7, "mainRendererAfterGcMB": 881.4, "jsHeapUsedAfterSeekMB": 37.96, "jsHeapUsedAfterPauseMB": 68.82, "jsHeapUsedAfterGcMB": 43.8, "domNodesAfterSeek": 1778, "domNodesAfterPause": 3455, "domNodesAfterGc": 1966, "shotSha": "c9d97013c2de2a48142baefac64ee02558b90541827cd79f4b0c96bda01a4e72", "shotBytes": 3183230, "gpuDevice": "ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Version 27.3 (Build 26C62))", "featureStatus": {"2d_canvas": "enabled", "gpu_compositing": "enabled", "rasterization": "enabled", "webgl": "enabled", "multiple_raster_threads": "enabled_on", "skia_graphite": "enabled_on"}, "webglRenderer": "ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version)", "windowMetrics

### Consistency / functionality checks (all baseline rows)

| label | consoleErrors | stateErrors | frame before→atPause | contentAdvanceMs | shot sha8 | visibility | hasFocus | inner |
|---|---|---|---|---|---|---|---|---|
| hq-gpu-r1 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hq-gpu-r2 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hq-gpu-r3 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hq-gpu-r4 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hq-gpu-r5 | 0 |  | 1200→1802 | 30104 | c9d97013 | visible | True | [1920, 1080] |
| hl-gpu-r1 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hl-gpu-r2 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hl-gpu-r3 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hn-gpu-r1 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hn-gpu-r2 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hn-gpu-r3 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| hn-sw-r1 | 0 |  | 1200→1799 | 29942 | 047d6317 | visible | True | [1920, 1080] |
| hn-sw-r2 | 0 |  | 1200→1799 | 29942 | 047d6317 | visible | True | [1920, 1080] |
| hn-sw-r3 | 0 |  | 1200→1798 | 29912 | 047d6317 | visible | True | [1920, 1080] |
| hl-sw-r1 | 0 |  | 1200→1797 | 29842 | 047d6317 | visible | True | [1920, 1080] |
| hl-sw-r2 | 0 |  | 1200→1799 | 29942 | 047d6317 | visible | True | [1920, 1080] |
| hl-sw-r3 | 0 |  | 1200→1798 | 29912 | 047d6317 | visible | True | [1920, 1080] |
| hf-gpu-r1 | 0 |  | 1200→1799 | 29942 | 0bb377e6 | visible | True | [1920, 1080] |
| hf-gpu-r2 | 0 |  | 1200→1799 | 29942 | 0bb377e6 | visible | True | [1920, 1080] |
| hf-gpu-r3 | 0 |  | 1200→1799 | 29942 | 0bb377e6 | visible | True | [1920, 1080] |
| hf-sw-r1 | 0 |  | 1200→1798 | 29912 | 5c86f7e4 | visible | True | [1920, 1080] |
| hf-sw-r2 | 0 |  | 1200→1799 | 29942 | 5c86f7e4 | visible | True | [1920, 1080] |
| hf-sw-r3 | 0 |  | 1200→1799 | 29942 | 5c86f7e4 | visible | True | [1920, 1080] |
| hf-gpu-no2dcanvas-r1 | 0 |  | 1200→1799 | 29942 | b7d7f558 | visible | True | [1920, 1080] |
| hf-gpu-no2dcanvas-r2 | 0 |  | 1200→1797 | 29842 | b7d7f558 | visible | True | [1920, 1080] |
| hf-gpu-live-r1 | 0 |  | 1200→1799 | 29942 | 0bb377e6 | visible | True | [1920, 1080] |
| hn-gpu-live-r1 | 0 |  | 1200→1799 | 29942 | c9d97013 | visible | True | [1920, 1080] |
| smoke-hf-gpu-no2dcanvas | 0 |  | 1200→1359 | 7952 |  | visible | True | [1920, 1080] |
| smoke-hf-sw | 0 |  | 1200→1358 | 7918 |  | visible | True | [1920, 1080] |
| smoke-hf | 0 |  | 1200→1399 | 9964 | 0bb377e6 | visible | True | [1920, 1080] |
| smoke-hl-gpu | 0 |  | 1200→1359 | 7952 |  | visible | True | [1920, 1080] |
| smoke-hn-gpu | 0 |  | 1200→1299 | 4970 | c9d97013 | visible | True | [1920, 1080] |
