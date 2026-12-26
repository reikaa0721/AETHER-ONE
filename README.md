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

The job generates the original WAV from scratch, renders independent 60 fps sections, then muxes them with subtitles into public/Director.mp4. Intermediate files stay in work/. To inspect an edit, render a contact sheet or a specific shot.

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

## Run the full experience

The [AETHER site](https://aether-one-puce.vercel.app) is a bilingual exhibition set in 2078. It includes the original film, a director’s cut, a WebGL 2 station viewer, an interactive cabin window and a simulated service desk.

Use Node.js 22 or 24 and Bash. No npm install or secret credentials are required.

```sh
bash publish.sh
node --test tests/operations.test.js
node lib/dev.js
```

Open http://127.0.0.1:3000. The assembly script reconstructs both screening masters from the binary parts in master/ and verifies their checksums. It overwrites any local copies of these two MP4s in public/.

* The director’s cut is [Director.mp4](https://aether-one-puce.vercel.app/Director.mp4). It adds animated fiber cross sections, part tracking, a day and night dial, orbital geometry and a revised brand reveal. The Python sources on main render this cut.
* The [original](https://aether-one-puce.vercel.app/AETHER-ONE.mp4) stays at the launch URL. Its renderer is preserved at commit d7e406b.
* The cuts share a timeline with separate WebVTT captions. The current director’s cut includes a braking approach to the docking lock, a moving sunset over seat 04A and a redesigned boarding pass. The previous director’s master is preserved at 58f1550. Open the player to switch versions at the current time, jump to a chapter or download the selected file.

### Configuration

See [Operations](lib/OPERATIONS.md) for GET /api/status, POST /api/pass and timetable settings. The SVG is generated on demand, with no booking database or actual seat allocations.

Vercel serves public/ as static files plus functions from api/. The build command is bash publish.sh. For a manual deployment without a Git integration, include the API and library modules in the deployment source and materialize the static files and both sets of master parts from the same pinned commit before running the build.

### Website assets

Run `python artwork.py` and `python public/twin/export.py` from the root with the rendering dependencies installed to regenerate the artwork and station geometry. The sound toggle loops a 12-second faded passage from the score at 00:46. The website uses a Latin subset of Inter under the license in public/art/OFL.txt.
