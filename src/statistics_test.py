import math
import random
from typing import Any, Dict, List


def _percentile(sorted_values: List[float], q: float) -> float:
    """Tính phân vị thứ q (0 <= q <= 1) theo nội suy tuyến tính trên dãy đã sắp xếp."""
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]
    pos = q * (len(sorted_values) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_values[lo]
    weight = pos - lo
    return sorted_values[lo] * (1.0 - weight) + sorted_values[hi] * weight


def paired_bootstrap_test(
    scores_a: List[float],
    scores_b: List[float],
    n_resamples: int = 1000,
    alpha: float = 0.05,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Kiểm định ý nghĩa thống kê bằng Paired Bootstrap (mặc định B = 1000 lần lấy mẫu lại có hoàn lại).
    So sánh phương pháp A (scores_a) với phương pháp B (scores_b) trên cùng tập N bài báo:
    - Tính hiệu trung bình quan sát: mean(A) - mean(B).
    - Tính khoảng tin cậy (1 - alpha) x 100% (mặc định CI 95%) bằng phương pháp phân vị.
    - Tính giá trị p-value hai phía (centered paired bootstrap dưới giả thuyết H0: diff = 0).
    """
    if len(scores_a) != len(scores_b):
        raise ValueError("Hai danh sách điểm phải có cùng độ dài N.")
    n = len(scores_a)
    if n == 0 or n_resamples <= 0:
        return {
            "n": n,
            "mean_a": 0.0,
            "mean_b": 0.0,
            "obs_diff": 0.0,
            "ci_low": 0.0,
            "ci_high": 0.0,
            "p_value": 1.0,
            "prob_a_gt_b": 0.0,
            "significant_ci": False,
            "significant_p": False,
            "is_significant": False,
            "n_resamples": n_resamples,
        }

    diffs = [a - b for a, b in zip(scores_a, scores_b)]
    mean_a = sum(scores_a) / n
    mean_b = sum(scores_b) / n
    obs_diff = sum(diffs) / n

    rng = random.Random(seed)
    boot_diffs: List[float] = []
    extreme_count = 0
    positive_count = 0

    for _ in range(n_resamples):
        sample_sum = 0.0
        for _ in range(n):
            sample_sum += diffs[rng.randrange(n)]
        boot_mean = sample_sum / n
        boot_diffs.append(boot_mean)

        if boot_mean > 0.0:
            positive_count += 1
        # Dưới H0 (mean = 0), phân phối lệch tâm là (boot_mean - obs_diff)
        if abs(boot_mean - obs_diff) >= abs(obs_diff) - 1e-15:
            extreme_count += 1

    boot_diffs.sort()
    ci_low = _percentile(boot_diffs, alpha / 2.0)
    ci_high = _percentile(boot_diffs, 1.0 - alpha / 2.0)
    p_value = extreme_count / float(n_resamples)
    prob_a_gt_b = positive_count / float(n_resamples)
    significant_ci = (ci_low > 0.0) or (ci_high < 0.0)
    significant_p = p_value < alpha

    return {
        "n": n,
        "mean_a": mean_a,
        "mean_b": mean_b,
        "obs_diff": obs_diff,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "p_value": p_value,
        "prob_a_gt_b": prob_a_gt_b,
        "significant_ci": significant_ci,
        "significant_p": significant_p,
        "is_significant": significant_ci and significant_p,
        "n_resamples": n_resamples,
    }


def paired_sign_test(
    scores_a: List[float],
    scores_b: List[float],
    alpha: float = 0.05,
    tol: float = 1e-12
) -> Dict[str, Any]:
    """
    Kiểm định dấu hai phía chính xác (Exact Two-Sided Binomial Sign Test) trên N cặp điểm.
    Bỏ qua các cặp hòa (|a - b| <= tol), kiểm tra giả thuyết H0: P(A > B) = 0.5.
    """
    if len(scores_a) != len(scores_b):
        raise ValueError("Hai danh sách điểm phải có cùng độ dài N.")

    wins = 0
    losses = 0
    ties = 0
    for a, b in zip(scores_a, scores_b):
        diff = a - b
        if diff > tol:
            wins += 1
        elif diff < -tol:
            losses += 1
        else:
            ties += 1

    n_eff = wins + losses
    if n_eff == 0:
        p_value = 1.0
    else:
        k = min(wins, losses)
        tail_sum = sum(math.comb(n_eff, j) for j in range(k + 1))
        p_value = min(1.0, 2.0 * (tail_sum / float(2 ** n_eff)))

    return {
        "n": len(scores_a),
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "n_effective": n_eff,
        "p_value": p_value,
        "significant": p_value < alpha,
    }


def compare_methods_statistically(
    per_article_a: List[Dict[str, Any]],
    per_article_b: List[Dict[str, Any]],
    n_resamples: int = 1000,
    alpha: float = 0.05,
    seed: int = 42
) -> Dict[str, Dict[str, Any]]:
    """
    Chạy đồng thời Paired Bootstrap (CI 95%, p-value) và Sign Test cho cả ROUGE-1, ROUGE-2, ROUGE-L F1.
    """
    results: Dict[str, Dict[str, Any]] = {}
    for offset, metric in enumerate(("rouge_1", "rouge_2", "rouge_l")):
        scores_a = [item["scores"][metric]["f1"] for item in per_article_a]
        scores_b = [item["scores"][metric]["f1"] for item in per_article_b]
        boot = paired_bootstrap_test(
            scores_a,
            scores_b,
            n_resamples=n_resamples,
            alpha=alpha,
            seed=seed + offset
        )
        sign = paired_sign_test(scores_a, scores_b, alpha=alpha)
        results[metric] = {
            "bootstrap": boot,
            "sign_test": sign,
        }
    return results
