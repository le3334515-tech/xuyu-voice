"""Local motion for a stable, action-led browser demonstration."""

from dataclasses import dataclass
from typing import Sequence
import bisect

from PIL import Image, ImageDraw, ImageFont


Point = tuple[float, float]
Color = str | tuple[int, int, int] | tuple[int, int, int, int]


@dataclass(frozen=True)
class Box:
    left: float
    top: float
    right: float
    bottom: float

    @property
    def width(self) -> float:
        return self.right - self.left

    @property
    def height(self) -> float:
        return self.bottom - self.top

    @property
    def center(self) -> Point:
        return (self.left + self.right) / 2, (self.top + self.bottom) / 2

    def as_pixels(self) -> tuple[int, int, int, int]:
        return tuple(round(v) for v in (self.left, self.top, self.right, self.bottom))


@dataclass(frozen=True)
class Placement:
    """The fixed mapping from an actual screenshot to the video."""

    source_size: tuple[int, int]
    frame: Box

    @property
    def scale(self) -> float:
        return min(self.frame.width / self.source_size[0], self.frame.height / self.source_size[1])

    def point(self, point: Point) -> Point:
        sw, sh = self.source_size
        cx, cy = self.frame.center
        return cx + (point[0] - sw / 2) * self.scale, cy + (point[1] - sh / 2) * self.scale

    def box(self, box: Box) -> Box:
        return Box(*self.point((box.left, box.top)), *self.point((box.right, box.bottom)))

    def composite(self, canvas: Image.Image, screenshot: Image.Image) -> None:
        sw, sh = self.source_size
        scaled = screenshot.resize((round(sw * self.scale), round(sh * self.scale)), Image.Resampling.LANCZOS)
        position = tuple(round(v) for v in self.point((0, 0)))
        canvas.paste(scaled, position)


def smooth(value: float) -> float:
    t = min(1, max(0, value))
    return t * t * (3 - 2 * t)


def cursor_at(seconds: float, waypoints: Sequence[tuple[float, Point]]) -> Point:
    """Ease individual pointer trips. Each stop remains at an exact control center."""
    index = bisect.bisect_right([time for time, _ in waypoints], seconds) - 1
    if index < 0:
        return waypoints[0][1]
    if index == len(waypoints) - 1:
        return waypoints[-1][1]
    t0, a = waypoints[index]
    t1, b = waypoints[index + 1]
    amount = smooth((seconds - t0) / (t1 - t0))
    return tuple(x + (y - x) * amount for x, y in zip(a, b))


def draw_cursor(layer: Image.Image, location: Point, scale: float = 1.) -> None:
    """Draw a readable software pointer, anchored at its tip."""
    shape = ((0, 0), (5, 27), (11, 20), (17, 29), (21, 26), (15, 17), (24, 16))
    x, y = location
    points = [(round(x + dx * scale), round(y + dy * scale)) for dx, dy in shape]
    d = ImageDraw.Draw(layer)
    d.polygon(points, fill="#fffffb")
    d.line(points + [points[0]], fill="#332015", width=max(1, round(2 * scale)), joint="curve")


def draw_click(layer: Image.Image, location: Point, age: float, hue=(176, 61, 43)) -> None:
    """One short tap acknowledgement. The underlying control never moves."""
    duration = .32
    if not 0 <= age < duration:
        return
    done = age / duration
    radius = 7 + 20 * smooth(done)
    opacity = round(245 * (1 - done) ** 1.6)
    x, y = location
    ImageDraw.Draw(layer).ellipse(
        (round(x-radius), round(y-radius), round(x+radius), round(y+radius)),
        outline=(*hue, opacity), width=3,
    )


def typing_marks(text: str, start: float = 0, interval: float = .075) -> tuple[float, ...]:
    """Pause on clause breaks and move faster through spaces."""
    timeline = []
    when = start
    for char in text:
        timeline.append(when)
        if char in "，、。？！,;.!?":
            when += interval * 3.4
        elif char.isspace():
            when += interval * .55
        else:
            when += interval
    return tuple(timeline)


def draw_typed_input(
    layer: Image.Image, bounds: Box, label: str, marks: Sequence[float], seconds: float,
    font: ImageFont.FreeTypeFont, *, baseline: float, ink: Color, field: Color,
    caret: Color, shows_caret: bool = True,
) -> None:
    """Replace only a known text rectangle inside a filmed text field."""
    d = ImageDraw.Draw(layer)
    d.rectangle(bounds.as_pixels(), fill=field)
    typed = label[:bisect.bisect_right(marks, seconds)]
    start = bounds.left + 2
    if font.getlength(typed) > bounds.right - start - 4:
        raise ValueError("Typed line is wider than its reserved field.")
    d.text((round(start), round(baseline)), typed, fill=ink, font=font, anchor="ls")
    typing_now = bool(marks) and marks[0] <= seconds <= marks[-1] + .18
    if shows_caret and (typing_now or int(seconds * 2) % 2 == 0):
        x = round(start + font.getlength(typed) + 2)
        d.line((x, round(baseline - font.size*.78), x, round(baseline + 4)), fill=caret, width=2)


def draw_voice_bars(
    layer: Image.Image, bounds: Box, levels: Sequence[float], *, fill: Color, baseline: Color,
) -> None:
    """Draw microphone activity inside an unchanged bounding box."""
    d = ImageDraw.Draw(layer)
    y = round(bounds.center[1])
    d.line((round(bounds.left), y, round(bounds.right), y), width=1, fill=baseline)
    if not levels:
        return
    step = bounds.width / len(levels)
    thickness = max(2, round(step * .34))
    for i, level in enumerate(levels):
        center = round(bounds.left + step * (i + .5))
        rise = 2 + min(1, max(0, level)) * (bounds.height / 2 - 3)
        d.rounded_rectangle(
            (center - thickness // 2, round(y-rise), center + thickness // 2, round(y+rise)),
            radius=2, fill=fill,
        )


@dataclass(frozen=True)
class TimedWord:
    value: str
    start: float
    end: float


def word_positions(
    words: Sequence[TimedWord], bounds: Box, font: ImageFont.FreeTypeFont,
) -> tuple[tuple[TimedWord, Point], ...]:
    """Pre-layout the full destination text so highlighted words do not reflow."""
    x, y = bounds.left, bounds.top + font.size
    positions = []
    for word in words:
        width = font.getlength(word.value)
        if x > bounds.left and x + width > bounds.right:
            x = bounds.left
            y += round(font.size * 1.25)
        if y > bounds.bottom or width > bounds.width:
            raise ValueError("Reserve enough room for the entire reply before animating it.")
        positions.append((word, (round(x), round(y))))
        x += width
    return tuple(positions)


def draw_word_reveal(
    layer: Image.Image, positions: Sequence[tuple[TimedWord, Point]],
    seconds: float, font: ImageFont.FreeTypeFont, ink: Color, accent: Color,
    *, hide_pending: bool,
) -> None:
    """Reveal a transcript or color the current spoken word in place."""
    d = ImageDraw.Draw(layer)
    for word, baseline in positions:
        if hide_pending and seconds < word.start:
            continue
        color = accent if word.start <= seconds < word.end else ink
        d.text(baseline, word.value, font=font, fill=color, anchor="ls")


def crossfade_alpha(seconds: float, a: float, b: float) -> int:
    """For a local inset or single label only. Never blend entire video frames."""
    return round(255 * smooth((seconds - a) / max(.01, b - a)))
