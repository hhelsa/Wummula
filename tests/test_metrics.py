import pytest

from wummula.metrics import binary_metrics, top_k_accuracy

C, N = "crisis", "not_crisis"


def test_binary_metrics_known_values():
    y_true = [C, C, C, C, N, N, N, N, N, N]
    y_pred = [C, C, C, N, C, N, N, N, N, N]
    m = binary_metrics(y_true, y_pred)
    assert (m.tp, m.fn, m.fp, m.tn) == (3, 1, 1, 5)
    assert m.recall == pytest.approx(0.75)
    assert m.precision == pytest.approx(0.75)
    assert m.f1 == pytest.approx(0.75)
    assert m.n == 10


def test_undefined_metrics_are_none_not_zero():
    m = binary_metrics([N, N], [N, N])
    assert m.recall is None and m.precision is None and m.f1 is None


def test_zero_f1_when_all_wrong():
    m = binary_metrics([C, N], [N, C])
    assert m.recall == 0 and m.precision == 0 and m.f1 == 0


def test_invalid_labels_rejected():
    with pytest.raises(ValueError):
        binary_metrics(["yes"], [C])


def test_top_k_accuracy():
    expected = ["a", "b", "c", "d"]
    retrieved = [["a", "x", "y"], ["x", "b", "y"], ["x", "y", "c"], ["x", "y", "z"]]
    assert top_k_accuracy(expected, retrieved, 1) == 0.25
    assert top_k_accuracy(expected, retrieved, 3) == 0.75
    assert top_k_accuracy([], [], 1) is None
