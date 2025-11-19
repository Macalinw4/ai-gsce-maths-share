from dataclasses import dataclass
import random

@dataclass(frozen=True)
class Band:
    n_small: tuple[int,int]
    n_med: tuple[int,int]
    allow_neg: bool
    multi_step: bool

def band_for_grade(g: int) -> Band:
    g = max(1, min(9, int(g)))
    if g <= 2:  return Band((1,10),  (1,20),  False, False)
    if g <= 4:  return Band((1,20),  (1,50),  False, False)
    if g <= 6:  return Band((1,50),  (1,100), True,  True)
    if g <= 8:  return Band((1,80),  (1,150), True,  True)
    return        Band((1,120), (1,200), True,  True)

def pick_int(lo_hi: tuple[int,int], allow_neg: bool, exclude_zero=False) -> int:
    a,b = lo_hi
    v = random.randint(a,b)
    if allow_neg and random.random() < 0.35: v = -v
    if exclude_zero and v == 0: return pick_int(lo_hi, allow_neg, True)
    return v
