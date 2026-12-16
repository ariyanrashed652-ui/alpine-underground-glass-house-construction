# Step 1 — Ready-to-Paste Reference Image Prompts

Make these six images **before** any video clip. Every clip uses them as references, which keeps the worker, the truck and the location the same in all 12 scenes.

**Settings:** photorealistic or raw style, **9:16 aspect ratio**, highest resolution, aiming for 2160×3840 (upscale if needed). Use the NEGATIVE text in the tool's negative-prompt box, or with `--no` in Midjourney.

**Tool tips:**
- **Midjourney:** add `--ar 9:16 --style raw --v 7`. For A2b, A3b and A4, add the earlier image as a reference (`--oref` for the worker, an image prompt for the truck) so they stay identical.
- **Flux, Imagen or ChatGPT image:** paste the prompt and say "vertical 9:16 photo". For the variants, upload the earlier image and say "same person/truck, change only: …".
- **Character sheets (A2):** if the tool won't put several views in one image, generate the front view first, then make the side view and face close-up from it.

**File names to use:** `A1_hillside.png`, `A2_worker.png`, `A2b_worker_ppe.png`, `A3_truck.png`, `A3b_truck_loaded.png`, `A4_finished_house.png`. Put them in a `references/` folder in this repository so I can check them.

**Before moving on, check:** the face, hands and clothes look right; the truck has no badges or text; A4's house matches your original photo (grass roof, thin dark rounded edge band, full glass front); A1 and A4 show the same lake, mountains and lighting from the upper right.

---

## A1. Location master frame (the empty hillside)

```text
Photorealistic vertical 9:16 documentary photo, remote alpine valley. A gentle grassy hillside slopes down toward a crystal-clear turquoise glacial lake. Dense dark-green pine forest on both flanks, a few olive and broadleaf trees lower on the slope, and natural grey limestone outcrops. Steep forested mountains rise behind the lake, with soft mist in the far valley. A narrow gravel access road comes in from the upper left and ends at a flat gravel staging area at the top of the slope. Soft morning sun from the upper right gives realistic, gentle shadows. Shot on a full-frame cinema camera with a 24 mm lens. Natural colors, no people, no buildings.
```

## A2. Worker character sheet

```text
Photorealistic full-body reference photo of one male construction worker in his mid-30s, athletic medium build, short dark hair, short trimmed dark beard, tanned skin. He wears a black baseball cap, a grey short-sleeve work shirt, dark charcoal cargo trousers, brown leather safety boots and tan leather work gloves. Shown front view, side view and a close-up of the face, against a neutral outdoor background in natural daylight.
```

## A2b. Worker with safety gear

```text
Photorealistic full-body reference photo of the same man as the attached image, with a white hard hat (replacing the cap), a hi-vis orange vest over the grey shirt, and clear safety glasses.
```

## A3. Vehicle sheet

```text
Photorealistic reference photo of a grey (Satin Steel metallic) full-size pickup truck, crew cab, short bed, black 20-inch alloy wheels, chrome-free dark trim, black ladder rack over the bed. Front three-quarter and side views, in daylight on gravel. Badges are blurred or absent.
```

## A3b. Truck loaded with materials

```text
Photorealistic vertical 9:16 photo of the same truck as the attached image, with a flatbed utility trailer hitched behind it. The truck bed and trailer carry: bundled rebar, stacked timber boards and beams, cement bags on a pallet, rolled black waterproofing membrane, orange and black drainage pipes, boxes of electrical and plumbing supplies, toolboxes, and large glass panels in a padded A-frame glass rack strapped down. All of it is secured with ratchet straps.
```

## A4. Finished house master frame (match your reference image)

```text
Photorealistic vertical 9:16 architectural photograph. A modern luxury house is set into a grassy alpine hillside. The roof is continuous living grass that flows seamlessly out of the slope. A thin, dark charcoal-grey concrete fascia band with softly rounded corners frames the roof edge and cantilevers out over the hillside. The downhill, lake-facing side is a single wall of floor-to-ceiling frameless glass. Inside are warm oak floors and an oak-slat ceiling, a minimalist kitchen, a living room and an interior reflecting pool along the glass. A natural stone path leads from the gravel parking area down to the entrance. An oak terrace sits beside the glass. Below, a turquoise alpine lake, pine forests and misty mountains. Soft natural daylight. Realistic glass reflections.
```

## NEGATIVE (all images)

```text
cartoon, CGI look, 3D render, illustration, painting, plastic skin, distorted face, deformed hands, extra fingers, text, logos, badges, watermark, oversaturated colors, orange teal grade, heavy filters, fantasy lighting
```
