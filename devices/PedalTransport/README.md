# PedalTransport: pedal control for Live's transport and selected track

**Status: untested in Live.** Its file structure and button logic have only been checked outside Live.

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
- Solo, Arm and Mute follow the selected track. They do nothing while Main is selected, and Arm does nothing on tracks that can't be armed.
- Solo doesn't clear other solos.
- Don't map one switch to both this and another play/stop device. The two would cancel out.
- Undo may be able to replay a button press, because Live can record mapped button changes in its undo history. Test this before relying on it.

## Changing it

Edit `tools/build_pedaltransport.py`, then run it and `tools/check_pedaltransport.py`.
