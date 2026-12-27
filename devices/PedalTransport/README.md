# PedalTransport: pedal control for Live's transport and selected track

**Status:** The first version was tried in Live 12.4.17 on 2026-12-27 with no problems reported. On the same day the pedal setup, including Record stopping playback, was reported working in Live. The newest change, which keeps the last track when Main is selected, has not been separately confirmed there.

A Max for Live audio effect for the Main track. Audio passes straight through. It uses only Live's own API, so it has no script file and no helper process.

| Button | What a press does |
| --- | --- |
| Play / Stop | Starts from the insert marker, or stops if Live is playing |
| Continue | Carries on from where Live stopped, or stops if Live is playing |
| Record | Turns Arrangement Record on. Pressing it again turns recording off and stops playback |
| Metronome | Turns the metronome on or off |
| Solo, Arm, Mute | Switches that setting on the selected track |

The strip under each button shows Live's real state, including changes made with the mouse. Continue has no strip.

## Install

1. Drag `PedalTransport.amxd` onto the Main track.
2. Wait two seconds. The buttons ignore presses while the device loads, so that opening a set can't start playback or recording.
3. Press Cmd-M, click a button, press its pedal switch, and repeat for the others. Press Cmd-M again.

## Notes

- Set these switches to send **Notes**, not CCs. A CC that sends 127 on press and 0 on release would act twice.
- Solo, Arm and Mute follow the selected track. The device shows that track's name. If Main is selected, they keep acting on the last other track, or on the first track if none has been selected yet. Arm does nothing on tracks that can't be armed.
- Solo doesn't clear other solos.
- Map each switch to only one device per function. For example, if the same note drives Solo here and in Futility, the two cancel out.
- Live can't MIDI-map Program Change messages, so a switch that sends PC won't work.
- Live may record mapped button changes in its undo history, so undo could replay a press. No problem was reported in the first test.

## Changing it

Edit `tools/build_pedaltransport.py`, then run it and `tools/check_pedaltransport.py`.
