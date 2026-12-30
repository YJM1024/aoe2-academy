| act | URL | mode | loadState | ctx | running 样本 | playing∩running | RMS均值 dBFS | RMS min..max | signal样本 | audio请求（plan/sfx/web/js） | 旧<audio> |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A0_control_default | `:54501/` | — | — | — | 0 | 0 | — | —..— | 0 | 0/0/3/0 | music-A-0x2cd9895e.wav plays=1 paused=false t=21.41 |
| A1_legacy_candidate_default | `:54502/` | legacy | disabled | — | 0 | 0 | — | —..— | 0 | 0/0/3/1 | music-A-0x2cd9895e.wav plays=1 paused=false t=21.695 |
| A2_legacy_candidate_audio1 | `:54502/?audio=1` | webaudio | ready | running | 170 | 165 | -23.96 | -40.17..-14.32 | 165 | 1/21/4/1 | — |
| A3_promote_default_pregesture | `:54503/` | webaudio | ready | suspended | 0 | 0 | — | —..— | 0 | 1/21/0/1 | — |
| A4_promote_default_mix_C | `:54503/` | webaudio | ready | running | 216 | 211 | -21.36 | -47.98..-13.10 | 205 | 1/21/1/1 | — |
| A5_promote_pause_seek_resume | `:54503/` | webaudio | ready | running | 328 | 121 | -23.16 | -39.92..-13.66 | 117 | 1/21/1/1 | — |
| A7_promote_audio0 | `:54503/?audio=0` | legacy | disabled | — | 0 | 0 | — | —..— | 0 | 0/0/0/0 | music-A-0x2cd9895e.wav plays=1 paused=false t=20.855 |

| act | AudioContext created/resumed | stats (kept/scheduled/throttled/droppedLate/droppedVoiceCap) | maxVoicesSeen | bgm | musicKeys.realtime |
|---|---|---|---|---|---|
| A0_control_default | 0/0 | —/—/—/—/— | — | — | no |
| A1_legacy_candidate_default | 0/0 | 0/0/0/0/0 | 0 | {"trackId":null} | no |
| A2_legacy_candidate_audio1 | 1/1 | 35/35/111/3/0 | 18 | {"trackId":"C"} | yes |
| A3_promote_default_pregesture | 1/0 | 0/0/0/0/0 | 0 | {"trackId":null} | yes |
| A4_promote_default_mix_C | 1/1 | 65/65/226/11/0 | 21 | {"trackId":"C"} | yes |
| A5_promote_pause_seek_resume | 1/1 | 68/68/249/0/0 | 19 | {"trackId":"C"} | yes |
| A7_promote_audio0 | 0/0 | 0/0/0/0/0 | 0 | {"trackId":null} | no |

A6 BGM tracks (promote default):

| track | frame | playing∩running | RMS均值 | min..max | signal | bgm tracks seen | maxActive | droppedLate/cap/throttled | kept/scheduled | maxVoicesSeen |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 400 | 297 | -30.29 | -44.94..-14.52 | 294 | A | 6 | 0/0/69 | 22/22 | 6 |
| B | 1900 | 90 | -30.14 | -50.64..-12.06 | 85 | B | 7 | 0/0/125 | 53/53 | 8 |
| C | 8635 | 84 | -23.86 | -39.90..-14.27 | 80 | C | 13 | 0/0/206 | 76/76 | 13 |
| D | 9100 | 136 | -23.18 | -46.51..-15.06 | 131 | D | 13 | 0/0/422 | 115/115 | 13 |

A8 lazy vs eager boot:

| boot | mode | loadState | bgmLoadMode | load.ms | sfx loaded/bytes | bgm loaded/bytes | /audio/sfx req | /audio-web req | readyMs | waitLoadMs |
|---|---|---|---|---|---|---|---|---|---|---|
| lazy | webaudio | ready | undefined | 750 | 21/2424350 | 0/0 | 0 | 0 | 1450 | 1 |
| eager | webaudio | ready | undefined | 1626 | 21/2424350 | 4/137225252 | 0 | 0 | 1586 | 250 |
