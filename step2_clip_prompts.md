# Step 2 — Ready-to-Paste Clip Prompts

Each clip below combines the scene prompt, the shared style text and the negative prompt, so you paste each one as-is.

**Settings for every clip:** image-to-video, 10 seconds, 9:16 aspect ratio, highest quality available. If your tool has a separate **Negative prompt** box, paste the NEGATIVE part there; otherwise remove it from the main prompt.

**Start image:** Scene 01 starts from the empty-hillside image (A1). Every later scene starts from the **last frame of the previous clip** you kept. Also upload the reference images listed for each scene as character or element references, if your tool supports them.

**Tool tips:**
- **Kling:** use Image to Video, Professional mode, 10 s. Put the worker sheet (A2) and truck (A3) in Elements.
- **Veo (Flow):** use Frames to Video. If clips are 8 s long, use 8 s and slightly trim later scenes, or extend each clip by 2 s.
- **Runway:** use Gen-4 or newer, image-to-video, 10 s, with A2 and A3 as references.
- **Sora:** use storyboard or image start, 10 s, vertical.
- Make 3–4 takes per scene and keep the one with the cleanest hands, faces and physics before moving on.

Saving a last frame: `ffmpeg -sseof -0.1 -i scene01.mp4 -frames:v 1 scene01_last.png`

---

## SCENE 01 — Truck Arrival (0:00–0:10)

**Start image:** A1 (empty hillside)  
**References:** A1, A2, A3b

```text
Wide establishing shot from a low tripod on the gravel staging area, with the turquoise lake and mountains filling the background. The grey pickup towing the loaded flatbed trailer drives slowly down the gravel access road from upper left, dust rising lightly from the tires. It stops on the staging area. The worker (black cap, grey shirt, cargo trousers, boots) opens the driver door, steps out, pulls on his work gloves and walks to the edge of the slope. He studies the hillside and points toward the build area. Real-time speed. Slight handheld drift during the final 3 seconds. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** the worker stands at the slope edge with his back to camera, the truck parked behind him.

---

## SCENE 02 — Unloading Materials (0:10–0:20)

**Start image:** last frame of the previous scene  
**References:** end frame of 01, A2, A3b

```text
A fixed tripod shot of the staging area at 6× time-lapse. The worker releases the ratchet straps and carries timber boards on his shoulder, rolls cement bags on a hand truck, carries rebar bundles two at a time, and stacks drainage pipes and membrane rolls. A compact telehandler forklift parked at the site lifts the glass A-frame rack off the trailer and sets it on timber skids. The materials end up in neat, separate piles on pallets, with a tarp over the cement. Insert a 2-second real-speed close-up of gloved hands lifting a timber board with visible grain. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** an empty trailer and organised material piles.

---

## SCENE 03 — Hillside Excavation (0:20–0:30)

**Start image:** last frame of the previous scene  
**References:** end frame of 02, A1, A2b

```text
Wide fixed shot from across the slope at 8× time-lapse. A compact yellow tracked excavator digs a rectangular cut into the hillside. The cut is wider and taller at the uphill back wall and opens fully on the lake-facing side. The excavator loads soil into a small tracked dumper, which drives the soil away up the access road and out of frame. The pit grows deeper across the clip. The worker, now in hard hat and hi-vis vest, checks depth with a laser level and grade rod, and stakes string lines. Include a 2-second real-speed close-up of the bucket biting into dark soil and stones. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a clean, terraced excavation with exposed soil walls and an open front toward the lake.

---

## SCENE 04 — Foundation Preparation (0:30–0:40)

**Start image:** last frame of the previous scene  
**References:** end frame of 03, A2b

```text
Medium-high angle from the uphill rim, looking down into the excavation, at 6× time-lapse. The worker rakes the floor level and spreads crushed gravel with a wheelbarrow. A plate compactor vibrates across the gravel. He lays a perforated drainage pipe wrapped in geotextile along the back wall footing. He sets timber formwork boards around the slab perimeter, places rebar chairs and ties a rebar grid with a rebar tying tool. Insert a real-speed close-up of gloved hands twisting a tie wire around crossing bars. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a complete rebar mat inside formwork, ready for the pour.

---

## SCENE 05 — Concrete Foundation (0:40–0:50)

**Start image:** last frame of the previous scene  
**References:** end frame of 04, A2b

```text
Wide shot at 6× time-lapse. A white concrete mixer truck reverses down the access road. Its chute, with an extension, feeds a concrete pump hose into the excavation. The driver stays in the cab. The worker guides the hose as grey wet concrete flows over the rebar. He vibrates it with a poker vibrator, screeds it with a long aluminium straight-edge and smooths it with a bull float. Insert a real-speed close-up of wet concrete flowing between the bars. The last 2 seconds jump ahead in time: the slab is cured and lighter grey, the formwork is stripped, and the sun's position is unchanged. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a smooth cured slab in the excavation.

---

## SCENE 06 — Concrete Wall Construction (0:50–1:00)

**Start image:** last frame of the previous scene  
**References:** end frame of 05, A2b, A4 (for proportions)

```text
Fixed three-quarter wide shot at 8× time-lapse. The worker ties vertical rebar cages for the back and side retaining walls. He erects plywood wall formwork panels with steel walers and form ties, braced diagonally. The mixer truck returns and concrete is pumped into the forms. The forms are stripped to reveal smooth grey concrete walls. The interior partitions for bedroom, bathroom and kitchen core rise as lower block walls. The whole lake-facing side stays fully open. Insert a real-speed close-up of a nail gun fastening formwork. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a three-sided concrete shell with an open lake-facing front.

---

## SCENE 07 — Waterproofing and Drainage (1:00–1:10)

