#!/usr/bin/env python3
"""Builds devices/PedalTransport/PedalTransport.amxd (Max for Live audio effect).

Everything is stock Max objects talking to Live's documented API, so there is
no script file and no helper process. Edit this file and re-run to change it.
"""
import json, struct, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "devices/PedalTransport/PedalTransport.amxd"
W, H = 332.0, 169.0
DARK, PANEL, WHITE, DIM = [.10, .11, .14, 1.], [.17, .18, .22, 1.], [.93, .94, .96, 1.], [.60, .63, .70, 1.]
boxes, lines = [], []
count = 0


def box(maxclass, nin, nout, text=None, **kw):
    global count
    oid = kw.pop("oid", None)          # later additions name themselves, so the buttons keep their ids
    if oid is None:
        count += 1
        oid = f"obj-{count}"
    b = dict(id=oid, maxclass=maxclass, numinlets=nin, numoutlets=nout,
             patching_rect=[30. + 170 * (len(boxes) % 8), 200. + 30 * (len(boxes) // 8), 160., 22.])
    if nout: b["outlettype"] = [""] * nout
    if text is not None: b["text"] = text
    b.update(kw)
    boxes.append({"box": b})
    return oid


def obj(text, nin, nout, **kw): return box("newobj", nin, nout, text, **kw)
def msg(text, **kw): return box("message", 2, 1, text, **kw)
def wire(a, o, b, i=0): lines.append({"patchline": {"source": [a, o], "destination": [b, i]}})
def shown(*r): return dict(presentation=1, presentation_rect=[float(x) for x in r])


def label(text, rect, color, size=10., just=0):
    return box("comment", 1, 0, text, fontname="Arial", fontsize=size, textcolor=color,
               textjustification=just, **shown(*rect))


# Audio passes straight through.
pin, pout = obj("plugin~", 2, 2, outlettype=["signal"] * 2), obj("plugout~", 2, 2, outlettype=["signal"] * 2)
wire(pin, 0, pout, 0); wire(pin, 1, pout, 1)

label("PedalTransport", (10, 5, 150, 18), WHITE, 11.)

# Start-up: find the song and the selected track, then open the button gates
# last so values restored with the Live set can't start playback or recording.
ready = obj("live.thisdevice", 1, 3)
start = obj("t b b b b b", 1, 5)      # runs right to left
song, track = obj("live.path", 1, 3), obj("live.path", 1, 3)
m_song, m_track = msg("path live_set"), msg("path live_set view selected_track")
wait, opened = obj("delay 1500", 2, 1), msg("1")
wire(ready, 0, start); wire(start, 4, m_song); wire(start, 1, m_track); wire(start, 0, wait)
wire(m_song, 0, song); wire(m_track, 0, track); wire(wait, 0, opened)
newtrack = obj("t l b", 1, 2)          # clear the lamps, then pass on the new id

# Clicking this device selects Main, which has no solo, arm or mute. So skip
# Main and keep the last ordinary track. Until one is selected, use the first.
main, first = obj("live.path", 1, 3, oid="obj-210"), obj("live.path", 1, 3, oid="obj-211")
m_main = msg("path live_set master_track", oid="obj-212")
m_first = msg("path live_set tracks 0", oid="obj-213")
main_id, sel_id = obj("route id", 2, 2, oid="obj-214"), obj("route id", 2, 2, oid="obj-215")
split = obj("t i i", 1, 2, oid="obj-216")
usable = obj("expr ($i1 != $i2) && ($i1 > 0)", 2, 1, oid="obj-217")
keep, again = obj("gate", 2, 1, oid="obj-218"), obj("prepend id", 1, 1, oid="obj-219")
wire(start, 3, m_main); wire(start, 2, m_first); wire(m_main, 0, main); wire(m_first, 0, first)
wire(main, 1, main_id); wire(main_id, 0, usable, 1); wire(first, 0, newtrack)
wire(track, 1, sel_id); wire(sel_id, 0, split); wire(split, 1, usable); wire(usable, 0, keep, 0)
wire(split, 0, keep, 1); wire(keep, 0, again); wire(again, 0, newtrack)

name_obs, name_set = obj("live.observer name", 2, 2), obj("prepend set", 1, 1)
name_lbl = label("no track", (10, 112, 72, 34), WHITE, 11.)
label("ACTS ON TRACK", (10, 97, 74, 16), DIM, 8.)
wire(newtrack, 0, name_obs, 1); wire(name_obs, 0, name_set); wire(name_set, 0, name_lbl)


def button(name, text, prop, rect, rgb, on_track=False, action=None, lamp=True, stop_after=False):
    x, y, w, h = rect
    src = (newtrack, 0) if on_track else (song, 1)
    # Both states look the same: the lamp shows Live's real state.
    b = box("live.text", 1, 2, text, texton=text, varname=name, parameter_enable=1, mode=1,
            fontname="Arial", fontsize=11., rounded=5.,
            activebgcolor=PANEL, activebgoncolor=PANEL, activetextcolor=WHITE, activetextoncolor=WHITE,
            bgcolor=PANEL, bgoncolor=PANEL, textcolor=WHITE,
            saved_attribute_attributes=dict(valueof=dict(
                parameter_enum=["val1", "val2"], parameter_initial=[0], parameter_initial_enable=1,
                parameter_longname=name, parameter_shortname=name, parameter_mmax=1,
                parameter_modmode=0, parameter_type=2)),
            **shown(x, y, w, h - 8))
    gate, bang, later = obj("gate", 2, 1), obj("t b", 1, 1), obj("deferlow", 1, 1)
    ask, live, reply = msg(f"get {prop}"), obj("live.object", 2, 1), obj("route record_mode is_playing", 3, 3) if stop_after else obj(f"route {prop}", 2, 2)
    wire(opened, 0, gate, 0); wire(b, 0, gate, 1); wire(gate, 0, bang); wire(bang, 0, later)
    wire(later, 0, ask); wire(ask, 0, live); wire(src[0], src[1], live, 1); wire(live, 0, reply)
    if action:                         # stopped -> action, playing -> stop
        pick, go, stop = obj("sel 0 1", 3, 3), msg(f"call {action}"), msg("call stop_playing")
        wire(reply, 0, pick); wire(pick, 0, go); wire(pick, 1, stop); wire(go, 0, live); wire(stop, 0, live)
    elif stop_after:                   # off -> on; on -> off, then stop if Live is playing
        pick, on, off_seq = obj("sel 0 1", 3, 3), msg(f"set {prop} 1"), obj("t b b", 1, 2, oid="obj-201")
        off, ask_play = msg(f"set {prop} 0", oid="obj-202"), msg("get is_playing", oid="obj-203")
        playing, stop = obj("sel 1", 2, 2, oid="obj-204"), msg("call stop_playing", oid="obj-205")
        wire(reply, 0, pick); wire(pick, 0, on); wire(on, 0, live); wire(pick, 1, off_seq)
        wire(off_seq, 1, off); wire(off, 0, live); wire(off_seq, 0, ask_play); wire(ask_play, 0, live)
        wire(reply, 1, playing); wire(playing, 0, stop); wire(stop, 0, live)
    else:                              # flip whatever Live reports now
        flip, put = obj("== 0", 2, 1), msg(f"set {prop} $1")
        wire(reply, 0, flip); wire(flip, 0, put); wire(put, 0, live)
    if lamp:
        off = "bgcolor 0.28 0.30 0.35 1."
        led = box("panel", 1, 0, mode=0, rounded=2, bgcolor=[.28, .30, .35, 1.], **shown(x, y + h - 5, w, 4))
        obs, pick = obj(f"live.observer {prop}", 2, 2), obj("sel 0 1", 3, 3)
        m_off, m_on = msg(off), msg("bgcolor %s %s %s 1." % rgb)
        wire(src[0], src[1], obs, 1); wire(obs, 0, pick); wire(pick, 0, m_off); wire(pick, 1, m_on)
        wire(m_off, 0, led); wire(m_on, 0, led)
        if on_track: wire(newtrack, 1, m_off)


GREEN, RED, BLUE, AMBER = (.30, .85, .45), (.95, .28, .28), (.35, .65, 1.), (1., .72, .20)
button("Play Stop", "Play / Stop", "is_playing", (10, 30, 72, 58), GREEN, action="start_playing")
button("Continue", "Continue", "is_playing", (90, 30, 72, 58), GREEN, action="continue_playing", lamp=False)
button("Record", "Record", "record_mode", (170, 30, 72, 58), RED, stop_after=True)
button("Metronome", "Metronome", "metronome", (250, 30, 72, 58), AMBER)
button("Solo", "Solo", "solo", (90, 98, 72, 58), BLUE, True)
button("Arm", "Arm", "arm", (170, 98, 72, 58), RED, True)
button("Mute", "Mute", "mute", (250, 98, 72, 58), AMBER, True)
box("panel", 1, 0, mode=0, rounded=0, background=1, bgcolor=DARK, **shown(0, 0, W, H))

params = {b["box"]["id"]: [b["box"]["varname"]] * 2 + [0] for b in boxes if b["box"].get("parameter_enable")}
patcher = dict(
    fileversion=1, appversion=dict(major=9, minor=1, revision=5, architecture="x64", modernui=1),
    classnamespace="box", rect=[100., 100., 1420., 760.], openrect=[0., 0., W, H], openrectmode=0,
    openinpresentation=1, default_fontsize=10., default_fontname="Arial", gridsize=[8., 8.], devicewidth=W,
    description="Pedal buttons for Live's transport and the selected track",
    boxes=boxes, lines=lines, parameters=dict(params, inherited_shortname=1), latency=0,
    project=dict(version=1, creationdate=3874081743, modificationdate=3874081743, viewrect=[0., 0., 300., 500.],
                 autoorganize=1, hideprojectwindow=1, showdependencies=1, autolocalize=0,
                 contents=dict(patchers={}), layout={}, searchpath={}, detailsvisible=0,
                 amxdtype=int.from_bytes(b"aaaa", "big"), readonly=0, devpathtype=0, devpath=".",
                 sortmode=0, viewmode=0, includepackages=0),
    autosave=0)
data = json.dumps(dict(patcher=patcher), indent=1).encode() + b"\n\0"
if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(b"ampf" + struct.pack("<I", 4) + b"aaaa" + b"meta" + struct.pack("<II", 4, 0)
                    + b"ptch" + struct.pack("<I", len(data)) + data)
    print(f"{OUT.name}: {len(boxes)} objects, {len(lines)} connections, {len(params)} buttons")
