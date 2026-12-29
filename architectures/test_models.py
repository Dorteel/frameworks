"""Small checks for the mechanisms used in the notebooks."""
import unittest

import torch

from attention.model import Lookup, sample as tables
from cnn.model import StrokeCNN, sample as strokes
from rnn.model import RecallRNN, sample as streams
from transformer.model import CopyTransformer, sample as sequences


class MechanismTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7)
        torch.set_num_threads(1)

    def test_reset_erases_prefix(self):
        x, _ = streams(1)
        pair = x.repeat(2, 1, 1)
        pair[1, 0, 0] *= -1
        _, h = RecallRNN()(pair, reset_at=4)
        self.assertFalse(torch.equal(h[0, 0], h[1, 0]))
        torch.testing.assert_close(h[0, 4:], h[1, 4:])

    def test_stroke_labels_and_pooling(self):
        x, labels = strokes(32, noise=0)
        self.assertTrue(torch.all(x.sum((1, 2, 3)) == 5))
        vertical = x.sum(-2).amax((1, 2)) == 5
        self.assertTrue(torch.equal(labels.bool(), vertical))
        net = StrokeCNN()
        logits, maps = net(x)
        torch.testing.assert_close(logits, net.readout(maps.flatten(2).max(2).values))

    def test_reordering_key_value_pairs_preserves_answer(self):
        (q, k, v), y = tables(8)
        slot = (q[:, None] == k).int().argmax(1)
        torch.testing.assert_close(v[torch.arange(8), slot], y)
        for scoring in ("dot", "additive"):
            net = Lookup(scoring=scoring)
            log_p, weights = net(q, k, v)
            reversed_p, reversed_weights = net(q, k.flip(1), v.flip(1))
            torch.testing.assert_close(weights.sum(-1), torch.ones(8))
            torch.testing.assert_close(log_p.exp().sum(-1), torch.ones(8))
            torch.testing.assert_close(log_p, reversed_p)
            torch.testing.assert_close(weights.flip(1), reversed_weights)

    def test_causal_mask_and_generation(self):
        x, y = sequences(8)
        torch.testing.assert_close(x[:, 5:], y[:, :-1])
        net = CopyTransformer()
        logits, weights = net(x)
        self.assertEqual(weights.triu(1).count_nonzero().item(), 0)
        torch.testing.assert_close(weights.sum(-1), torch.ones_like(weights[..., 0]))
        for end in range(1, x.size(1)):
            prefix, _ = net(x[:, :end])
            torch.testing.assert_close(logits[:, :end], prefix, atol=1e-6, rtol=1e-5)
        generated = net.generate(x[:, :5], 4)
        torch.testing.assert_close(generated[:, :5], x[:, :5])
        self.assertEqual(generated.size(1), 9)


if __name__ == "__main__":
    unittest.main()
