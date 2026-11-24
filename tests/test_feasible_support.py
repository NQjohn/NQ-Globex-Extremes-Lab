import numpy as np
from src.prediction.feasible_support import align_to_observed,observed_only


def test_alignment_preserves_every_old_feasible_hit_at_same_width():
    h,l=align_to_observed((90.,140.),(60.,110.),(100.,95.))
    assert h==(100.,150.) and l==(45.,95.)
    for high in np.arange(100,200,.25):
        for low in np.arange(0,95.25,.25):
            before=90<=high<=140 and 60<=low<=110
            after=h[0]<=high<=h[1] and l[0]<=low<=l[1]
            assert not before or after
    assert h[1]-h[0]==l[1]-l[0]==50


def test_18h_without_prefix_is_identity():
    assert align_to_observed((100.,110.),(90.,99.),None)==((100.,110.),(90.,99.))


def test_prefix_only_respects_fractional_cap_without_training_or_future():
    h,l=observed_only((100.,95.),13.89)
    assert h==(100.,113.75) and l==(81.25,95.)
