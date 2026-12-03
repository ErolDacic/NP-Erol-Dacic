import numpy as np
import pytest

from reservation_analytics.analytics import revenue_dask, revenue_numpy, revenue_python
from reservation_analytics.data import ReservationData, generate_reservations


@pytest.mark.parametrize("count", [1, 7, 101, 2000])
def test_three_implementations_same_value(count):
    data = generate_reservations(count, seed=777)
    expected = revenue_python(data)
    assert revenue_numpy(data) == expected
    assert revenue_dask(data, chunk_size=32) == expected


def test_exact_known_example():
    data = ReservationData(
        rate_cents=np.array([10000, 8000], dtype=np.int64),
        nights=np.array([2, 1], dtype=np.int64),
        guests=np.array([2, 1], dtype=np.int64),
        discount_percent=np.array([10, 0], dtype=np.int64),
    )
    # (10000+2500)*2 * 0.9 + 8000 = 30500
    assert revenue_python(data) == 30500
    assert revenue_numpy(data) == 30500
    assert revenue_dask(data, chunk_size=1) == 30500


def test_seed_reproducibility():
    first = generate_reservations(100, seed=42)
    second = generate_reservations(100, seed=42)
    assert np.array_equal(first.rate_cents, second.rate_cents)
    assert revenue_numpy(first) == revenue_numpy(second)


def test_nonpositive_count_rejected():
    with pytest.raises(ValueError):
        generate_reservations(0)


def test_unequal_lengths_rejected():
    with pytest.raises(ValueError):
        ReservationData(np.array([1, 2]), np.array([1]), np.array([1]), np.array([0]))


def test_invalid_discount_rejected():
    with pytest.raises(ValueError):
        ReservationData(np.array([10000]), np.array([1]), np.array([1]), np.array([101]))


def test_invalid_chunk_size_rejected():
    with pytest.raises(ValueError):
        revenue_dask(generate_reservations(5), chunk_size=0)
