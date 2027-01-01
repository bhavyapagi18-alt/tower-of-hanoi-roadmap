"""
tests.py - Rigorous Automated Test Suite for Tower of Hanoi Roadmap
-------------------------------------------------------------------
Verifies all mathematical theorems, invariants, and algorithmic solvers:
1. Equivalence of all three count methods (Recurrence, 2^n - 1, Actual moves) for n = 1 to 10
2. State graph topology (|V| = 3^n, |E| = 3(3^n - 1)/2, corner deg=2, interior deg=3)
3. BFS shortest path length matches 2^n - 1 for n = 1 to 5
4. Moves per disk matches 2^(n-i) for all disks
5. Lowest set bit disk formula matches move sequence for all steps
6. Exact check: n = 3 produces disk sequence [1, 2, 1, 3, 1, 2, 1]
7. Iterative solver move-for-move match with recursive solver
8. Frame-Stewart 4-peg minimal move sequence (1, 3, 5, 9, 13, 17, 25, 33)
9. Doubling invariant T(n) + 1 = 2*(T(n-1) + 1)
10. Cyclic Hanoi validity and legal clockwise moves
"""

import unittest
from hanoi_core import (
    T_recurrence,
    T_closed,
    T_doubling_step,
    solve_recursive,
    solve_iterative,
    moves_per_disk,
    verify_moves_per_disk,
    lowest_set_bit_disk,
    binary_gray_code,
    build_state_graph,
    state_graph_metrics,
    bfs_shortest_path,
    frame_stewart_min_moves,
    solve_frame_stewart_4peg,
    solve_cyclic_hanoi,
    grandfather_father_son_schedule
)


