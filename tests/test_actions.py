"""Offline integration checks against the shipped PNGs. All outputs are temporary."""

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import extract_nb3_strip as extractor
from assemble_sheet import assemble_sheet
from build_action import POSES, build

LEGACY = """
uni_sleep_bed uni_nap_desk uni_chat uni_argue uni_happy uni_toast_tea uni_eat_bowl
uni_snack uni_surprised uni_sad_sigh uni_bow_greet uni_wave_beckon uni_stretch_yawn
uni_clap_cheer uni_pickup
""".split()
VIEWS = ("SE", "SW", "NE", "NW")
LAYOUT = {4: "2x2", 6: "3x2", 8: "4x2", 12: "4x3"}
PAIRS = {"uni_hug", "uni_hold_hands"}
PROPS = {"uni_fish": "rod", "uni_water": "can"}

# Independent expectations from ACTION_CHECKLIST.md: category, frames, playback,
# required one-based event frames. Do not derive these from the catalog under test.
EXPECTED = {
    "uni_attack":     ("combat",  6, "once", (4,)),
    "uni_combo":      ("combat", 12, "once", (3, 7, 10)),
    "uni_cast":       ("combat",  8, "once", (6,)),
    "uni_guard":      ("combat",  4, "hold", (4,)),
    "uni_hurt":       ("hit",     4, "once", (2,)),
    "uni_knockback":  ("hit",     6, "once", (3, 5)),
    "uni_knockdown":  ("hit",     8, "hold", (7,)),
    "uni_death":      ("hit",    12, "hold", (10, 12)),
    "uni_roll":       ("move",    8, "once", (4, 7)),
    "uni_dodge":      ("move",    6, "once", (4,)),
    "uni_dash":       ("move",    6, "once", (2, 5)),
    "uni_jump":       ("move",    8, "once", (3, 5, 7)),
    "uni_fish":       ("life",   12, "once", (4, 10)),
    "uni_gather":     ("life",    6, "once", (4,)),
    "uni_water":      ("life",    8, "once", (4, 5, 6)),
    "uni_plant":      ("life",    6, "once", (4,)),
    "uni_hug":        ("social",  8, "once", (4, 5, 6)),
    "uni_hold_hands": ("social",  6, "hold", (4, 5, 6)),
    "uni_dance":      ("social", 12, "loop", (3, 9)),
    "uni_sit":        ("social",  6, "hold", (5,)),
    "uni_cry":        ("mood",    8, "loop", (3, 7)),
    "uni_angry":      ("mood",    6, "once", (4,)),
    "uni_shy":        ("mood",    6, "once", (4,)),
    "uni_laugh":      ("mood",    8, "loop", (2, 6)),
}


