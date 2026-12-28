# AbleAuto_tools

Tools for controlling Ableton Live hands-free from a MIDI foot pedal on macOS. Developed with a PaintAudio MIDI Captain STD (10 switches).

## Devices

These are Max for Live devices, so they need Live Suite or Max for Live.

| Device | What it does |
| --- | --- |
| [ModKeys](devices/ModKeys/) | Two mappable buttons that hold Cmd and Shift. Audio effect for the Main track. |
| [PedalTransport](devices/PedalTransport/) | Audio effect for the Main track. Play/stop, continue, record and metronome, plus solo, arm and mute for the selected track. Working in Live; see its notes for test status. |
| [KeyPedal](devices/KeyPedal/) | MIDI effect for a MIDI track. Turns two pedals into modifier keys or shortcuts, with hold, toggle and tap modes. |

Each folder has its own install notes. If a folder has a `.js` file, keep it next to the `.amxd`.

See [docs/pedal-setup.md](docs/pedal-setup.md) for the planned switch layout and test steps.

## Known issue in older copies

Early builds left `osascript` helpers running at 100% CPU after Live closed. The helper tested `d.length === 0`, but macOS's JavaScript scripting returns the length as text, so the test never matched. The versions here use `+d.length ===0`.

A frozen `.amxd` carries its own copy of the script, so replacing the `.js` file does not fix it. Replace the `.amxd` as well.

ModKeys was tested in Live 12.4.17 on 2026-12-27: its helper stayed idle while Live was open and exited when Live quit. KeyPedal has only been tested by running its helper outside Live.

## License

Released under the [MIT License](LICENSE).
