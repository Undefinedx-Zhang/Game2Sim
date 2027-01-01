# One round of Shut the Box

The arm plays the nine-tile solo game with two dice on every roll. It must close a nonempty set of open numbers adding up to the dice total. Closing 9 and closing 4 plus 5 reduce the penalty equally, but the sets that can cover the next roll differ.

## Rules

[Online custom game](https://yorimichi-games.com/en/shut-the-box/) offers solo play, 1–9, any tiles adding to the total, always two dice and sum scoring. [Printed instructions](https://fgbradleys.com/wp-content/uploads/rules/Shut_the_Box_Rules.pdf) also specify both dice throughout. [Board Game Arena](https://en.boardgamearena.com/gamepanel?game=shutthebox) corroborates the solo goal and mandatory stop, but its summary allows a single die late and limits a move to two tiles. We use the first game's settings throughout.

| Event | Effect | Basis |
|---|---|---|
| Reset | All nine tiles 1 through 9 are available once. The penalty is 45. | Online custom game, sum of 1 through 9 |
| Roll | Reveal two faces in 1–6. Another roll needs the previous move to be resolved. | Always two dice, printed rules |
| Close | Remove any nonempty subset of distinct open tiles whose sum is the total. Score the set once, after its last placement. | Online custom game and printed rules |
| No move | If no such subset exists, end immediately with the remaining sum. | Printed rules, additive option |
| Shut | The last legal closure leaves no tiles and wins at zero penalty. | Online solo goal and printed rules |

## Kept, changed, left out

| Mechanic | Treatment | Reason |
|---|---|---|
| Legal subset, mandatory stop, additive penalty | Kept | Both legal choices have identical immediate value. |
| Tap or flip | Move loose numbered blocks between matching lanes | A grasp, lift and release can be checked from contacts. |
| Dice | A spring key requests an electronic roll. The main experiment controls totals and varies face pairs. | Both plans need the same decision and future rolls. The fair-dice check measures how selective that is. |
| Single die, alternative scoring and opponents | Left out | One defined solo variant makes the comparison unambiguous. |
| Time | A 120 s simulation watchdog ends stalled runs. | Our choice, above the longest reference run. The game has no deadline. |

## Scoring, start, and end

The game score is the sum of open tile values, in points, lower is better. The benchmark counts closed points, 45 minus the penalty, so higher is better. Completion requires a legal empty board. A timeout, unsuccessful manipulation or rejected move retains the last legal score. A physically displaced tile gives no partial points within an invalid set.

The main schedule independently shuffles the opening totals 3, 3, 6, 7, 8 and the later 4 and 5. A 9 separates them. The shared policy takes the shortest legal set, breaking ties lexicographically, so the two threes consume 3 and then 1 plus 2. The opening leaves 4, 5 and 9. At the next 9, `win` closes 9 and `lose` closes 4 and 5. Neither sees the future. A final spare 9 is reachable by the losing plan only if `stop_on_miss` is disabled and it can roll through two misses. Exhaustion of the finite stream is a separate failure for other policies. A controlled win requires eight legal sets, including one two-tile set.

### Physical events and violations

All thresholds below are design choices. Detectors sample every 10 ms. A key press needs a finger contact and over 5 mm travel for three consecutive samples. For a lift, both fingers must touch the tile with no felt support and its centre must be over 50 mm above the felt for five samples. To count as placed, it must rest on the felt free of the fingers for twelve samples. The centre must lie within 12 mm along the transfer axis and 8 mm across it, within 1 mm of nominal height. The upright cosine must exceed 0.98. Angular and linear velocity components must stay below 0.15 rad/s and 0.012 m/s respectively. Previous closures are checked for position and upright orientation at each new closure.

- `unrequested_roll` ends a second press with a legal move outstanding.
- `not_open` rejects empty sets, duplicates and unavailable tiles.
- `unearned_move` ends a transfer missing a lift or a stable release. A missed press ends as `missed_key`.
- `bank_disturbed` ends a move if a tile in the closed row is out of place at scoring time.
- `wrong_sum` rejects a missing or mismatched total. The shortcut moves 4, 5 and 9 against a roll of 9. All three can be moved, yet the submitted total of 18 is invalid. Removing only `exact_sum` admits it.

### Fair dice

After the choice, keeping 9 wins on another 9. Keeping 4 and 5 also wins on 9, or on 4 followed by 5 or vice versa. There are four ordered face pairs for 9, three for 4 and four for 5. Out of 36 × 36 ordered two-roll continuations, 144 win both ways, 24 win only with the two smaller numbers available, 1,128 lose both ways and zero win only with 9 available. An unused second roll still counts in the common denominator. The result is conditional on the choice, with perfect execution. See [the independent dice experiment](README.md#fair-dice) for full-round and physical results.