def cell(sheet, row, col):
    x, y = 64 * col, 64 * row
    return sheet.crop((x, y, x + 64, y + 64))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class PixelCase(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.tmp = Path(scratch.name)

    def assert_same_pixels(self, actual, expected, label):
        self.assertEqual(actual.mode, expected.mode, label)
        self.assertEqual(actual.size, expected.size, label)
        self.assertTrue(actual.tobytes() == expected.tobytes(), f"Pixel mismatch: {label}")

    def assert_mirrors(self, sheet, pairs):
        for src, dst in pairs:
            for col in range(sheet.width // 64):
                self.assert_same_pixels(cell(sheet, dst, col), ImageOps.mirror(cell(sheet, src, col)),
                                        f"row {src} -> {dst}, frame {col + 1}")

    def catalog(self):
        entries = read_json(ROOT / "mannequins/actions/ACTIONS_CATALOG.json")["actions"]
        actions = {a["id"]: a for a in entries}
        self.assertEqual(len(actions), len(entries), "duplicate action ID")
        return actions


class ActionTests(PixelCase):
    def test_action_cards(self):
        actions = self.catalog()
        self.assertIn("uni_pickup", POSES)
        self.assertTrue(POSES.keys() <= actions.keys())
        for name in LEGACY:
            with self.subTest(action=name):
                self.check_action(name, actions[name], self.tmp)

    def check_action(self, name, action, tmp):
        dirs = action["dirs"]
        self.assertIn(dirs, (2, 4))
        with Image.open(ROOT / action["skeleton"]) as im:
            sheet = im.convert("RGBA")
        self.assertEqual(sheet.size, (256, dirs * 64))
        for row, view in enumerate(("SE", "NE")[:dirs // 2]):
            card = ROOT / action["ref2Card" + view]
            strip_path = tmp / f"{name}_{view}.png"
            extractor.extract_4_frames(card, "studio_64", out_strip_path=strip_path, action=True)
            with Image.open(strip_path) as strip:
                for i in range(4):
                    x, y = i * 64, row * 128
                    src = sheet.crop((x, y, x + 64, y + 64))
                    frame = strip.crop((x, 0, x + 64, 64))
                    self.assertIsNotNone(frame.getbbox())
                    # Older cards re-centred each silhouette on X when packed.
                    self.assertEqual(frame.getbbox()[1::2], src.getbbox()[1::2])
                    self.assert_same_pixels(frame.crop(frame.getbbox()), src.crop(src.getbbox()), (view, i))

        if name == "uni_pickup":
            for path, expected in build(action).items():
                with Image.open(ROOT / path) as saved:
                    self.assert_same_pixels(saved, expected, path)
            out = tmp / f"{name}.png"
            report = assemble_sheet(f"action{dirs}", "studio_64", tmp, name, str(out))
            self.assertTrue(report["qc"]["pass"], report["qc"])
            with Image.open(out) as restored:
                self.assert_same_pixels(restored, sheet, name)  # Include mirrors and transparent RGB.

    def test_legacy_input_errors(self):
        with self.assertRaises(ValueError):
            extractor.extract_4_frames("unused.png", "chibi_32", action=True)
        output = str(self.tmp / "missing.png")
        with self.assertRaises(FileNotFoundError):
            assemble_sheet("action4", "studio_64", self.tmp, "missing", output)
        Image.new("RGBA", (255, 64)).save(self.tmp / "bad_SE.png")
        with self.assertRaises(ValueError):
            assemble_sheet("action2", "studio_64", self.tmp, "bad", output)
        self.assertFalse(Path(output).exists())


class LocomotionTests(PixelCase):
    def test_legacy_walk_halves(self):
        base = ROOT / "mannequins/studio_64/iso8"
        with Image.open(base / "walk.png") as source:
            for half in range(2):
                strip = self.tmp / f"walk_SE_h{half}.png"
                card = base / f"cards/ref2_walk_SE_h{half}.png"
                report = extractor.extract_4_frames(card, "studio_64", out_strip_path=strip)
                self.assertEqual(report["layout"], "1x4")
                self.assertEqual(report["grid"], [160, 90])
                with Image.open(strip) as im:
                    self.assertEqual(im.size, (256, 64))
                    for i in range(4):
                        # Split locomotion cards use torso alignment, not fixed X.
                        a, b = cell(im, 0, i), cell(source, 1, 4 * half + i)
                        self.assertIsNotNone(a.getbbox())
                        self.assertEqual(a.getbbox()[1::2], b.getbbox()[1::2])
                        self.assertEqual(a.crop(a.getbbox()).getchannel("A"), b.crop(b.getbbox()).getchannel("A"))

    def test_single_shot_walk(self):
        for mode, rows, mirrors in (
            ("iso8", ["S", "SE", "E", "NE", "N", "NW", "W", "SW"], [(3, 5), (2, 6), (1, 7)]),
            ("topdown4", ["S", "E", "N", "W"], [(1, 3)]),
        ):
            with self.subTest(mode=mode):
                base = ROOT / "mannequins/studio_64" / mode
                canonical = rows[:len(rows) - len(mirrors)]
                for view in canonical:
                    card = base / f"cards/ref2_walk_{view}_2x4.png"
                    strip = self.tmp / f"{mode}_{view}_2x4.png"
                    info = extractor.extract_8_frames_2x4(card, "studio_64", out_strip_path=strip)
                    self.assertEqual(info["layout"], "2x4")
                    self.assertEqual(info["grid"], [180, 135])
                out = self.tmp / f"{mode}.png"
                report = assemble_sheet(mode, "studio_64", self.tmp, mode, str(out))
                self.assertEqual(report["rows"], rows)
                self.assertEqual(report["cols"], 8)
                self.assertEqual(report["qc"]["totalClipFrames"], 0)
                self.assertEqual(report["qc"]["totalEmptyFrames"], 0)
                with Image.open(out) as sheet, Image.open(base / "walk.png") as original:
                    self.assertEqual(sheet.size, (512, 64 * len(rows)))
                    # The upstream extractor retains hidden magenta RGB under alpha 0.
                    rect = (0, 0, 512, 64 * len(canonical))
                    self.assertEqual(sheet.crop(rect).getchannel("A"), original.crop(rect).getchannel("A"))
                    self.assert_mirrors(sheet, mirrors)

    def test_side_scroller_walk(self):
        card = ROOT / "mannequins/side_chibi_64/side2/cards/ref2_walk_R_1x4.png"
        strip = self.tmp / "side_R.png"
        info = extractor.extract_4_frames_auto_pitch(card, "side_chibi_64", out_strip_path=strip)
        self.assertEqual(info["layout"], "1x4-auto-pitch")
        self.assertEqual(len(info["frames"]), 4)
        self.assertEqual(info["leak_pct"], 0)
        out = self.tmp / "side.png"
        report = assemble_sheet("side2", "side_chibi_64", self.tmp, "side", str(out))
        self.assertEqual(report["rows"], ["R", "L"])
        self.assertEqual(report["frameDurationMs"], 180)
        self.assertTrue(report["qc"]["pass"], report["qc"])
        with Image.open(out) as sheet, Image.open(strip) as right:
            self.assertEqual(sheet.size, (256, 128))
            self.assert_same_pixels(sheet.crop((0, 0, 256, 64)), right, "side2 R")
            self.assert_mirrors(sheet, [(0, 1)])


class ExtendedActionTests(PixelCase):
    def test_checklist(self):
        actions = self.catalog()
        self.assertFalse((set(LEGACY) | EXPECTED.keys()) - actions.keys(), "missing action IDs")
        for name, (category, count, playback, beats) in EXPECTED.items():
            with self.subTest(action=name):
                action = actions[name]
                self.assertEqual(action["category"], category)
                self.assertEqual(action["frames"], count)
                self.assertEqual(action["layout"], LAYOUT[count])
                self.assertEqual(action["fps"], 10 if category in {"combat", "hit", "move"} else 6)
                self.assertEqual(action["playback"], playback)
                self.assertEqual(action["pivot"], [32, 50])
                self.assertEqual(action["dirs"], 4)
                self.assertEqual(bool(action.get("partner")), name in PAIRS)
                kinds = [prop["kind"] for prop in action.get("attachments", [])]
                self.assertEqual(kinds, [PROPS[name]] if name in PROPS else [])
                for event in action["events"]:
                    self.assertIs(type(event["frame"]), int)
                    self.assertIn(event["frame"], range(1, count + 1))
                    self.assertRegex(event["name"], r"^[a-zA-Z][a-zA-Z0-9_ .-]*$")
                self.assertTrue(set(beats) <= {e["frame"] for e in action["events"]})

    def test_round_trips(self):
        actions = self.catalog()
        for name in [*EXPECTED, *(k for k,a in actions.items() if a.get('category')=='held')]:
            for role in (("A", "B") if name in PAIRS else ("A",)):
                with self.subTest(action=name, role=role):
                    self.check_round_trip(actions[name], role)

    def check_round_trip(self, action, role):
        name, count = action["id"], action["frames"]
        source = action if role == "A" else action["partner"]
        prefix = f"{name}_{role}"
        with Image.open(ROOT / source["skeleton"]) as im:
            self.assertEqual(im.mode, "RGBA")
            self.assertEqual(im.size, (count * 64, 256))
            sheet = im.copy()
        self.assert_mirrors(sheet, [(0, 1), (2, 3)])
        for row in range(4):
            frames = [cell(sheet, row, col) for col in range(count)]
            for col, frame in enumerate(frames):
                label = (VIEWS[row], col + 1)
                box = frame.getbbox()
                self.assertIsNotNone(box, label)
                x0, y0, x1, y1 = box
                self.assertTrue(min(x0, y0) > 0 and max(x1, y1) < 64, label)
            self.assertGreater(len({f.tobytes() for f in frames}), 1, VIEWS[row])
            if action["playback"] == "loop":
                # A loop should not make a much larger silhouette jump at its seam.
                masks = [f.getchannel("A") for f in frames]
                steps = [ImageChops.difference(a, b).histogram()[255]
                         for a, b in zip(masks, masks[1:] + masks[:1])]
                self.assertLessEqual(steps[-1], 1.5 * max(steps[:-1]) + 8, VIEWS[row])

        # Both players use the same row order: B was already drawn facing A.
        for row, view in ((0, "SE"), (2, "NE")):
            card = ROOT / source["ref2Card" + view]
            strip = self.tmp / f"{prefix}_{view}.png"
            info = extractor.extract_action_frames(str(card), name, str(strip), role=role)
            self.assertEqual(info["actionId"], name)
            self.assertEqual(info["role"], role)
            self.assertEqual(info["layout"], LAYOUT[count])
            self.assertEqual(info["pivot"], action["pivot"])
            self.assertEqual([f["frame"] for f in info["frames"]], list(range(1, count + 1)))
            with Image.open(strip) as restored:
                expected = sheet.crop((0, row * 64, sheet.width, (row + 1) * 64))
                self.assert_same_pixels(restored, expected, view)

        output = self.tmp / f"{prefix}.png"
        report = assemble_sheet("action4", "studio_64", self.tmp, prefix, str(output),
                                emit_meta=True, action_id=name, role=role)
        self.assertTrue(report["qc"]["pass"], report["qc"])
        for meta in (report, read_json(output.with_suffix(".meta.json"))):
            self.assertEqual(meta["actionId"], name)
            self.assertEqual(meta["cols"], count)
            self.assertEqual(meta["rows"], list(VIEWS))
            self.assertEqual(meta["role"], role)
            for key in ("fps", "events", "playback", "pivot"):
                self.assertEqual(meta[key], action[key], key)
        with Image.open(output) as restored:
            self.assert_same_pixels(restored, sheet, prefix)

    def test_tracks_and_contacts(self):
        actions = self.catalog()
        for name in EXPECTED:
            with self.subTest(action=name):
                action = actions[name]
                meta = read_json(ROOT / action["meta"])
                self.assertEqual(meta["frameBase"], 1)
                self.assertEqual(meta["rowOrder"], list(VIEWS))
                for key in ("id", "frames", "fps", "events", "playback", "pivot", "partner", "attachments"):
                    self.assertEqual(meta.get(key), action.get(key), key)
                self.check_tracks(action, meta["tracks"])
                if name in PAIRS:
                    self.check_tracks(action, meta["partnerTracks"])
                    self.check_contacts(action, meta)
                if name in PROPS:
                    self.check_attachment(action, meta["tracks"])

    def check_tracks(self, action, tracks):
        self.assertEqual(set(tracks), set(VIEWS))
        for view, poses in tracks.items():
            self.assertEqual(len(poses), action["frames"], view)
            for number, pose in enumerate(poses, 1):
                self.assertEqual(len(pose["ankles"]), 2)
                points = [pose["left"], pose["right"], *pose["ankles"]]
                if action["id"] == "uni_sit":
                    points.append(pose["seat"])
                if view.endswith("W"):
                    east = tracks[view[0] + "E"][number - 1]
                    original = [east["left"], east["right"], *east["ankles"]]
                    if action["id"] == "uni_sit":
                        original.append(east["seat"])
                    self.assertEqual(points, [[63 - x, y] for x, y in original], (view, number))
                for point in points:
                    self.assertEqual(len(point), 2)
                    self.assertTrue(all(0 <= v < 64 for v in point), (view, number, point))
            if action["id"] == "uni_jump":
                # Image Y grows downwards. Check both feet at apex and landing.
                for foot in range(2):
                    y = [p["ankles"][foot][1] for p in poses]
                    self.assertEqual(y[4], min(y), (view, foot, y))
                    self.assertLess(y[4], y[0] - 2, (view, foot, y))
                    for i in (6, 7):
                        self.assertAlmostEqual(y[i], y[0], delta=2, msg=(view, foot, y))

    def check_contacts(self, action, meta):
        partner = action["partner"]
        self.assertTrue({4, 5, 6} <= {c["frame"] for c in partner["contacts"]})
        for view in VIEWS:
            offsets = partner["offsets"][view]
            self.assertEqual(len(offsets), action["frames"])
            self.assertIsInstance(partner["behind"][view], bool)
            for delta in offsets:
                self.assertEqual(len(delta), 2)
                self.assertTrue(all(math.isfinite(v) for v in delta))
            for contact in partner["contacts"]:
                self.assertIn(contact["frame"], range(1, action["frames"] + 1))
                i = contact["frame"] - 1
                for key in ("a", "b"):
                    self.assertIn(contact[key], ("left", "right"))
                a = meta["tracks"][view][i][contact["a"]]
                bx, by = meta["partnerTracks"][view][i][contact["b"]]
                dx, dy = offsets[i]
                self.assertLessEqual(math.dist(a, (bx + dx, by + dy)), 2, (view, contact))

    def check_attachment(self, action, tracks):
        prop, = action["attachments"]
        self.assertEqual(prop["hand"], "right")
        self.assertNotEqual(prop["sheet"], action["skeleton"])
        with Image.open(ROOT / prop["sheet"]) as sheet:
            self.assertEqual(sheet.mode, "RGBA")
            self.assertEqual(sheet.size, (64 * action["frames"], 256))
            self.assert_mirrors(sheet, [(0, 1), (2, 3)])
            for row, view in enumerate(VIEWS):
                for i, pose in enumerate(tracks[view]):
                    x, y = map(round, pose["right"])
                    layer = cell(sheet, row, i).getchannel("A")
                    self.assertIsNotNone(layer.crop((x - 2, y - 2, x + 3, y + 3)).getbbox(), (view, i + 1))


class HeldActionTests(PixelCase):
    def test_full_body_motion(self):
        actions = self.catalog()
        for name in ('uni_star_arc','uni_star_sweep','uni_hoe','uni_harvest','uni_chop_tree'):
            a = actions[name]
            meta = read_json(ROOT/a['meta'])
            prop, = a['attachments']
            with Image.open(ROOT/a['skeleton']) as body, Image.open(ROOT/prop['back']) as back, \
                    Image.open(ROOT/prop['sheet']) as front, Image.open(ROOT/a['composite']) as full:
                no_fx = Image.alpha_composite(Image.alpha_composite(back,body),front)
                for row,view in enumerate(VIEWS):
                    with self.subTest(action=name, view=view):
                        sequence = meta['tracks'][view]
                        self.assertEqual(sequence[0],sequence[-1])
                        self.assert_same_pixels(cell(full,row,0),cell(full,row,7),'idle return')
                        self.assertGreaterEqual(max(math.dist(x['head'],y['head'])
                            for x in sequence for y in sequence),13)
                        counts = [len({tuple(t['ankles'][foot]) for t in sequence}) for foot in (0,1)]
                        self.assertEqual(min(counts),1)  # one planted support, no skating
                        self.assertGreaterEqual(max(counts),3)
                        for i,track in enumerate(sequence):
                            # A tool must remain visible even with the FX layer switched off.
                            change = ImageChops.difference(cell(no_fx,row,i),cell(body,row,i)).convert('L')
                            self.assertGreaterEqual(4096-change.histogram()[0],32,(name,view,i))
                            if prop['hand']=='both':
                                a0,b0 = track['right'],track['left']
                                if row>=2:
                                    a0,b0 = b0,a0
                                x,y = a0
                                u,v = b0
                                tx,ty = track['propPoint']
                                offset = abs((u-x)*(ty-y)-(v-y)*(tx-x))/math.dist(a0,(tx,ty))
                                self.assertLessEqual(offset,.71)
                                self.assertLess(math.dist(b0,(tx,ty)),math.dist(a0,(tx,ty)))
                                self.assertAlmostEqual(math.dist(a0,b0),6,delta=.71)

    def test_held_layers(self):
        actions = self.catalog()
        expected = {'uni_star_arc':'aura', 'uni_star_sweep':'sweep', 'uni_hoe':'hoe', 'uni_harvest':'sickle',
                    'uni_chop_tree':'axe', 'uni_open_pack':'pack', 'uni_open_map':'map'}
        for name,kind in expected.items():
            with self.subTest(action=name):
                action = actions[name]
                self.assertEqual(action['category'], 'held')
                self.assertEqual((action['frames'], action['dirs'], action['layout']), (8, 4, '4x2'))
                opened = kind in ('pack','map')
                self.assertEqual((action['fps'],action['playback']), (6,'hold') if opened else (10,'once'))
                prop, = action['attachments']
                self.assertEqual(prop['kind'],kind)
                metadata = read_json(ROOT/action['meta'])
                self.assertEqual(metadata['attachments'],action['attachments'])
                self.assertEqual(metadata['composite'],action['composite'])
                paths = (prop['back'],action['skeleton'],prop['sheet'],prop['effect'],action['composite'])
                self.assertEqual(len(set(paths)),5)
                images=[]
                for path in paths:
                    with Image.open(ROOT/path) as image:
                        self.assertEqual(image.mode,'RGBA')
                        self.assertEqual(image.size,(512,256))
                        self.assertIsNotNone(image.getbbox())
                        self.assert_mirrors(image, [(0,1),(2,3)])
                        images.append(image.copy())
                back,body,front,effect,composite = images
                if kind=='sweep':
                    with Image.open(ROOT/actions['uni_star_arc']['skeleton']) as original:
                        self.assertNotEqual(body.tobytes(), original.tobytes())
                    for row in range(4):
                        x0,y0,x1,y1 = cell(effect,row,4).getbbox()
                        self.assertGreaterEqual(x1-x0,50)
                        self.assertGreater(x1-x0,3*(y1-y0))
                        if row>=2:
                            overlap=ImageChops.multiply(cell(body,row,4).getchannel('A'),cell(effect,row,4).getchannel('A'))
                            self.assertIsNone(overlap.getbbox())
                        self.assert_same_pixels(cell(composite,row,0),cell(composite,row,7),'idle return')
                for layer in (body,front,effect):
                    back.alpha_composite(layer)
                self.assert_same_pixels(back,composite,name)
                for row,view in enumerate(VIEWS):
                    for i,t in enumerate(metadata['tracks'][view]):
                        x,y = t['propPoint']
                        if row%2:
                            u,v = metadata['tracks'][VIEWS[row-1]][i]['propPoint']
                            self.assertEqual((x,y),(63-u,v))
                        tile = cell(composite,row,i)
                        x0,y0,x1,y1 = tile.getbbox()
                        self.assertTrue(0 < x0 < x1 < 64 and 0 < y0 < y1 < 64,(name,view,i))
                        self.assertNotEqual(tile.tobytes(),cell(body,row,i).tobytes())
                    if opened:
                        self.assertNotEqual(cell(composite,row,7).tobytes(),cell(composite,row,0).tobytes())


class InvalidActionTests(PixelCase):
    def test_invalid_action_or_role(self):
        card = ROOT / self.catalog()["uni_guard"]["ref2CardSE"]
        for name, role in (("unknown_action", "A"), ("uni_guard", "B"), ("uni_guard", "C")):
            with self.subTest(action=name, role=role):
                with self.assertRaises(ValueError):
                    extractor.extract_action_frames(str(card), name, str(self.tmp / "bad.png"), role=role)
                with self.assertRaises(ValueError):
                    assemble_sheet("action4", "studio_64", self.tmp, "bad", str(self.tmp / "bad.png"),
                                   action_id=name, role=role)

    def test_damaged_cards(self):
        with Image.open(ROOT / self.catalog()["uni_guard"]["ref2CardSE"]) as im:
            good = im.convert("RGB")
        w, h = good.size
        for fault in ("aspect", "empty", "edge"):
            with self.subTest(fault=fault):
                card = good.copy()
                if fault == "aspect":
                    card = card.resize((w, h // 4), Image.Resampling.NEAREST)
                elif fault == "empty":
                    card.paste("#ff00ff", (0, 0, w // 2, h // 2))
                else:
                    card.paste("#ffffff", (0, 0, w // 20, h // 20))
                path = self.tmp / f"{fault}.png"
                card.save(path)
                with self.assertRaises(ValueError):
                    extractor.extract_action_frames(str(path), "uni_guard", str(self.tmp / "bad.png"))

    def test_incompatible_options(self):
        for mode, arch, options in (
            ("iso8", "studio_64", {}), ("action4", "side_chibi_64", {}),
            ("action4", "studio_64", {"stabilize": True}), ("action4", "studio_64", {"lock_head": True}),
        ):
            with self.subTest(mode=mode, arch=arch, options=options), self.assertRaises(ValueError):
                assemble_sheet(mode, arch, self.tmp, "bad", str(self.tmp / "bad.png"),
                               action_id="uni_attack", **options)

    def test_bad_strips(self):
        # A 6-frame action must reject an old 4-frame strip, not silently truncate.
        with Image.open(ROOT / self.catalog()["uni_attack"]["skeleton"]) as sheet:
            sheet.crop((0, 0, 384, 64)).save(self.tmp / "bad_SE.png")
            back = sheet.crop((0, 128, 384, 192))
        args = ("action4", "studio_64", self.tmp, "bad", str(self.tmp / "bad.png"))
        # A stray unprefixed strip must not hide a missing role-specific file.
        back.save(self.tmp / "NE.png")
        with self.assertRaises(FileNotFoundError):
            assemble_sheet(*args, action_id="uni_attack")
        path = self.tmp / "bad_NE.png"
        back.crop((0, 0, 256, 64)).save(path)
        with self.assertRaises(ValueError):
            assemble_sheet(*args, action_id="uni_attack")

        # One empty cell and one touching the edge, each repeated in the mirrored row.
        back.paste((0, 0, 0, 0), (0, 0, 64, 64))
        back.putpixel((64, 32), (255, 255, 255, 255))
        back.save(path)
        qc = assemble_sheet(*args, action_id="uni_attack")["qc"]
        self.assertFalse(qc["pass"])
        self.assertEqual(qc["totalEmptyFrames"], 2)
        self.assertEqual(qc["totalClipFrames"], 2)


if __name__ == "__main__":
    unittest.main()
