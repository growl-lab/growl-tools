"""Columns that GROWL computes from other columns when a data file does not store them.

These functions are used when a file is converted to the standard format (Task 6 of the GROWL
Task Force); they work on plain numpy arrays with standard names.
"""
import numpy as np


def delay_time(dco_formation_time, coalescence_time):
    """Time from the birth of the binary to the merger [Myr]."""
    return np.asarray(dco_formation_time) + np.asarray(coalescence_time)


def mt_episode_numbers(seed, stellar_type1_before_mt, stellar_type2_before_mt,
                       rlof1_before_mt, rlof2_before_mt, rlof1_after_mt, rlof2_after_mt,
                       mt_event_number=None, time_before_mt=None, time_after_mt=None,
                       split_on_time_gaps=False, gap_tolerance=1e-8):
    """Number the mass-transfer episodes of each binary, starting at 1.

    Rows are mass-transfer records (one per time step in default COMPAS output). Consecutive
    rows of the same binary belong to the same episode, unless

    - the stellar type of either star changes between them, or
    - the donor changes (which star is overflowing its Roche lobe), or
    - (only if ``split_on_time_gaps``) the next row does not start where the previous one ended,
      i.e. the mass transfer paused.

    Rows are put in order by seed and then by ``mt_event_number`` (or by time) before numbering;
    the result is returned in the original row order.
    """
    seed = np.asarray(seed)
    n = len(seed)
    if n == 0:
        return np.zeros(0, dtype="uint32")
    keys = [seed]
    if mt_event_number is not None:
        keys = [np.asarray(mt_event_number), seed]
    elif time_before_mt is not None:
        keys = [np.asarray(time_before_mt), seed]
    order = np.lexsort(keys)

    def o(x):
        return np.asarray(x)[order]

    s = o(seed)
    t1, t2 = o(stellar_type1_before_mt), o(stellar_type2_before_mt)
    donor1 = (o(rlof1_before_mt) > 0) | (o(rlof1_after_mt) > 0)
    donor2 = (o(rlof2_before_mt) > 0) | (o(rlof2_after_mt) > 0)

    new = np.ones(n, dtype=bool)
    same_binary = s[1:] == s[:-1]
    change = (t1[1:] != t1[:-1]) | (t2[1:] != t2[:-1]) | (donor1[1:] != donor1[:-1]) \
        | (donor2[1:] != donor2[:-1])
    if split_on_time_gaps:
        if time_before_mt is None or time_after_mt is None:
            raise ValueError("split_on_time_gaps needs time_before_mt and time_after_mt")
        change |= (o(time_before_mt)[1:] - o(time_after_mt)[:-1]) > gap_tolerance
    new[1:] = ~same_binary | change

    episode = np.cumsum(new)                         # global episode counter
    first_of_binary = np.r_[True, ~same_binary]
    offset = np.maximum.accumulate(np.where(first_of_binary, episode - 1, 0))
    result = np.empty(n, dtype="uint32")
    result[order] = episode - offset
    return result


def ce_summary(dco_seed, ce_seed, ce_optimistic=None, ce_immediate_rlof=None):
    """Per double compact object: number of common envelopes, and whether any of them was
    'optimistic' (Hertzsprung-gap donor) or followed by immediate Roche-lobe overflow.

    ``ce_seed`` (and the flags) are the columns of the common_envelopes table, one row per
    common-envelope event. Returns a dict with n_common_envelopes, optimistic_ce and
    immediate_rlof_after_ce (the last two only if the flags are given), aligned with ``dco_seed``.
    """
    dco_seed = np.asarray(dco_seed).ravel()
    ce_seed = np.asarray(ce_seed).ravel()
    seeds, counts = np.unique(ce_seed, return_counts=True)
    idx = np.searchsorted(seeds, dco_seed)
    idx_ok = np.clip(idx, 0, max(len(seeds) - 1, 0))
    found = (idx < len(seeds)) & (seeds[idx_ok] == dco_seed) if len(seeds) else np.zeros(len(dco_seed), bool)
    out = {"n_common_envelopes": np.where(found, counts[idx_ok] if len(seeds) else 0, 0).astype("uint32")}
    for name, flag in [("optimistic_ce", ce_optimistic), ("immediate_rlof_after_ce", ce_immediate_rlof)]:
        if flag is None:
            continue
        flagged = np.unique(ce_seed[np.asarray(flag).ravel() > 0])
        out[name] = np.isin(dco_seed, flagged).astype("uint8")
    return out
