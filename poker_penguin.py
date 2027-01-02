#!/usr/bin/env python3
"""
Poker Probability Penguin - Card tracker, outs, and simple equity for Texas Hold'em
School project. Pure Python.
"""

import random
from collections import Counter
from itertools import combinations

RANKS = '23456789TJQKA'
RANK_VALUES = {r: i for i, r in enumerate(RANKS)}
SUITS = 'hdcs'
ALL_CARDS = [r+s for r in RANKS for s in SUITS]

def parse_cards(s):
    """Parse 'Ah Kd 2c' into list of rank+suit (suit lower)"""
    s = s.replace(',', ' ').replace('10', 'T').upper()
    cards = []
    i = 0
    while i < len(s):
        if s[i] in '23456789TJQKA':
            if i+1 < len(s) and s[i+1] in 'HDCS':
                cards.append(s[i] + s[i+1].lower())
                i += 2
            else:
                i += 1
        else:
            i += 1
    return cards

class PokerPenguin:
    def __init__(self):
        self.seen = set()
        self.deck = set(ALL_CARDS)

    def reset(self):
        self.seen = set()
        self.deck = set(ALL_CARDS)

    def see_cards(self, cards):
        for c in cards:
            if c in self.deck:
                self.deck.remove(c)
                self.seen.add(c)

    def remaining(self):
        return len(self.deck)

    def count_suit(self, suit):
        return sum(1 for c in self.deck if c[1] == suit)

    def outs_for_flush(self, hole, board):
        all_known = hole + board
        suits = Counter(c[1] for c in all_known)
        for suit, cnt in suits.items():
            if cnt >= 4:
                return self.count_suit(suit)
        return 0

    def monte_carlo_equity(self, hole, board, n_sims=1000):
        if len(hole) != 2:
            return None
        known = set(hole + board)
        available = [c for c in self.deck if c not in known]
        wins = 0.0
        for _ in range(n_sims):
            random.shuffle(available)
            needed = 5 - len(board)
            sim_board = board + available[:needed]
            opp_hole = available[needed:needed+2]
            p_score = best_hand(hole + sim_board)
            o_score = best_hand(opp_hole + sim_board)
            if p_score > o_score:
                wins += 1
            elif p_score == o_score:
                wins += 0.5
        return round(wins / n_sims * 100, 1)

    def crude_score(self, cards):
        return best_hand(cards)


def _score_five(cards):
    """Score one 5-card hand as (category, tiebreak ranks...)."""
    ranks = sorted((RANK_VALUES[c[0]] for c in cards), reverse=True)
    suits = [c[1] for c in cards]
    is_flush = len(set(suits)) == 1
    counts = Counter(ranks)
    groups = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    unique = sorted(counts)
    straight_high = None
    if len(unique) == 5:
        if unique[-1] - unique[0] == 4:
            straight_high = unique[-1]
        elif unique == [0, 1, 2, 3, 12]:
            straight_high = 3  # wheel: A-2-3-4-5 counts as a 5-high straight
    if is_flush and straight_high is not None:
        return (8, straight_high)
    if groups[0][1] == 4:
        quad = groups[0][0]
        return (7, quad, max(r for r in ranks if r != quad))
    if groups[0][1] == 3 and groups[1][1] == 2:
        return (6, groups[0][0], groups[1][0])
    if is_flush:
        return (5,) + tuple(ranks)
    if straight_high is not None:
        return (4, straight_high)
    if groups[0][1] == 3:
        trips = groups[0][0]
        kickers = sorted((r for r in ranks if r != trips), reverse=True)
        return (3, trips, kickers[0], kickers[1])
    if groups[0][1] == 2 and groups[1][1] == 2:
        high_pair, low_pair = sorted((groups[0][0], groups[1][0]), reverse=True)
        kicker = max(r for r in ranks if r != high_pair and r != low_pair)
        return (2, high_pair, low_pair, kicker)
    if groups[0][1] == 2:
        pair = groups[0][0]
        kickers = sorted((r for r in ranks if r != pair), reverse=True)
        return (1, pair, kickers[0], kickers[1], kickers[2])
    return (0,) + tuple(ranks)


def best_hand(cards):
    """Return the best 5-card score from 5 to 7 cards.

    Higher tuples beat lower ones. Category order: high card 0, pair 1,
    two pair 2, trips 3, straight 4, flush 5, full house 6, quads 7,
    straight flush 8.
    """
    if not 5 <= len(cards) <= 7:
        raise ValueError('best_hand needs 5 to 7 cards')
    return max(_score_five(combo) for combo in combinations(cards, 5))

def interactive():
    print('=== Poker Probability Penguin ===')
    print('Commands: see Ah Kd | equity AhKh 2c3d4h | outs | reset | q')
    p = PokerPenguin()
    while True:
        cmd = input('\n> ').strip()
        low = cmd.lower()
        if low in ['q', 'quit']:
            break
        if low == 'reset':
            p.reset()
            print('Reset')
            continue
        if low.startswith('see '):
            cards = parse_cards(cmd[4:])
            p.see_cards(cards)
            print(f'Seen {len(p.seen)} | Remaining {p.remaining()}')
            continue
        if low.startswith('equity '):
            parts = cmd[7:].split()
            if parts:
                hole = parse_cards(parts[0])
                board = parse_cards(' '.join(parts[1:])) if len(parts) > 1 else []
                eq = p.monte_carlo_equity(hole, board, n_sims=500)
                print(f'Approx equity vs random: {eq}%')
            continue
        if low == 'outs':
            h = parse_cards(input('Hole: '))
            b = parse_cards(input('Board: '))
            print(f'Flush outs remaining: {p.outs_for_flush(h, b)}')
            continue
        print('Try: see, equity, outs, reset, q')

if __name__ == '__main__':
    interactive()
