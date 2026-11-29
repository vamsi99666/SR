"""English cut of the full FirstBell walkthrough (scripts/firstbell_full_en.json)."""
import scenes_fbdoodle as d

d.EN_CUT = True
import scenes_fbdoodle_te as te  # noqa: E402  (reads EN_CUT at import)

make_bg = te.make_bg
SCENES = te.SCENES
