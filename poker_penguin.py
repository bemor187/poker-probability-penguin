#!/usr/bin/env python3
"""
Poker Probability Penguin - Card tracker, outs, and simple equity for Texas Hold'em
School project. Pure Python.
"""

import random
from collections import Counter

RANKS = '23456789TJQKA'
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
            p_score = self.crude_score(hole + sim_board)
            o_score = self.crude_score(opp_hole + sim_board)
            if p_score > o_score:
                wins += 1
            elif p_score == o_score:
                wins += 0.5
        return round(wins / n_sims * 100, 1)

    def crude_score(self, cards):
        ranks = [RANKS.index(c[0]) for c in cards]
        suits = [c[1] for c in cards]
        rank_counts = Counter(ranks)
        is_flush = len(set(suits)) == 1 and len(cards) >= 5
        if is_flush:
            return 600 + max(ranks)
        three = any(v >= 3 for v in rank_counts.values())
        pairs = sum(1 for v in rank_counts.values() if v >= 2)
        if three:
            return 400
        if pairs >= 2:
            return 300
        if pairs == 1:
            return 200 + max(k for k,v in rank_counts.items() if v >= 2)
        return max(ranks) if ranks else 0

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
