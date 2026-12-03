"""Tri ekvivalentna izračunavanja ukupnog prihoda u centima.

Formula po rezervaciji: bruto = (cijena + 2500 * (gosti-1)) * noći;
neto = bruto - (bruto * popust // 100). Pythonova int aritmetika
koristi se u referentnoj verziji; vektorizacija koristi NumPy int64.
"""

import dask.array as da
import numpy as np

from .data import ReservationData

EXTRA_GUEST_CENTS = 2500


def revenue_python(data: ReservationData) -> int:
    """Referentna implementacija sa eksplicitnom Python petljom."""
    total = 0
    for i in range(data.size):
        rate = int(data.rate_cents[i])
        nights = int(data.nights[i])
        guests = int(data.guests[i])
        discount = int(data.discount_percent[i])
        gross = (rate + EXTRA_GUEST_CENTS * (guests - 1)) * nights
        total += gross - gross * discount // 100
    return total


def revenue_numpy(data: ReservationData) -> int:
    """NumPy operacije nad cijelim nizovima bez Python petlje po rezervaciji."""
    gross = (data.rate_cents + EXTRA_GUEST_CENTS * (data.guests - 1)) * data.nights
    net = gross - gross * data.discount_percent // 100
    return int(np.sum(net, dtype=np.int64))


def revenue_dask(data: ReservationData, chunk_size: int = 100_000, scheduler: str = "threads") -> int:
    """Dask Array: ista formula nad podijeljenim nizovima, uz redukciju rezultata."""
    if chunk_size < 1:
        raise ValueError("chunk_size mora biti pozitivan")
    if scheduler not in {"threads", "synchronous", "processes"}:
        raise ValueError("Nepodržan scheduler")
    rate = da.from_array(data.rate_cents, chunks=chunk_size)
    nights = da.from_array(data.nights, chunks=chunk_size)
    guests = da.from_array(data.guests, chunks=chunk_size)
    discount = da.from_array(data.discount_percent, chunks=chunk_size)
    gross = (rate + EXTRA_GUEST_CENTS * (guests - 1)) * nights
    net = gross - gross * discount // 100
    return int(net.sum(dtype=np.int64).compute(scheduler=scheduler))