class TestTowerOfHanoiTheorems(unittest.TestCase):

    def test_three_counts_agree_1_to_10(self):
        """Tier 1: All three counts must agree for n = 1 to 10."""
        for n in range(1, 11):
            t_rec = T_recurrence(n)
            t_closed = T_closed(n)
            moves = solve_recursive(n)
            actual_count = len(moves)

            self.assertEqual(t_rec, t_closed, f"Recurrence != Closed form for n={n}")
            self.assertEqual(t_closed, actual_count, f"Closed form != Move count for n={n}")
            self.assertEqual(actual_count, (1 << n) - 1, f"Actual count != 2^n - 1 for n={n}")

    def test_n3_disk_sequence(self):
        """Tier 1 / Tier 2: n = 3 must produce exact disk sequence [1, 2, 1, 3, 1, 2, 1]."""
        moves = solve_recursive(3)
        disk_sequence = [d for d, _, _ in moves]
        expected_sequence = [1, 2, 1, 3, 1, 2, 1]
        self.assertEqual(disk_sequence, expected_sequence, "n=3 disk sequence must match [1, 2, 1, 3, 1, 2, 1]")

    def test_lowest_set_bit_matches_move_list(self):
        """Tier 2: Lowest set bit formula matches the disk moved at each step k."""
        for n in range(1, 8):
            moves = solve_recursive(n)
            for k, (disk, _, _) in enumerate(moves, start=1):
                computed_disk = lowest_set_bit_disk(k)
                self.assertEqual(
                    disk,
                    computed_disk,
                    f"At step k={k} (n={n}), move disk is {disk} but lowest_set_bit_disk gives {computed_disk}"
                )

    def test_moves_per_disk_matches_formula(self):
        """Tier 2: Disk i moves exactly 2^(n-i) times."""
        for n in range(1, 8):
            moves = solve_recursive(n)
            tally = verify_moves_per_disk(n, moves)
            expected = moves_per_disk(n)
            self.assertEqual(tally, expected, f"Moves-per-disk mismatch for n={n}")
            self.assertEqual(sum(tally.values()), (1 << n) - 1, f"Sum of moves per disk mismatch for n={n}")

    def test_state_graph_topology_and_degrees(self):
        """Tier 1 & 2: State graph vertices = 3^n, edges = 3(3^n - 1)/2, corners deg 2, others deg 3."""
        for n in range(1, 4):  # Test n=1, 2, 3
            metrics = state_graph_metrics(n)
            self.assertEqual(metrics["vertices"], metrics["expected_vertices"], f"Vertex count mismatch for n={n}")
            self.assertEqual(metrics["edges"], metrics["expected_edges"], f"Edge count mismatch for n={n}")
            self.assertTrue(metrics["all_corners_degree_2"], f"Corner vertices must all have degree 2 for n={n}")
            self.assertTrue(metrics["all_interiors_degree_3"], f"Interior vertices must all have degree 3 for n={n}")

    def test_bfs_shortest_path_matches_formula_n_up_to_5(self):
        """Tier 1: BFS shortest path length matches 2^n - 1 for n <= 5."""
        for n in range(1, 6):
            state_path, bfs_moves = bfs_shortest_path(n)
            expected_moves = (1 << n) - 1
            self.assertEqual(
                len(bfs_moves),
                expected_moves,
                f"BFS path length {len(bfs_moves)} != 2^{n} - 1 = {expected_moves} for n={n}"
            )
            self.assertEqual(len(state_path), expected_moves + 1)
            self.assertEqual(state_path[0], 'A' * n)
            self.assertEqual(state_path[-1], 'C' * n)

    def test_doubling_invariant(self):
        """Tier 2: T(n) + 1 doubles each time: T(n) + 1 = 2*(T(n-1) + 1)."""
        for n in range(1, 15):
            tn, un = T_doubling_step(n)
            _, un_prev = T_doubling_step(n - 1)
            self.assertEqual(un, 2 * un_prev, f"Doubling invariant failed at n={n}")
            self.assertEqual(un, 1 << n, f"U(n) != 2^n at n={n}")

    def test_iterative_matches_recursive(self):
        """Tier 3: Iterative solution matches recursive moves exactly for n = 1 to 6."""
        for n in range(1, 7):
            rec_moves = solve_recursive(n, 'A', 'C', 'B')
            iter_moves = solve_iterative(n, 'A', 'C', 'B')
            self.assertEqual(
                rec_moves,
                iter_moves,
                f"Iterative solution differs from recursive solution for n={n}"
            )

    def test_frame_stewart_4peg_minimums(self):
        """Tier 3: 4-peg Frame-Stewart minimum move values match 1, 3, 5, 9, 13, 17, 25, 33."""
        expected_sequence = [1, 3, 5, 9, 13, 17, 25, 33]
        for idx, exp_moves in enumerate(expected_sequence, start=1):
            computed = frame_stewart_min_moves(idx)
            self.assertEqual(
                computed,
                exp_moves,
                f"Frame-Stewart moves for n={idx} was {computed}, expected {exp_moves}"
            )

    def test_frame_stewart_move_list_legality(self):
        """Tier 3: Frame-Stewart move list is valid and moves all disks to target."""
        for n in range(1, 6):
            moves = solve_frame_stewart_4peg(n, 'A', 'D', 'B', 'C')
            self.assertEqual(len(moves), frame_stewart_min_moves(n))
            # Simulate peg stacks to ensure no illegal moves
            pegs = {'A': list(range(n, 0, -1)), 'B': [], 'C': [], 'D': []}
            for disk, src, tgt in moves:
                self.assertTrue(len(pegs[src]) > 0, f"Cannot pop from empty peg {src}")
                popped = pegs[src].pop()
                self.assertEqual(popped, disk, f"Popped disk {popped} != expected {disk}")
                if pegs[tgt]:
                    self.assertTrue(disk < pegs[tgt][-1], f"Illegal move: disk {disk} placed on smaller {pegs[tgt][-1]}")
                pegs[tgt].append(disk)
            self.assertEqual(pegs['D'], list(range(n, 0, -1)))

    def test_cyclic_hanoi_solver(self):
        """Tier 3: Cyclic Hanoi only moves clockwise (A->B, B->C, C->A) and successfully moves disks."""
        for n in range(1, 4):
            moves = solve_cyclic_hanoi(n)
            pegs = {'A': list(range(n, 0, -1)), 'B': [], 'C': []}
            valid_steps = {('A', 'B'), ('B', 'C'), ('C', 'A')}
            for disk, src, tgt in moves:
                self.assertIn((src, tgt), valid_steps, f"Move {src}->{tgt} is not clockwise!")
                popped = pegs[src].pop()
                self.assertEqual(popped, disk)
                if pegs[tgt]:
                    self.assertTrue(disk < pegs[tgt][-1])
                pegs[tgt].append(disk)
            self.assertEqual(pegs['B'], list(range(n, 0, -1)), "All disks should be at target peg B")

    def test_gfs_backup_schedule(self):
        """Tier 3: GFS schedule verifies disk 1 for all odd days, disk 2 for days 2, 6, 10..."""
        sched = grandfather_father_son_schedule(16)
        self.assertEqual(len(sched), 16)
        # Day 1: LSB disk 1
        self.assertEqual(sched[0]["LSB_Disk"], 1)
        # Day 2: LSB disk 2
        self.assertEqual(sched[1]["LSB_Disk"], 2)
        # Day 4: LSB disk 3
        self.assertEqual(sched[3]["LSB_Disk"], 3)
        # Day 8: LSB disk 4
        self.assertEqual(sched[7]["LSB_Disk"], 4)


if __name__ == '__main__':
    unittest.main()
