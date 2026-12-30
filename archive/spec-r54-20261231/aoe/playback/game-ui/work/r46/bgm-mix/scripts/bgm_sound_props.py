# Read-only bank probe: for the four BGM media sourceIDs, extract the owning CAkSound/CAkMusicTrack/CAkMusicSegment
# static properties: Volume (pID 0), OverrideBusId, DirectParentID, plus any RTPC curves.
import re, json, sys
B = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/banks/'
TARGETS = {'A': '752453982', 'B': '253623142', 'C': '156706476', 'D': '903478877'}
files = ['x_4dd01702/banks.xml', 'x_61a7d0be/banks.xml', 'x_1dfb86e3/banks.xml', 'x_61a7d0be/banks.xml']
for key, sid in TARGETS.items():
    for fn in ['x_4dd01702/banks.xml', 'x_61a7d0be/banks.xml', 'x_1dfb86e3/banks.xml']:
        L = open(B + fn, encoding='utf-8', errors='ignore').read().splitlines()
        for i, l in enumerate(L):
            if f'name="sourceID" value="{sid}"' in l:
                # walk back to the object start (CAkSound or CAkMusicTrack source entry)
                # find nearest object with name CAkSound/CAkMusicTrack above
                obj = None; depth = 0
                for j in range(i, max(0, i - 1500), -1):
                    mm = re.search(r'<object name="(CAkSound|CAkMusicTrack|CAkMusicSegment)" index="(\d+)"', L[j])
                    if mm: obj = (mm.group(1), mm.group(2), j); break
                print('=' * 10, key, 'in', fn, 'line', i + 1, 'object', obj[:2] if obj else None)
                if obj:
                    s = obj[2]
                    # print key fields within this object until next <object name="CAk or CAkMusicSegment
                    block = []
                    k = s
                    while k < len(L) and k < s + 4000:
                        if k > s and re.search(r'<object name="(CAkSound|CAkMusicTrack|CAkMusicSegment|CAkMusicSwitchCntr|CAkRanSeqCntr)" index=', L[k]): break
                        block.append(L[k]); k += 1
                    txt = '\n'.join(block)
                    for fld in ('ulID', 'Volume', 'OverrideBusId', 'DirectParentID', 'uNumFx', 'bIsMusic', 'bOverrideBusVOlume', 'bIsOverrideParentFX'):
                        for mm in re.finditer(rf'name="{fld}" value="([^"]+)"', txt):
                            pass
                    # targeted print
                    for ln in block:
                        if re.search(r'name="(ulID|Volume|OverrideBusId|DirectParentID|uNumFx|bIsOverrideParentFX|bOverrideParentVolume|bOverrideParentBus|bIsBackgroundMusic)"', ln):
                            print('  ', ln.strip()[:110])
                    # RTPC in the object
                    if 'name="RTPCID"' in txt:
                        print('   has RTPC:')
                        for mm in re.finditer(r'name="RTPCID" value="(\d+)"', txt): print('      RTPCID', mm.group(1))
                break
