"""Adds the Lichess bot's finished games to this archive and rebuilds the
summary in README.md.

Usage: python tools/update.py [GAMES_FOLDER]

GAMES_FOLDER holds one PGN file per game, as lichess-bot saves them; by
default ~/calvin-tools/lichess-games. Each finished game goes once into
lichess/<version>/<year>-<month>.pgn, the version taken from
lichess/versions.txt by the game's start time. Games that never got going
(result "*") are left out. Prints how many games were added.
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LICHESS = ROOT / "lichess"
PUBLISHED = LICHESS / "published.txt"
BOT = "calvinbot9000"
START, END = "<!-- summary starts -->", "<!-- summary ends -->"


def read_text(path):
    data = path.read_bytes()
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        # Records saved before lichess-bot was set to UTF-8.
        return data.decode("cp1252")


def headers(text):
    return dict(re.findall(r'^\[(\w+) "(.*)"\]$', text, re.M))


def versions():
    found = []
    for line in (LICHESS / "versions.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            start, version, *_ = line.split()
            found.append((start, version))
    return sorted(found)


def version_at(moment, table):
    current = None
    for start, version in table:
        if start <= moment:
            current = version
    return current


def published():
    if not PUBLISHED.exists():
        return {}
    pairs = (line.split() for line in PUBLISHED.read_text(encoding="utf-8").splitlines())
    return {pair[0]: pair[1] for pair in pairs if len(pair) == 2}


def add_games(folder):
    table, done, added = versions(), published(), 0
    games = []
    for path in sorted(folder.glob("*.pgn")):
        text = read_text(path).replace("\r\n", "\n").strip() + "\n"
        tags = headers(text)
        game_id = tags.get("GameId")
        if not game_id or game_id in done or tags.get("Result", "*") == "*":
            continue
        moment = tags["UTCDate"].replace(".", "-") + "T" + tags["UTCTime"] + "Z"
        games.append((moment, game_id, text))
    for moment, game_id, text in sorted(games):
        version = version_at(moment, table)
        if version is None:
            continue
        target = LICHESS / version / (moment[:7] + ".pgn")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8", newline="\n") as file:
            file.write(text + "\n")
        done[game_id] = version
        added += 1
    PUBLISHED.write_text(
        "".join(f"{game} {version}\n" for game, version in done.items()),
        encoding="utf-8",
        newline="\n",
    )
    return added


def summary():
    by_version = defaultdict(lambda: defaultdict(int))
    ratings = {}
    for path in sorted(LICHESS.glob("*/*.pgn")):
        version = path.parent.name
        for text in read_text(path).split("\n\n[Event ")[0:]:
            text = text if text.startswith("[Event ") else "[Event " + text
            tags = headers(text)
            if "Result" not in tags:
                continue
            white = tags.get("White") == BOT
            score = {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}.get(tags["Result"])
            if score is None:
                continue
            score = score if white else 1.0 - score
            counts = by_version[version]
            counts["games"] += 1
            counts[{1.0: "won", 0.5: "drawn", 0.0: "lost"}[score]] += 1
            counts["rated"] += "rated" in tags.get("Event", "")
            side = "White" if white else "Black"
            elo, diff = tags.get(side + "Elo"), tags.get(side + "RatingDiff")
            event = tags.get("Event", "")
            speed = next((s for s in ("bullet", "blitz", "rapid", "classical") if s in event), None)
            if "rated" in event and elo and diff and speed:
                moment = tags["UTCDate"] + " " + tags["UTCTime"]
                after = int(elo) + int(diff)
                if speed not in ratings or ratings[speed][0] < moment:
                    ratings[speed] = (moment, after, version)
    lines = ["| Version | Games | Rated | Won | Drawn | Lost | Score |", "|---|---|---|---|---|---|---|"]
    for version, c in sorted(by_version.items()):
        points = c["won"] + c["drawn"] / 2
        share = 100 * points / c["games"] if c["games"] else 0
        lines.append(
            f"| {version} | {c['games']} | {c['rated']} | {c['won']} | {c['drawn']} | {c['lost']} | {share:.0f}% |"
        )
    lines.append("")
    if ratings:
        lines.append("Latest Lichess rating, after the last rated game of each kind:")
        lines.append("")
        for speed, (moment, after, version) in sorted(ratings.items()):
            lines.append(f"- {speed}: {after}, on {moment} UTC, playing {version}")
        lines.append("")
    lines.append("New ratings are provisional on Lichess for their first games, and move by large steps until they settle.")
    return "\n".join(lines)


def rebuild_readme():
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    readme.write_text(before + START + "\n" + summary() + "\n" + END + after, encoding="utf-8", newline="\n")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "calvin-tools" / "lichess-games"
    added = add_games(folder)
    rebuild_readme()
    print(added)


if __name__ == "__main__":
    main()
