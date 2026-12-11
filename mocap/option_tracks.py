"""Correction options limited to frame ranges: one entry per row of the timeline's Options group.

A new option with a frame range is one entry in OPTION_TRACKS plus its own correction code, which reads its track
with ``body_ranges.get(key)`` (no track: the whole clip; ``[]``: no frame). From the entry alone the timeline draws
and enables its row, the window saves it in the edit file's ``options``, and the command line takes
``contacts set --track <command>``.
"""
from typing import NamedTuple


class OptionTrack(NamedTuple):
    key: str      # the correction option the row limits, and its track's key in the edit file's 'options'
    command: str  # the track's name on the command line: contacts set --track <command>
    label: str    # the row's name in the timeline
    needs: tuple  # other settings the option only acts with, as (setting, value) pairs
    tip: str      # the row's tooltip in the timeline
    color: str = '#af92b5'


OPTION_TRACKS = (
    OptionTrack('stay_in_place', 'stay-in-place', '原地不动', (('foot_lock', True),),
                '“原地不动”作用的帧。在“原地不动”和“脚”均开启时启用。', '#e1c658'),
    OptionTrack('hand_floor_guard', 'hand-floor-guard', '手部地面保护', (('body_contact', True), ('mode', 'flat')),
                '“手部地面保护”作用的帧。在“手部地面保护”、“身体”和“平坦地面”均开启时启用。', '#8dc76b'),
)


def row_enabled(track, options):
    """True when the option is on with every setting it needs: its row in the timeline takes edits."""
    return bool(options.get(track.key)) and all(options.get(name) == value for name, value in track.needs)
