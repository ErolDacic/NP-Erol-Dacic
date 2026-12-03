"""Deterministički generator sintetičkih podataka bez ličnih podataka."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class ReservationData:
    rate_cents: NDArray[np.int64]
    nights: NDArray[np.int64]
    guests: NDArray[np.int64]
    discount_percent: NDArray[np.int64]

    def __post_init__(self) -> None:
        lengths = {len(self.rate_cents), len(self.nights), len(self.guests), len(self.discount_percent)}
        if len(lengths) != 1:
            raise ValueError("Sva polja moraju imati isti broj redova")
        if any(arr.ndim != 1 for arr in (self.rate_cents, self.nights, self.guests, self.discount_percent)):
            raise ValueError("Sva polja moraju biti jednodimenzionalna")
        if (self.rate_cents < 0).any() or (self.nights < 1).any() or (self.guests < 1).any():
            raise ValueError("Cijene moraju biti nenegativne; noći i gosti pozitivni")
        if ((self.discount_percent < 0) | (self.discount_percent > 100)).any():
            raise ValueError("Popust mora biti u opsegu 0 do 100")

    @property
    def size(self) -> int:
        return len(self.nights)


def generate_reservations(count: int, seed: int = 42) -> ReservationData:
    """Generiše ponovljiv skup; cijene su u centima za tačno sabiranje."""
    if count < 1:
        raise ValueError("Broj rezervacija mora biti pozitivan")
    rng = np.random.default_rng(seed)
    return ReservationData(
        rate_cents=rng.integers(4500, 24000, count, dtype=np.int64),
        nights=rng.integers(1, 15, count, dtype=np.int64),
        guests=rng.integers(1, 5, count, dtype=np.int64),
        discount_percent=rng.integers(0, 26, count, dtype=np.int64),
    )
