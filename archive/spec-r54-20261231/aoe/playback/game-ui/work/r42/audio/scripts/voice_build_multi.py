#!/usr/bin/env python3
"""R42-VOI-04: decode all sound candidates of the three Wwise Random (Normal) containers.

Evidence: wwiser XML dump of bank 0x0ddf6936 -> containers 1803405 / 796235772 / 541720857 are
eRandomMode=Random(0), eRandomMode=Normal(0), fEqualWeight children with CAkPlayList weights 50000.
Read-only on the game install; writes cand/audio/voice/<key>.<soundObjectHex>.wav and a result json.
"""
import sys, os, struct, json, subprocess, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(HERE)
WS = "/Users/yangjunmin/dsh-workspaces/aoe"
sys.path.insert(0, os.path.join(WS, "playback/audio/scripts"))
import wwise_lib as W

GAME = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data")
WW = os.path.join(GAME, "wwise")
BASE = os.path.join(WW, "Base.pck")
BANK0 = 0x0ddf6936
TOOLS = os.path.join(WS, "playback/game-ui/work/r30/wave1/r30-voice/tools")
WEM2WAV = os.path.join(TOOLS, "wem2wav.cjs")

KEYS = ["under_attack_conversion", "under_attack_animals", "random_laugh"]

def main():
    pk = W.parse_akpk(BASE, root=WW)
    be = next(b for b in pk.banks if b.id == BANK0)
    data = W.read_entry(BASE, be)
    objs = W.parse_hirc(W.hirc_raw(data))
    byid = {}
    for o in objs:
        if len(o.body) >= 4:
            byid.setdefault(struct.unpack_from("<I", o.body, 0)[0], o)
    didx = {m: (o, l) for m, o, l in W.didx_entries(data)}
    dchunk = next(c for c in W.bank_chunks(data) if c.tag == "DATA")
    man = json.load(open(os.path.join(WS, "playback/game-ui/public/audio/voice-manifest.json")))
    byKey = {e["key"]: e for e in man["entries"]}

    outdir = os.path.join(AUDIO, "cand", "audio", "voice")
    os.makedirs(outdir, exist_ok=True)
    wemdir = os.path.join(AUDIO, "logs", "wems")
    os.makedirs(wemdir, exist_ok=True)
    result = {"schema": "r42-voice-multi/1", "source": "Base.pck bank 0x0ddf6936", "keys": {}}
    for key in KEYS:
        e = byKey[key]
        rows = []
        for c in e["candidates"]:
            so = int(c["soundObject"], 16)
            mid = int(c["mediaId"], 16)
            o = byid.get(so)
            assert o is not None and o.type == 2, (key, hex(so))
            assert struct.unpack_from("<I", o.body, 9)[0] == mid, (key, hex(so), hex(mid))
            assert mid in didx, (key, hex(mid))
            off, ln = didx[mid]
            wem = data[dchunk.body_offset + off:dchunk.body_offset + off + ln]
            wem_path = os.path.join(wemdir, "%s.%08x.wem" % (key, so))
            open(wem_path, "wb").write(wem)
            wav_path = os.path.join(outdir, "%s.%08x.wav" % (key, so))
            r = subprocess.run(["node", WEM2WAV, wem_path, wav_path], capture_output=True, text=True)
            if r.returncode != 0 or not os.path.exists(wav_path):
                rows.append(dict(soundObject=c["soundObject"], error=(r.stderr or "")[-300:]))
                continue
            raw = open(wav_path, "rb").read()
            pos = 12; sr = ch = bits = 0; dsz = 0
            while pos + 8 <= len(raw):
                cid = raw[pos:pos + 4]; csz = struct.unpack_from("<I", raw, pos + 4)[0]
                if cid == b"fmt ":
                    tag, ch, sr, avg, ba, bits = struct.unpack_from("<HHIIHH", raw, pos + 8)
                elif cid == b"data":
                    dsz = csz; break
                pos += 8 + csz + (csz & 1)
            frames = dsz // max(1, ch * (bits // 8))
            rows.append(dict(soundObject=c["soundObject"], mediaId=c["mediaId"], wemBytes=len(wem),
                             wemSha256=hashlib.sha256(wem).hexdigest(), wav="/audio/voice/" + os.path.basename(wav_path),
                             wavBytes=len(raw), wavSha256=hashlib.sha256(raw).hexdigest(),
                             sampleRate=sr, channels=ch, bits=bits, frames=frames, durationS=round(frames / sr, 3)))
        result["keys"][key] = rows
        print(key, len(rows), [x.get("durationS") for x in rows])
    open(os.path.join(AUDIO, "results", "voice-multi-decode.json"), "w").write(json.dumps(result, indent=1))

if __name__ == "__main__":
    main()
