#!/usr/bin/env python3
"""Self-check without the KiCad GUI. Needs KiCad's pcbnew module: python3 tests/test_shieldingcan.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
sys.dont_write_bytecode = True
import pcbnew
import shieldingcan as s

CFG = dict(
    net="GND", via_dia=0.4, drill=0.2, pitch=1.2, rows=2, edge_offset=0.5, row_spacing=0.8,
    clearance=0.5, mask_extra=0.25, keepout_margin=0.2, outside=True, mask_side="Both",
    staggered=True, cleanup=True, language="en", style=s.STYLE_SPACED, pad_length=3.0,
    pad_gap=1.0, gap_vias=s.VIAS_PADS, copper=True, silk=True,
)


def make_board():
    board = pcbnew.BOARD()
    for name in ("GND", "SIG"):
        board.Add(pcbnew.NETINFO_ITEM(board, name))
    rect = pcbnew.PCB_SHAPE(board)
    rect.SetShape(pcbnew.SHAPE_T_RECT)
    rect.SetLayer(pcbnew.Dwgs_User)
    rect.SetStart(s.v2(s.iu(50), s.iu(50)))
    rect.SetEnd(s.v2(s.iu(80), s.iu(70)))
    board.Add(rect)
    rect.SetSelected()
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(s.v2(s.iu(65), s.iu(40)))
    track.SetEnd(s.v2(s.iu(65), s.iu(60)))
    track.SetWidth(s.iu(0.25))
    track.SetLayer(pcbnew.F_Cu)
    track.SetNet(board.FindNet("SIG"))
    board.Add(track)
    return board, track


def layout(board, **changes):
    rect = s.get_rect_bounds(s.find_selected_rectangle(board))
    return s.compute_layout(board, rect, {**CFG, **changes}, s.take_snapshot(board))


def in_mask(p, out, margin):
    """The via circle, reduced to its radius along the strip, is inside one opening."""
    half = out["mask_width"] / 2
    for _layer, a, b, rs, re in out["masks"]:
        t = s.point_to_side_param(p, a, b)
        q = s.side_point_at(a, b, t)
        start = -half if rs else 0
        end = s.dist(a, b) + (half if re else 0)
        if s.dist(p, q) < 2 and start + margin - 2 <= t <= end - margin + 2:
            return True
    return False


def test_pad_gaps():
    for length in (10.0, 17.3, 40.0):
        pad, gaps = s.pad_gaps(length, 3.0, 1.0)
        assert abs(pad * (len(gaps) + 1) + len(gaps) - length) < 1e-9
        assert all(abs((b - a) - 1.0) < 1e-9 for a, b in gaps)
        assert abs(gaps[0][0] - (length - gaps[-1][1])) < 1e-9
    assert s.pad_gaps(2.0, 3.0, 1.0)[0] == 0.5


def test_via_modes():
    board, _track = make_board()
    pads = layout(board)
    assert pads["vias"] and all(in_mask(p, pads, pads["via_dia"] / 2) for p in pads["vias"])
    perimeter = layout(board, gap_vias=s.VIAS_PERIMETER)
    assert any(not in_mask(p, perimeter, 0) for p in perimeter["vias"])
    assert layout(board, gap_vias=s.VIAS_NONE)["vias"] == []
    # Solid style ignores every spaced option.
    solid = layout(board, style=0)
    assert solid["vias"] == layout(board, style=0, gap_vias=s.VIAS_NONE)["vias"]
    assert solid["silk"] == [] and pads["silk"]


def test_errors_keep_previous_group():
    board, _track = make_board()
    s.ShieldingCanPlugin().build(board, CFG)
    before = len(list(board.GetTracks())), len(list(board.GetDrawings()))
    for bad in (dict(pad_gap=0), dict(pad_length=0.1), dict(pad_length=0, pad_gap=0.000001), dict(pitch=0), dict(drill=9)):
        try:
            s.ShieldingCanPlugin().build(board, {**CFG, **bad})
        except RuntimeError:
            pass
        else:
            raise AssertionError(bad)
        assert before == (len(list(board.GetTracks())), len(list(board.GetDrawings())))


def test_build():
    board, track = make_board()
    first = layout(board)
    counts = []
    for _ in range(2):
        s.ShieldingCanPlugin().build(board, CFG)
        counts.append((len(list(board.GetTracks())), len(list(board.GetDrawings())), len(list(board.Groups()))))
        # The preview of a rebuild ignores the group that will be replaced, and changes nothing.
        assert layout(board)["vias"] == first["vias"] and layout(board)["masks"] == first["masks"]
        assert counts[-1][1] == len(list(board.GetDrawings()))
    assert counts[0] == counts[1] and counts[0][2] == 1

    copper = [d for d in board.GetDrawings() if d.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)]
    assert {d.GetLayer() for d in copper} == {pcbnew.F_Cu, pcbnew.B_Cu}
    assert {d.GetNetname() for d in copper} == {"GND"}
    keepout = track.GetBoundingBox()
    keepout.Inflate(s.iu(CFG["clearance"]) - 10)
    assert not any(keepout.Intersects(d.GetBoundingBox()) for d in copper if d.GetLayer() == pcbnew.F_Cu)


def test_translations():
    keys = s.TRANSLATIONS["en"].keys()
    for lang in s.LANGUAGES.values():
        assert s.TRANSLATIONS[lang].keys() == keys and all(s.TRANSLATIONS[lang].values()), lang


for name, test in list(globals().items()):
    if name.startswith("test_"):
        test()
        print("ok", name)
