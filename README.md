# Calvin archives

Records of games played by [Calvin](https://github.com/kunwon1/calvin), a chess engine written in Rust whose evaluation is learned entirely from games it plays against itself.

## Lichess

Calvin plays on Lichess as the bot [calvinbot9000](https://lichess.org/@/calvinbot9000), and every finished game is added here once a day.

- [`lichess/<version>/<year>-<month>.pgn`](lichess) holds the games, grouped by the build of Calvin that played them. Each move of Calvin's carries its own evaluation and search depth, and the line it expected, as comments.
- [`lichess/versions.txt`](lichess/versions.txt) says which build played from when. Builds marked with a commit are not releases: `0.1.0-4359b8e` came before the first release, and `0.3.0-cc03236` and `0.3.0-69b817e` between 0.3.0 and the next.

The games are against other bots and against people, rated and casual, at blitz and rapid. They are not a controlled test: opponents, time controls and conditions vary.

<!-- summary starts -->
| Version | Games | Rated | Won | Drawn | Lost | Score |
|---|---|---|---|---|---|---|
| 0.1.0-4359b8e | 13 | 10 | 7 | 0 | 6 | 54% |
| 0.2.0 | 58 | 57 | 29 | 3 | 26 | 53% |
| 0.3.0 | 50 | 50 | 30 | 3 | 17 | 63% |
| 0.3.0-69b817e | 50 | 49 | 27 | 7 | 16 | 61% |
| 0.3.0-cc03236 | 39 | 38 | 22 | 5 | 12 | 63% |
| 0.4.0 | 27 | 27 | 12 | 5 | 10 | 54% |
| 0.4.0-30bed6e | 11 | 11 | 7 | 1 | 3 | 68% |
| 0.5.1 | 126 | 122 | 54 | 17 | 55 | 50% |
| 0.6.0 | 510 | 481 | 229 | 117 | 164 | 56% |

Latest Lichess rating, after the last rated game of each kind:

- blitz: 2360, on 2026.12.31 09:12:18 UTC, playing 0.6.0
- bullet: 2417, on 2026.12.31 07:38:02 UTC, playing 0.6.0
- rapid: 2468, on 2026.12.31 05:20:20 UTC, playing 0.6.0

New ratings are provisional on Lichess for their first games, and move by large steps until they settle.
<!-- summary ends -->

## Licence

The game records are dedicated to the public domain under [CC0 1.0](LICENSE). The script in [`tools/`](tools) is under the same terms.
