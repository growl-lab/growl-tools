import numpy as np

from growl_tools.derive import delay_time, mt_episode_numbers


def test_delay_time():
    assert delay_time([10.0], [5.0])[0] == 15.0


def test_mt_episodes():
    # binary 7: three steps of one phase, then the donor's stellar type changes (new episode);
    # binary 3 (listed in between, out of order): one step, then the other star becomes the donor
    seed = np.array([7, 7, 3, 7, 3, 7])
    counter = np.array([1, 2, 1, 3, 2, 4])
    st1 = np.array([2, 2, 1, 2, 1, 4])
    st2 = np.array([1, 1, 1, 1, 1, 1])
    r1b = np.array([1, 1, 1, 1, 0, 1]); r1a = r1b.copy()
    r2b = np.array([0, 0, 0, 0, 1, 0]); r2a = r2b.copy()
    ep = mt_episode_numbers(seed, st1, st2, r1b, r2b, r1a, r2a, mt_event_number=counter)
    assert list(ep) == [1, 1, 1, 1, 2, 2]


def test_mt_episodes_time_gaps():
    seed = np.array([1, 1, 1])
    same = np.array([14, 14, 14]); flag = np.ones(3)
    t0, t1 = np.array([0.0, 1.0, 5.0]), np.array([1.0, 2.0, 6.0])     # pause between rows 2 and 3
    args = (seed, same, same, flag, 0 * flag, flag, 0 * flag)
    assert list(mt_episode_numbers(*args, time_before_mt=t0, time_after_mt=t1)) == [1, 1, 1]
    assert list(mt_episode_numbers(*args, time_before_mt=t0, time_after_mt=t1,
                                   split_on_time_gaps=True)) == [1, 1, 2]


def test_ce_summary():
    from growl_tools.derive import ce_summary
    dco_seed = np.array([5, 9, 2])
    ce_seed = np.array([9, 5, 9, 7])          # binary 9 had two common envelopes, 2 had none
    optimistic = np.array([0, 1, 0, 1])
    immediate = np.array([1, 0, 0, 0])
    s = ce_summary(dco_seed, ce_seed, optimistic, immediate)
    assert list(s["n_common_envelopes"]) == [1, 2, 0]
    assert list(s["optimistic_ce"]) == [1, 0, 0]
    assert list(s["immediate_rlof_after_ce"]) == [0, 1, 0]
