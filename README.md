# Automated Gel Excision, Proof of Concept
## (02761A Project @ CMU)

Detect blue gel regions from a USB-camera image, then use an Opentrons OT-2 to cut and lift each piece. Each detected region is cut and lifted before moving to the next.

Both protocol files used must define `run(protocol)` and reference the injected `BBOX` variable:

- `cut.py`: unpack `cy, cx, half_height, half_width = BBOX`. Use `cx, cy` for the cut center and double the half-dimensions for the full cut width and length.
- `lift.py`: unpack `cy, cx = BBOX`. Use `cx, cy` for the pickup's x/y offsets.

All values are in millimeters; centers are relative to the gel box center. `BBOX` is supplied automatically; do not hardcode it in the protocol files.

See cut.py and lift.py in this repo as examples.

Set `ROBOT_IP` in `main.py` and prepare the camera, labware, tips, and pipettes required by the protocols. The current camera capture uses Windows DirectShow. From this directory, run:

```sh
python main.py --cutting-protocol cut.py --lifting-protocol lift.py
```

Close the detection plot to continue with robot execution.
