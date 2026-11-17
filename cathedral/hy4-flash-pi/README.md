# Cathedral in a Perfume Bottle — Blender deliverable

**Files**
- `cathedral_perfume.blend` — final saved Blender scene (Cycles, 24 fps, 480 frames, animated camera/lights/gears/atomizer).
- `cathedral_perfume.mp4` — rendered 20-second video (H.264).
- `build_scene.py` — the procedural build script used through Blender MCP.
- `frames/` — rendered PNG sequence.

**Scene breakdown**
- `01_CRYSTAL_BOTTLE` — 16-sided cut-crystal vessel, thin-film dispersion shader, faceted shoulder diamonds, condensation beads (hero bead with catchlight), gold atomizer and oxblood rubber squeeze bulb.
- `02_GOTHIC_CATHEDRAL` — mirrored veined-marble floor with gold inlay, arcade piers, pointed vault ribs, towers/spires, west facade and apse rose windows, lancet stained glass, candles.
- `03_BRASS_GEAR_BUTTRESSES` — three flying buttresses per side assembled from interlocking aged-brass gears, pinions and escape wheels; gears tick in stepped increments then accelerate; apse clockwork turns continuously.
- `04_STAINED_GLASS` — twelve-segment rose windows with gold tracery and emissive ruby/amber/emerald/sapphire/violet/cyan panes.
- `05_VAPOR_AND_MIST` — animated low-density volume inside the bottle, drifting wisp planes and an atomizer burst of 16 droplets.
- `06_LIGHTING` — warm candle-gold point lights inside the nave, six colored rose-window spotlights sweeping the marble floor with matching light patches, cool lavender mirror bounce and cyan/lavender crystal rims.
- `07_VANITY_TABLE` — walnut vanity, lavender mirror, flacons, pearls and candles.
- `08_CAMERA_RIG` — track-to camera with keyed DOF: macro rack focus on the condensation bead → dolly through the mist into the nave → crane up to the apse rose window → retreat through the neck → wide reveal of the bottle on the vanity.

**Render**
Cycles CPU, 8 samples with denoising, 512×288, 24 fps. Materials use thin-film crystal, aged brass noise, gold leaf, frosted glass and procedural mirrored marble.
