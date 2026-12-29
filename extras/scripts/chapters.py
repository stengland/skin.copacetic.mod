"""Skip by chapter in audio such as radio shows and audiobooks.

RunScript(special://skin/extras/scripts/chapters.py,next|previous)

Kodi only passes its skip buttons to the player for video. For a single audio file "next" does
nothing and "previous" goes back to the very start, so the skin calls this instead.
"""
import sys

GRACE = 3  # seconds into a chapter after which "previous" goes to its start


def starts(ranges, total):
    """Chapter start times in seconds, from Player.Chapters ("start,end,start,end", in percent)."""
    marks = sorted({round(float(x) * total / 100, 2) for x in ranges.split(",") if x.strip()})
    return [m for m in marks if m < total - 1]


def target(marks, now, direction):
    """Where to go, or None to stay put."""
    if direction == "next":
        return next((m for m in marks if m > now + 0.5), None)
    earlier = [m for m in marks if m < now - GRACE]
    return earlier[-1] if earlier else 0


def main():
    import xbmc

    player = xbmc.Player()
    if not player.isPlaying():
        return
    marks = starts(xbmc.getInfoLabel("Player.Chapters"), player.getTotalTime())
    if len(marks) < 2:
        xbmc.executebuiltin("PlayerControl(%s)" % ("Next" if sys.argv[1] == "next" else "Previous"))
        return
    to = target(marks, player.getTime(), sys.argv[1])
    if to is not None:
        player.seekTime(to)


if __name__ == "__main__":
    main()
