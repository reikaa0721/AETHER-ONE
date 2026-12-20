# AETHER ONE

**Space is now a destination.**  
太空，从此触手可及。

A 76-second fictional future engineering concept film set in 2078. AETHER, Pacific Zero, Meridian and service AE 01 are fictional. This is a design study, not an announcement of an operating system or a claim about the feasibility of a space elevator.

2078 年，在赤道海上基站「太平洋零号港」登舱，乘坐 AE 01 前往地球静止轨道的「子午线站」。这是虚构的未来工程概念宣传片。材料、运力和服务安排均属设想。

## Film

The release is 1920 × 1080, 60 fps, H.264 / BT.709 with a 48 kHz stereo AAC mix and a switchable Simplified Chinese subtitle track. The browser player also reads a WebVTT sidecar. The film has no spoken narration.

| Time | Direction | Implementation |
| --- | --- | --- |
| 00–12 | Gravity, ignition and ascent | passage.py · layered procedural noise and perspective ribbon |
| 12–18 | Climber and orbital reveal | climb.py · hub.py · ModernGL with EGL |
| 18–32 | Braided yarn, traction, floating port and hub | fiber.cpp · fiber.py · climb.py · anchor.py · hub.py |
| 32–46 | Altitude, service, drive and routes | graphics.py · design.py |
| 46–60 | Boarding, window and arrival | graphics.py · cabin.py · hub.py |
| 60–70 | Network and system pullback | hub.py · graphics.py · climb.py |
| 70–76 | Silence and signature | design.py · music/score.py |

The final scale drawing uses a 6,378 km equatorial Earth radius, a 35,786 km geostationary altitude and a hypothetical tip altitude of about 100,000 km. The tether continues beyond the hub to a counterweight. Line widths, vehicle and marker sizes are enlarged for visibility. Journey times, the orbital network and ascent are condensed. The 100% electric claim refers to traction.

## Rendering from source

Use Linux with Python 3.12, FFmpeg with libx264, g++, Mesa EGL and DejaVu Sans. On Debian or Ubuntu install the system packages ffmpeg, g++, libegl1, libgl1-mesa-dri and fonts-dejavu-core. Run commands from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
bash render.sh
```

The job generates the original WAV from scratch, renders independent 60 fps sections, then muxes them with subtitles into public/AETHER-ONE.mp4. Intermediate files stay in work/. To inspect an edit, render a contact sheet or a specific shot.

```sh
python film.py sheet preview.jpg 3 9 13 15 19 24 27 31 35 38 40 45 48 53 58 61 67 69 73
mkdir -p work
bash batch.sh 22-26
```

film.py is the master clock. planet.cpp projects and shades the Earth maps into high-resolution background plates. earth.py caches and animates the plates. The foreground models, ribbon, water, clouds, card, insignia, text and effects are rendered by code. Blue Meridian is an original synthesized score in 4/4 at 120 BPM. music/score.py creates the instruments, rhythmic sequence, mechanical cues, stereo reverberation and dynamics without audio samples.

## Asset credits

* [Solar System Scope](https://www.solarsystemscope.com/textures/) 8K Earth day, night and cloud maps, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The maps are projected, layered, recolored and relit in the film. [Day](https://www.solarsystemscope.com/textures/download/8k_earth_daymap.jpg) · [Night](https://www.solarsystemscope.com/textures/download/8k_earth_nightmap.jpg) · [Clouds](https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg).
* [Inter](https://github.com/google/fonts/tree/main/ofl/inter) by the Inter Project Authors, SIL Open Font License 1.1. See assets/OFL.txt. The headrest marking uses the system DejaVu Sans font.
* Workflow reference [PriceMemo tutorial](https://ai.pricememo.cn/skills/gpt-6-3-astra-codex-video-tutorial). No reference video or audio was incorporated.

## Playback without rendering

Run `bash publish.sh` to reassemble and verify the exact screening master from the binary parts in master/. Then run `python -m http.server 3000 --directory public` to watch the film locally. The Vercel build runs the same checksum-verified assembly. Reassembly replaces a local render in public/, so copy any changes you want to keep first.
