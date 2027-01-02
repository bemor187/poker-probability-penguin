"""Tests for poker_penguin.py."""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poker_penguin import (  # noqa: E402
    PokerPenguin,
    best_hand,
    parse_cards,
)


def hand(s):
    return parse_cards(s)


class TestBestHand(unittest.TestCase):
    def test_high_card(self):
        score = best_hand(hand('Ah Kd 9c 5s 3d'))
        self.assertEqual(score[0], 0)

    def test_pair(self):
        score = best_hand(hand('Ah Ad 9c 5s 3d'))
        self.assertEqual(score[0], 1)

    def test_two_pair(self):
        score = best_hand(hand('Ah Ad 9c 9s 3d'))
        self.assertEqual(score[0], 2)

    def test_trips(self):
        score = best_hand(hand('Ah Ad Ac 9s 3d'))
        self.assertEqual(score[0], 3)

    def test_straight(self):
        score = best_hand(hand('6h 5d 4c 3s 2d'))
        self.assertEqual(score[0], 4)
        self.assertEqual(score[1], 4)  # 6-high

    def test_flush(self):
        score = best_hand(hand('Ah Kh 7h 4h 2h'))
        self.assertEqual(score[0], 5)

    def test_full_house(self):
        score = best_hand(hand('Ah Ad Ac 9s 9d'))
        self.assertEqual(score[0], 6)

    def test_quads(self):
        score = best_hand(hand('Ah Ad Ac As 9d'))
        self.assertEqual(score[0], 7)

    def test_straight_flush(self):
        score = best_hand(hand('6h 5h 4h 3h 2h'))
        self.assertEqual(score[0], 8)

    def test_category_order(self):
        hands = [
            hand('6h 5h 4h 3h 2h'),  # straight flush
            hand('Ah Ad Ac As 9d'),  # quads
            hand('Ah Ad Ac 9s 9d'),  # full house
            hand('Ah Kh 9h 5h 3h'),  # flush
            hand('6h 5d 4c 3s 2d'),  # straight
            hand('Ah Ad Ac 9s 3d'),  # trips
            hand('Ah Ad 9c 9s 3d'),  # two pair
            hand('Ah Ad 9c 5s 3d'),  # pair
            hand('Ah Kd 9c 5s 3d'),  # high card
        ]
        scores = [best_hand(h) for h in hands]
        for better, worse in zip(scores, scores[1:]):
            self.assertGreater(better, worse)

    def test_aces_beat_twos(self):
        self.assertGreater(
            best_hand(hand('Ah Ad 9c 5s 3d')),
            best_hand(hand('2h 2d 9c 5s 3d')),
        )

    def test_kicker_decides_two_pair(self):
        self.assertGreater(
            best_hand(hand('Ah Ad 9c 9s Kd')),
            best_hand(hand('Ah Ad 9c 9s Qd')),
        )

    def test_wheel_loses_to_six_high(self):
        wheel = best_hand(hand('Ah 2d 3c 4s 5d'))
        straight_six = best_hand(hand('6h 2d 3c 4s 5d'))
        self.assertEqual(wheel[0], 4)
        self.assertEqual(wheel[1], 3)  # 5-high
        self.assertLess(wheel, straight_six)

    def test_seven_cards_five_hearts_is_flush(self):
        score = best_hand(hand('Ah Kh 7h 4h 2h 9c 3d'))
        self.assertEqual(score[0], 5)

    def test_best_five_of_seven(self):
        score = best_hand(hand('Ah Ad Ac Kd Kh 2s 3c'))
        self.assertEqual(score[0], 6)  # full house, aces over kings


class TestHelpers(unittest.TestCase):
    def test_parse_cards(self):
        self.assertEqual(parse_cards('Ah 10d 2c'), ['Ah', 'Td', '2c'])

    def test_outs_for_flush(self):
        p = PokerPenguin()
        hole = ['Ah', 'Kh']
        board = ['2h', '7h', '9c']
        p.see_cards(hole + board)
        self.assertEqual(p.outs_for_flush(hole, board), 9)

    def test_pocket_aces_equity(self):
        p = PokerPenguin()
        random.seed(1)
        equity = p.monte_carlo_equity(['Ah', 'Ad'], [], n_sims=3000)
        self.assertGreaterEqual(equity, 80)
        self.assertLessEqual(equity, 89)


if __name__ == '__main__':
    unittest.main()
