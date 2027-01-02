Build one 10-second 3D scene for a vertical video by editing `scene.js`. It is the only file you may change.

THE SCENE
A red umbrella stands open in the rain on a city rooftop at dusk. A gust turns it inside out, then it snaps back.
- 0 to 2 s: the umbrella is closed, upright, floating with its handle 1 m above a wet rooftop. It opens fully between 1 s and 1.8 s, with a small overshoot.
- 2 to 5 s: rain falls and runs off the edge of the cloth. The cloth flutters a little. The camera travels slowly from in front to low underneath, so we see the ribs.
- 5 to 6 s: a gust comes from the left. The rain slants, the umbrella leans, and the cloth flips inside out. The metal ribs bend with it.
- 6 to 8 s: it stays inside out and shakes. The camera pulls back and up to show the rooftop and the city lights behind.
- 8 to 10 s: the wind stops, the umbrella snaps back to its normal shape, and everything settles. Hold still and clear for the last half second.

HOW IT MUST LOOK
- Believable, not a toy: 8 cloth panels with seams that sag between 8 thin steel ribs, a stretcher from each rib to a runner on the pole, a wooden crook handle.
- Real sizes in metres, y up. The open umbrella is about 1.1 m across.
- The cloth always stays attached to the ribs. Nothing passes through anything else.
- Warm light from one side, cool sky light from the other, soft shadows, reflections on the wet roof. No plain grey surfaces.
- The umbrella stays in the middle 70% of the frame. No text, no logos.

RULES
- Everything is made in code. No downloads, no images, no new packages.
- `update(t)` must work out every position from `t` alone, in any order. No Math.random, no clocks, nothing remembered from the last frame. For repeatable random numbers use `rnd(seed)` from `kit.js`. Read `kit.js` first: it has materials, textures, easing and mesh helpers.
- Put the umbrella in its own function, `export function umbrella(options)`, which returns a THREE.Group with `userData.set({open, inv, t})`. `open` and `inv` go from 0 to 1. We want to reuse it in other films.
- Rain is one InstancedMesh, not thousands of objects. Keep the scene under 400,000 triangles.
- Ease every movement. No sudden jumps.

HOW TO WORK
1. Run `npm run setup` once.
2. Write the scene. Run `npm run check` and fix everything until it prints PASSED.
3. Run `npm run preview`, open `out/preview.jpg`, and compare all ten pictures with the list above. Write down what is wrong, fix it, and look again. Do this at most three times.
4. Run `npm run film` once, at the end.
5. Finish with: what you built, what still looks wrong, how many times you ran the preview, and how long the film took. Report only what the commands really printed.
Do not open folders outside this one, and do not use git.
