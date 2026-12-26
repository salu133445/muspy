"""Test cases for pypianoroll I/O."""
import numpy as np
import pypianoroll

import muspy

from .utils import TEST_JSON_PATH, check_tempos, check_tracks


def test_to_pypianoroll():
    music = muspy.load(TEST_JSON_PATH)

    multitrack = muspy.to_object(music, "pypianoroll")

    assert len(multitrack) == 1
    assert np.all(multitrack.tempo == 72)
    assert np.all(np.nonzero(multitrack.downbeat)[0] == [0, 12, 48])
    assert multitrack[0].pianoroll.shape == (54, 128)

    loaded = muspy.from_object(multitrack)

    check_tempos(loaded.tempos)
    assert loaded.barlines[0].time == 0
    assert loaded.barlines[1].time == music.resolution // 2
    assert loaded.barlines[2].time == music.resolution * 2
    check_tracks(loaded.tracks, loaded.resolution)


def test_from_pypianoroll_track_velocity():
    roll = np.zeros((8, 128), np.uint8)
    roll[0:4, 60] = 100
    standard = pypianoroll.StandardTrack(pianoroll=roll)
    binary = pypianoroll.BinaryTrack(pianoroll=roll > 0)

    assert muspy.from_pypianoroll_track(standard).notes[0].velocity == 100
    loud = pypianoroll.StandardTrack(pianoroll=roll * 2)
    assert muspy.from_pypianoroll_track(loud).notes[0].velocity == 127
    decoded = muspy.from_pypianoroll_track(binary, default_velocity=90)
    assert decoded.notes[0].velocity == 90
