#!/usr/bin/env python3
"""Checks the built device outside Live: file layout, wiring, and what each press does.

This simulates the few Max objects used. It does not replace a test in Live.
"""
import json, struct, pathlib, collections
raw = (pathlib.Path(__file__).resolve().parent.parent / "devices/PedalTransport/PedalTransport.amxd").read_bytes()
assert raw[:4] == b"ampf" and raw[8:12] == b"aaaa" and raw[24:28] == b"ptch"
assert struct.unpack("<I", raw[28:32])[0] == len(raw) - 32
P = json.loads(raw[32:].rstrip(b"\0"))["patcher"]
B = {b["box"]["id"]: b["box"] for b in P["boxes"]}
assert len(B) == len(P["boxes"])
out = collections.defaultdict(list)
for l in P["lines"]:
    (a, o), (b, i) = l["patchline"]["source"], l["patchline"]["destination"]
    assert o < B[a]["numoutlets"] and i < B[b]["numinlets"], (B[a], B[b])
    out[a, o].append((b, i))

song = dict(is_playing=0, record_mode=0, metronome=0)
t1, t2 = dict(name="Cello", solo=0, arm=0, mute=0), dict(name="Main")
t0 = dict(name="First", solo=0, arm=0, mute=0)
ids = {1: song, 2: t0, 3: t1, 9: t2}
world = {"live_set": 1, "live_set master_track": 9, "live_set tracks 0": 2, "live_set view selected_track": 9}
state, calls, lamps, timers = collections.defaultdict(dict), [], {}, []

def send(n, o, v):
    for b, i in out[n, o]: recv(b, i, v)

def notify(target, prop):
    for n, s in list(state.items()):
        if B[n].get("text", "") == f"live.observer {prop}" and s.get("obj") is target: send(n, 0, [target[prop]])

def recv(n, i, v):
    b, s = B[n], state[n]; c = b["maxclass"]; t = b.get("text", "").split()
    if c == "message":
        r = [v[0] if x == "$1" else x for x in t]
        return send(n, 0, r)
    if c == "panel": lamps[n] = v[1:]; return
    if c == "comment": s["text"] = v[1]; return
    k = t[0]
    if k == "t":
        for o in range(len(t) - 2, -1, -1): send(n, o, ["bang"] if t[o + 1] == "b" else v)
    elif k == "delay": timers.append(n)
    elif k == "live.path": s["path"] = " ".join(v[1:]); m = ["id", world[s["path"]]]; send(n, 1, m); send(n, 0, m)
    elif k == "gate":
        if i == 0: s["open"] = int(v[0])
        elif s.get("open"): send(n, 0, v)
    elif k == "deferlow": send(n, 0, v)
    elif k == "prepend": send(n, 0, t[1:] + v)
    elif k == "route":
        assert v[0] in t[1:]; send(n, t[1:].index(v[0]), v[1:])
    elif k == "sel":
        x = str(int(v[0])); send(n, *((t[1:].index(x), ["bang"]) if x in t[1:] else (len(t) - 1, v)))
    elif k == "expr":
        if i == 1: s["b"] = v[0]
        else: send(n, 0, [int(v[0] != s["b"] and v[0] > 0)])
    elif k == "==": send(n, 0, [int(v[0] == int(t[1]))])
    elif k == "live.observer":
        assert i == 1 and v[0] == "id"; s["obj"] = o = ids[v[1]]
        if t[1] in o: send(n, 0, [o[t[1]]])
    elif k == "live.object":
        if i == 1: assert v[0] == "id"; s["obj"] = ids[v[1]]; return
        ob = s["obj"]
        if v[0] == "get":
            if v[1] in ob: send(n, 0, [v[1], ob[v[1]]])
        elif v[0] == "set": calls.append(" ".join(map(str, v))); ob[v[1]] = v[2]; notify(ob, v[1])
        elif v[0] == "call": calls.append(v[1]); ob["is_playing"] = int(v[1] != "stop_playing"); notify(ob, "is_playing")
    else: raise SystemExit(f"no rule for {k}")

btn = {b["varname"]: n for n, b in B.items() if b["maxclass"] == "live.text"}
val = collections.Counter()
def press(name):
    calls.clear(); val[name] ^= 1; send(btn[name], 0, [val[name]]); return list(calls)

for n in btn: assert press(n) == [], "a button acted before the device was ready"
send(next(n for n, b in B.items() if b.get("text") == "live.thisdevice"), 0, ["bang"])
for n in btn: assert press(n) == [], "a button acted during the start-up delay"
for n in timers: send(n, 0, ["bang"])
path = next(n for n, s in state.items() if s.get("path") == "live_set view selected_track")
def select(i): send(path, 1, ["id", i])
lbl = next(b["id"] for b in B.values() if b.get("text") == "no track")
assert state[lbl]["text"] == "First", "must start on the first track when Main is selected"
press("Arm"); assert t0["arm"] == 1
select(3); assert state[lbl]["text"] == "Cello"
for name, a, b in [("Play Stop", "start_playing", "stop_playing"), ("Continue", "continue_playing", "stop_playing"),
                   *[(n, f"set {p} 1", f"set {p} 0") for n, p in
                     [("Record", "record_mode"), ("Metronome", "metronome"), ("Solo", "solo"), ("Arm", "arm"), ("Mute", "mute")]]]:
    assert (press(name), press(name)) == ([a], [b]), name
song["is_playing"] = 1; assert press("Record") == ["set record_mode 1"]
assert press("Record") == ["set record_mode 0", "stop_playing"], "stopping a recording must stop playback"
assert song["is_playing"] == 0
song["metronome"] = 1; assert press("Metronome") == ["set metronome 0"], "must follow changes made in Live"
press("Solo"); assert t1["solo"] == 1
select(9); assert state[lbl]["text"] == "Cello", "selecting Main must keep the last track"
assert press("Arm") == ["set arm 1"] and press("Mute") == ["set mute 1"] and press("Solo") == ["set solo 0"]
assert t1 == dict(name="Cello", solo=0, arm=1, mute=1)
select(2); assert press("Solo") == ["set solo 1"] and t0["solo"] == 1 and t1["solo"] == 0
assert not [b for b in B.values() if "node.script" in b.get("text", "") or b.get("text", "").startswith("js")]
print("ok: file layout, wiring, start-up guard, all 7 buttons, track switching, Main skipped, no helper process")
