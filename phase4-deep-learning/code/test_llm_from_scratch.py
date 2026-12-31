import math

import pytest
import torch
import torch.nn as nn

from llm_from_scratch import MHA, LoRALinear, bpe_train, dpo_loss, rrf, sample


@pytest.fixture(autouse=True)
def _seed():
    torch.manual_seed(0)


def test_kv_cache_matches_full_forward():
    """逐 token 解码必须与一次算完整段的结果一致。"""
    m, x = MHA(32, 4), torch.randn(2, 6, 32)
    full, _ = m(x)
    out, cache = m(x[:, :4])
    outs = [out]
    for i in (4, 5):
        out, cache = m(x[:, i:i + 1], cache)
        outs.append(out)
    assert torch.allclose(full, torch.cat(outs, 1), atol=1e-5)
    assert cache[0].shape == (2, 4, 6, 8)


def test_attention_is_causal():
    """改动未来的 token，不能影响之前的输出。"""
    m, x = MHA(32, 4), torch.randn(1, 6, 32)
    y = x.clone()
    y[:, 4:] += 1
    a, b = m(x)[0], m(y)[0]
    assert torch.allclose(a[:, :4], b[:, :4], atol=1e-6)
    assert not torch.allclose(a[:, 4:], b[:, 4:])


def test_lora_starts_as_identity_and_freezes_base():
    base = nn.Linear(8, 4)
    lora, x = LoRALinear(base, r=2), torch.randn(3, 8)
    assert torch.equal(lora(x), base(x))
    lora(x).sum().backward()
    assert base.weight.grad is None and lora.B.grad is not None
    assert sum(p.numel() for p in lora.parameters() if p.requires_grad) == 2 * (8 + 4)


def test_top_p_keeps_the_token_crossing_the_threshold():
    logits = torch.log(torch.tensor([[0.5, 0.3, 0.15, 0.05]]))
    seen = {int(sample(logits, 1.0, 0.7)) for _ in range(500)}
    assert seen == {0, 1}
    assert int(sample(logits, 0)) == 0


def test_dpo_loss():
    z = torch.zeros(2)
    assert dpo_loss(z, z, z, z).item() == pytest.approx(math.log(2))
    assert dpo_loss(z + 5, z, z, z) < dpo_loss(z, z, z, z)


def test_bpe_merges_most_frequent_pair_first():
    words = ["low"] * 5 + ["lower"] * 2 + ["newest"] * 6 + ["widest"] * 3
    assert bpe_train(words, 2) == [("e", "s"), ("es", "t")]
    assert bpe_train(["a"], 3) == []


def test_rrf_rewards_agreement():
    assert rrf([["a", "b", "c"], ["b", "c", "d"]])[0] == "b"