**Start image:** last frame of the previous scene  
**References:** end frame of 06, A2b

```text
Medium tracking shot that moves slowly along the outside of the back wall, in the gap between the wall and the soil cut, at 6× time-lapse. The worker rolls black liquid primer onto the concrete and torches on black bituminous waterproofing membrane with a propane torch, overlapping the seams. He fixes dimpled HDPE drainage board over the membrane and lays perforated drain pipe in a gravel bed at the footing. A small excavator backfills clean gravel, then soil, in layers that a plate compactor compacts. Insert a real-speed close-up of a heat-welded membrane seam. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** the walls are backfilled flush with the hillside and only the top edge of the shell is visible.

---

## SCENE 08 — Roof Construction (1:10–1:20)

**Start image:** last frame of the previous scene  
**References:** end frame of 07, A2b, A4

```text
Wide fixed shot from the lake side looking up at the structure, at 8× time-lapse. The worker sets adjustable steel shoring props on a grid inside the shell with timber beams on top. Plywood deck formwork goes on, including the curved, rounded-corner edge formwork for the cantilevered fascia. A dense two-layer rebar grid is tied. Concrete is pumped across the deck, vibrated and screeded. After curing (a short time jump), the props are removed and the thin charcoal concrete edge band with rounded corners appears, cantilevering slightly over the open glass line. Insert a real-speed close-up of the shoring props being tightened. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** the roofed concrete shell with its distinctive rounded fascia and an open front.

---

## SCENE 09 — Glass Facade Installation (1:20–1:30)

**Start image:** last frame of the previous scene  
**References:** end frame of 08, A2b, A4

```text
Medium-wide shot from outside, in front of the opening, at 6× time-lapse. A tracked glazing robot (a mini crawler crane with a vacuum lifter) picks up a floor-to-ceiling glass panel from the A-frame rack. It carries the panel slowly and keeps it vertical, with the lake reflected in it. The robot sets the panel into the bottom channel. The worker guides the edge with a hand vacuum cup, checks plumb with a level, then installs it into the top channel and seals the vertical joints with structural silicone. Panels go in one after another until the facade is complete. Insert a real-speed close-up of a silicone bead being tooled. The glass reflections must stay geometrically correct. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a complete, frameless glass wall reflecting lake and sky.

---

## SCENE 10 — Green Roof and Exterior (1:30–1:40)

**Start image:** last frame of the previous scene  
**References:** end frame of 09, A2b, A4

```text
High-angle drone-style fixed shot over the roof at 8× time-lapse. The worker rolls out a root-barrier membrane, then a drainage mat and a filter fleece. Soil substrate is spread from tracked-dumper loads and raked even. Sod turf rolls are laid in staggered rows and watered with a hose, with visible water spray. At the same time, flat natural stone slabs are bedded in gravel to form a path from the parking area down to the entrance, and oak terrace boards are screwed onto joists beside the glass. The roof's grass blends into the surrounding hillside. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** the house almost disappears into the slope; only the dark fascia and glass are visible.

---

## SCENE 11 — Luxury Interior Fit-Out (1:40–1:50)

**Start image:** last frame of the previous scene  
**References:** end frame of 10, A2b, A4

```text
A smooth gimbal walkthrough inside the house at 6× time-lapse, with real-speed camera movement. The worker clicks wide-plank oak flooring into place and fixes oak slat panels to the ceiling. He installs a minimalist handle-less kitchen with a stone island. Recessed linear LED lights switch on with a warm white glow. He mounts a frameless shower and floating vanity in the bathroom, and assembles a low oak bed and a large linen sofa that are carried in through the door. Furniture always arrives by being carried in, never appearing on its own. At the end the camera settles facing the glass wall, looking at the turquoise lake. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

**Keep the take whose last frame shows:** a finished living room framing the lake view.

---

## SCENE 12 — Final Drone Reveal (1:50–2:00)

**Start image:** last frame of the previous scene  
**References:** end frame of 11, A1, A2, A3, A4

```text
Normal real-time speed, no time-lapse. The shot opens at a low angle beside the grey pickup, now parked on the gravel area with no trailer. The worker, in black cap and grey shirt with no vest, sits relaxed in a wooden outdoor chair beside the truck. He holds a steaming coffee mug and looks out at the lake. A drone rises smoothly and pulls backward to reveal the grass roof merging into the hillside, the rounded charcoal fascia, the full glass facade reflecting the sky, the stone path and terrace, the turquoise lake below, the pine forests, and the misty mountains. The move is steady and slow, with no speed ramps. The shot ends in a composition that matches the finished house master frame. Photorealistic documentary footage, as if shot on an ARRI or Sony FX cinema camera, at 4K vertical 9:16. Natural daylight with the sun upper right and consistent soft shadows. True-to-life textures of concrete, timber, steel, soil, glass, water and grass. Neutral natural color grade in greens, browns, greys and blues, with no orange-teal look and moderate contrast. Physically accurate motion, weight and gravity. Same worker, same grey pickup, same lake and mountains as the reference images. Time-lapse sections run at 6–8× real speed. Human motion looks natural.
```

**NEGATIVE:**
```text
cartoon, CGI look, 3D render look, video-game graphics, plastic skin, artificial-looking people, distorted face, deformed hands, extra fingers, changing character, changing clothes, changing vehicle, changing truck color, logos, badges, brand text, text, subtitles, watermark, magically appearing objects, disappearing equipment, floating objects, impossible physics, instant construction, morphing buildings, changing landscape, changing lake, changing mountains, wrong reflections, oversaturated colors, orange teal grade, heavy filters, lens flares overload, fantasy lighting, excessive camera shake, whip pans, flashy transitions
```

---
