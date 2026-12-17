# Omniscan 450 FS in Stonefish

Stonefish has no single-beam profiler. Its forward-looking sonar (`fls`) set to one beam
stands in for it: `fs450_port_sf` in `vehicles/alpha_img.scn` of
[world_of_stonefish](https://github.com/GSO-soslab/world_of_stonefish). The
`stonefish_bridge` node of the `cerulean_omniscan450fs_stonefish` package in
[cerulean_omniscan450fs](https://github.com/GSO-soslab/cerulean_omniscan450fs) turns its
image into the driver's topics, with the same node name and detection settings, so
`/alpha_img/fs450_port/*` looks the same in simulation as on the vehicle.
`include/simulation.launch.py` starts the bridge and a waterfall view.

Manufacturer values are in [fs450.md](fs450.md).

| Spec | Real sensor | Simulation | Parity |
|---|---|---|---|
| Horizontal beam width | 0.8 deg | `horizontal_fov="0.8"`, `beams="1"` | exact |
| Vertical beam height | 50 deg | `vertical_fov="50.0"` | exact |
| Ping rate | up to 20 Hz | `rate="20.0"` | exact, the maximum |
| Range window | config `start_m`/`length_m` (0-5 m) | `range_min="0.1" range_max="5.0"` | Stonefish needs a minimum above 0 |
| Samples per ping | config `num_samples` (600) | `bins="600"` | exact |
| Echo level | dB from the sonar | 8-bit rendered intensity, mapped to dB | approximate, see below |
| Noise | the sonar's | `noise multiplicative="0.01" additive="0.02"` | approximate |
| Near-field beam spreading (under 5 m) | wider beam, sidelobes | not modelled | missing |
| Frequency, pulse, gain | 450 kHz, settable | not modelled, the profile reports 0 | missing |

## Echo level

Stonefish renders an intensity from 0 to 255. The bridge takes it as an amplitude, 255 at
0 dB, so `power_db = 20 log10(I / 255)`. Where the beam hits nothing Stonefish renders
exactly 0, unlike a real sonar's noise floor, so every sample is raised to at least
`stonefish.noise_floor_db` (-40 dB). Without that floor the detectors' noise estimate is
the bottom of the scale and Stonefish's noise spikes are reported as returns.

Detection thresholds tuned in simulation do not carry over to the real sonar.

## Frames

`fs450_port_link` in the URDF and `fs450_port_sf` in the scenario are the same placeholder
mount: `-0.05 0.0 -0.12` in `nose_tip_link`, which is `-0.05 0.0 0.12` in the Stonefish
`Base` frame (FRD), looking forward. Change both together. The bridge stamps its
messages with `alpha_img/fs450_port_link`.

## Topics

| Topic | Source |
|---|---|
| `/alpha_img/stonefish/fs450_port/image` | Stonefish FLS, mono8, bins x 2 (the one beam twice), far range in row 0 |
| `/alpha_img/fs450_port/profile`, `range`, `detection`, `scan` | `stonefish_bridge`, as from the real driver |
| `/alpha_img/fs450_port/waterfall` | `profile_waterfall` (driver package) |

The bridge's `stonefish.range_min_m` and `stonefish.range_max_m` (set in
`include/simulation.launch.py`) must match `range_min` and `range_max` of the sensor.

## Checked in Stonefish (2026-12-16)

- One-beam FLS against static targets, sensor fixed 2 m deep, 0.5-8 m window:
  - a post 2.75 m ahead: return from 2.74 m;
  - a post 6.3 deg off axis: not seen, while a 30 deg reference FLS sees it;
  - a wall 5.75 m ahead: return from 5.78 m, spreading to 6.3 m from the parts of the
    wall above and below the axis (5.75 m / cos 25 deg = 6.34 m);
  - a seabed 2 m below: weak return from about 4.7 m (2 m / sin 25 deg = 4.73 m).
- `alpha_img` in `ocean_img` with `include/simulation.launch.py`: all of
  `/alpha_img/fs450_port/*` published at 20 Hz in frame `alpha_img/fs450_port_link`.
- The vehicle fixed at the surface in open water: no detection. Fixed 5 m deep with a
  wall 3.10 m ahead of the sensor: detected at 3.09 m, SNR 38 dB.
- `peak` missed the simulated wall: the wall return is wider than its background window
  (`peak.background_samples`, 20), so the window includes the rising edge. `threshold`,
  `cfar` and `rise` found it.
