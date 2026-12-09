"""Low-fidelity wireframes for the SRS screen layouts (section 2, "a. Screen Layouts" of each use case).

A wireframe shows what a screen holds (fields, buttons, tables, panels), not how the app looks: plain black and white
boxes as in the Diagram rules (README.md), no colours, no icons, no real styling. The layout follows the app: a left
menu grouped by portal (the active group open, the user card, Profile and Sign out at the bottom), a top bar with the
notifications button and the greeting, and the page body. Each screen is described as data in wireframe_screens.py;
this module lays it out and writes a .drawio file with srsdraw, which build.py exports to PNG.

    Screen(title, route, body, menu=Menu(groups, user, role), active="Hồ sơ học sinh")   a page of a portal
    Screen(title, route, body)                                                          a sign-in style page

The body is a list of blocks, drawn from top to bottom. Each block has a draw(diagram, x, y, width) method that draws
it with its top-left corner at (x, y) and returns the height it used:

    PageHeader("Quản trị Giáo vụ · /students", "Hồ sơ học sinh", "one line", buttons=[...])   the top of a page
    Heading("Danh sách học sinh", buttons=[Button("+ Thêm", primary=True)])
    Fields([Field("Lớp học", "Lớp 3A", kind="select"), Field("Ngày", "08/12/2026")], button=Button("Lọc"))
    Stats([("Sĩ số", "34"), ("Có mặt", "32")])
    Table(["Mã HS", "Họ tên"], [["HS001", "Nguyễn Văn An"]])
    Panel("Tiêu đề", ["dòng 1", "dòng 2"], buttons=[...])
    Tabs(["Hồ sơ", "Lịch sử"], active=0)
    Buttons([Button("Lưu", primary=True), Button("Hủy")])
    Text("Ghi chú ...")
    Notice("Quy định ...")                              an information box (dashed)
    Link("Quên mật khẩu?", align="right")              an underlined text link
    Placeholder("Logo")                                 a dashed box standing for an image
    Columns([[block, block], [block]], widths=[2, 1])   blocks side by side
    Card([block, ...], width=400)                        a centred box (e.g. the sign-in form)
    Dialog("Xác nhận", [block, ...], width=520)          a pop-up drawn in place, with its own title bar

A primary button is shown with a thick border and bold text (no fill).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from srsdraw import Diagram

WIDTH = 1040                 # page width (px)
HEIGHT = 620                 # page height (px); a long body makes the page taller
TITLE_BAR = 40               # height of the title bar at the top of the page
MENU_WIDTH = 186             # width of the left menu
PAD = 22                     # space around the body
GAP = 14                     # vertical space between blocks
ROW = 30                     # height of one table row, input field or button
FONT = 12                    # normal text size

# Shape styles. Every style ends up after srsdraw's INK + TEXT (no fill, default stroke and font colours).
BOX = "rounded=0;"
ROUND = "rounded=1;arcSize=12;absoluteArcSize=1;"
LABEL = "text;strokeColor=none;align=left;verticalAlign=middle;spacingLeft=0;"
LABEL_RIGHT = "text;strokeColor=none;align=right;verticalAlign=middle;"
LABEL_CENTRE = "text;strokeColor=none;align=center;verticalAlign=middle;"
INPUT = ROUND + "align=left;verticalAlign=middle;spacingLeft=10;"
LINE = "line;strokeWidth=1;"


def text_width(text: str, size: int = FONT) -> float:
    """A rough width of a text in pixels, enough to size buttons and table columns."""
    return len(text) * size * 0.56


# --- small parts --------------------------------------------------------------------------------------------------
@dataclass
class Button:
    label: str
    primary: bool = False

    def width(self) -> float:
        return max(70.0, text_width(self.label) + 30)

    def draw(self, d: Diagram, x: float, y: float) -> float:
        if self.primary:
            style = ROUND + "strokeWidth=2;fontStyle=1;"
        else:
            style = ROUND
        d.vertex(x, y, self.width(), ROW, self.label, style, centre=False)
        return self.width()


def draw_buttons(d: Diagram, buttons: list[Button], x_right: float, y: float) -> None:
    """Draw buttons right-aligned so that the last one ends at x_right."""
    total = sum(b.width() for b in buttons) + 10 * (len(buttons) - 1)
    x = x_right - total
    for button in buttons:
        x += button.draw(d, x, y) + 10


@dataclass
class Field:
    label: str
    value: str = ""
    kind: str = "input"          # input, select, textarea, checkbox, readonly
    span: float = 1              # relative width in a row of fields
    required: bool = False

    def label_height(self) -> float:
        """Space for the label above the box; a field without a label (the placeholder says it all) has none."""
        if self.label:
            return 18
        return 0

    def height(self) -> float:
        if self.kind == "textarea":
            return self.label_height() + 64
        if self.kind == "checkbox":
            return ROW
        return self.label_height() + ROW

    def draw(self, d: Diagram, x: float, y: float, w: float) -> None:
        if self.kind == "checkbox":
            d.vertex(x, y + 8, 14, 14, "", BOX, centre=False)
            d.vertex(x + 22, y, w - 22, ROW, self.label, LABEL, centre=False)
            return
        if self.label:
            label = self.label + (" *" if self.required else "")
            d.vertex(x, y, w, 16, label, LABEL + "fontSize=11;", centre=False)
        box_y = y + self.label_height()
        if self.kind == "textarea":
            d.vertex(x, box_y, w, 64, self.value, INPUT + "verticalAlign=top;spacingTop=6;", centre=False)
        elif self.kind == "select":
            d.vertex(x, box_y, w, ROW, self.value + "  ▾", INPUT, centre=False)
        elif self.kind == "readonly":
            d.vertex(x, box_y, w, ROW, self.value, LABEL + "spacingLeft=2;", centre=False)
        else:
            d.vertex(x, box_y, w, ROW, self.value, INPUT, centre=False)


# --- blocks -------------------------------------------------------------------------------------------------------
class Block:
    def draw(self, d: Diagram, x: float, y: float, w: float) -> float:
        raise NotImplementedError


@dataclass
class Heading(Block):
    text: str
    buttons: list[Button] = field(default_factory=list)
    size: int = 16

    def draw(self, d, x, y, w):
        d.vertex(x, y, w * 0.6, ROW, self.text, LABEL + f"fontStyle=1;fontSize={self.size};", centre=False)
        if self.buttons:
            draw_buttons(d, self.buttons, x + w, y)
        return ROW


@dataclass
class Text(Block):
    text: str
    bold: bool = False
    lines: int = 1

    def draw(self, d, x, y, w):
        style = LABEL + ("fontStyle=1;" if self.bold else "")
        height = 18 * self.lines + 4
        d.vertex(x, y, w, height, self.text, style, centre=False)
        return height


@dataclass
class Link(Block):
    """A text link (underlined), left or right aligned."""
    text: str
    align: str = "left"

    def draw(self, d, x, y, w):
        style = (LABEL_RIGHT if self.align == "right" else LABEL) + "fontStyle=4;"
        d.vertex(x, y, w, 20, self.text, style, centre=False)
        return 20


@dataclass
class Placeholder(Block):
    """A box that stands for an image or a logo."""
    text: str
    height: float = 44

    def draw(self, d, x, y, w):
        d.vertex(x, y, w, self.height, self.text, BOX + "dashed=1;fontStyle=1;", centre=False)
        return self.height


@dataclass
class Fields(Block):
    fields: list[Field]
    button: Button | None = None

    def draw(self, d, x, y, w):
        button_space = (self.button.width() + 14) if self.button else 0
        usable = w - button_space - 14 * (len(self.fields) - 1)
        total_span = sum(f.span for f in self.fields)
        height = max(f.height() for f in self.fields)
        cursor = x
        for f in self.fields:
            fw = usable * f.span / total_span
            # fields of one row share their bottom line, so a field without a label lines up with the others
            f.draw(d, cursor, y + height - f.height(), fw)
            cursor += fw + 14
        if self.button:
            self.button.draw(d, x + w - self.button.width(), y + height - ROW)
        return height


@dataclass
class Stats(Block):
    items: list[tuple[str, str]]

    def draw(self, d, x, y, w):
        count = len(self.items)
        cw = (w - 12 * (count - 1)) / count
        for i, (label, value) in enumerate(self.items):
            cx = x + i * (cw + 12)
            d.vertex(cx, y, cw, 58, "", ROUND, centre=False)
            d.vertex(cx + 12, y + 6, cw - 20, 18, label, LABEL + "fontSize=11;", centre=False)
            d.vertex(cx + 12, y + 26, cw - 20, 24, value, LABEL + "fontStyle=1;fontSize=15;", centre=False)
        return 58


@dataclass
class Table(Block):
    headers: list[str]
    rows: list[list[str]]
    widths: list[float] | None = None

    def column_widths(self, w: float) -> list[float]:
        if self.widths:
            weights = self.widths
        else:
            weights = []
            for i, header in enumerate(self.headers):
                longest = len(header)
                for row in self.rows:
                    longest = max(longest, len(row[i]) if i < len(row) else 0)
                weights.append(max(4, longest))
        total = sum(weights)
        return [w * weight / total for weight in weights]

    def draw(self, d, x, y, w):
        widths = self.column_widths(w)
        all_rows = [self.headers] + self.rows
        d.vertex(x, y, w, ROW * len(all_rows), "", BOX, centre=False)
        for r, row in enumerate(all_rows):
            ry = y + r * ROW
            if r > 0:
                d.vertex(x, ry, w, 1, "", LINE, centre=False)
            cx = x
            for c, cell in enumerate(row):
                style = LABEL + "spacingLeft=8;" + ("fontStyle=1;" if r == 0 else "")
                d.vertex(cx, ry, widths[c], ROW, cell, style, centre=False)
                cx += widths[c]
        # vertical lines between columns
        cx = x
        for cw in widths[:-1]:
            cx += cw
            d.vertex(cx, y, 1, ROW * len(all_rows), "", "line;direction=south;strokeWidth=1;", centre=False)
        return ROW * len(all_rows)


@dataclass
class Panel(Block):
    title: str
    lines: list[str] = field(default_factory=list)
    buttons: list[Button] = field(default_factory=list)
    blocks: list[Block] = field(default_factory=list)

    def draw(self, d, x, y, w):
        inner = y + 12
        buttons_width = sum(b.width() for b in self.buttons) + 10 * max(0, len(self.buttons) - 1)
        title_width = text_width(self.title, 13) * 1.1
        buttons_fit_beside_title = title_width + buttons_width + 48 <= w
        if buttons_fit_beside_title:
            d.vertex(x + 16, inner, w - 32 - buttons_width, 24, self.title, LABEL + "fontStyle=1;fontSize=13;",
                     centre=False)
            if self.buttons:
                draw_buttons(d, self.buttons, x + w - 16, inner)
            inner += 34
        else:
            # Not enough room: the buttons go on their own row under the title.
            d.vertex(x + 16, inner, w - 32, 24, self.title, LABEL + "fontStyle=1;fontSize=13;", centre=False)
            inner += 34
            cursor = x + 16
            for button in self.buttons:
                cursor += button.draw(d, cursor, inner) + 10
            inner += ROW + 10
        for line in self.lines:
            d.vertex(x + 16, inner, w - 32, 20, line, LABEL, centre=False)
            inner += 24
        for block in self.blocks:
            inner += block.draw(d, x + 16, inner, w - 32) + 10
        height = inner - y + 6
        d.vertex(x, y, w, height, "", ROUND + "strokeWidth=1.5;", centre=False)
        return height


@dataclass
class Tabs(Block):
    names: list[str]
    active: int = 0

    def draw(self, d, x, y, w):
        cursor = x
        for i, name in enumerate(self.names):
            tw = text_width(name) + 30
            style = BOX + ("fontStyle=1;strokeWidth=2;" if i == self.active else "")
            d.vertex(cursor, y, tw, ROW, name, style, centre=False)
            cursor += tw
        d.vertex(x, y + ROW, w, 1, "", LINE, centre=False)
        return ROW + 2


@dataclass
class Buttons(Block):
    buttons: list[Button]
    align: str = "left"

    def draw(self, d, x, y, w):
        if self.align == "right":
            draw_buttons(d, self.buttons, x + w, y)
            return ROW
        # Left aligned: a button that would run past the right edge starts a new row.
        cursor = x
        row_y = y
        for button in self.buttons:
            if cursor > x and cursor + button.width() > x + w:
                cursor = x
                row_y += ROW + 8
            cursor += button.draw(d, cursor, row_y) + 10
        return row_y - y + ROW


@dataclass
class Columns(Block):
    columns: list[list[Block]]
    widths: list[float] | None = None

    def draw(self, d, x, y, w):
        weights = self.widths or [1] * len(self.columns)
        usable = w - 16 * (len(self.columns) - 1)
        cursor = x
        tallest = 0.0
        for blocks, weight in zip(self.columns, weights):
            cw = usable * weight / sum(weights)
            cy = y
            for block in blocks:
                cy += block.draw(d, cursor, cy, cw) + GAP
            tallest = max(tallest, cy - y - GAP)
            cursor += cw + 16
        return tallest


@dataclass
class Card(Block):
    blocks: list[Block]
    width: float = 400

    def draw(self, d, x, y, w):
        cx = x + (w - self.width) / 2
        cy = y + 20
        for block in self.blocks:
            cy += block.draw(d, cx + 26, cy, self.width - 52) + GAP
        height = cy - y + 6
        d.vertex(cx, y, self.width, height, "", ROUND, centre=False)
        return height


@dataclass
class Dialog(Block):
    title: str
    blocks: list[Block]
    width: float = 520

    def draw(self, d, x, y, w):
        cx = x + (w - self.width) / 2
        d.vertex(cx + 16, y + 6, self.width - 60, 28, self.title, LABEL + "fontStyle=1;fontSize=13;", centre=False)
        d.vertex(cx + self.width - 34, y + 6, 20, 28, "×", LABEL_CENTRE + "fontSize=16;", centre=False)
        d.vertex(cx, y + 40, self.width, 1, "", LINE, centre=False)
        cy = y + 52
        for block in self.blocks:
            cy += block.draw(d, cx + 16, cy, self.width - 32) + GAP
        height = cy - y
        d.vertex(cx, y, self.width, height, "", BOX + "strokeWidth=2;", centre=False)
        return height


# --- page header and notes -----------------------------------------------------------------------------------------
@dataclass
class PageHeader(Block):
    """The top of a page in the app: a small section label, the page title, one line of explanation, buttons."""
    tag: str
    title: str
    subtitle: str = ""
    buttons: list[Button] = field(default_factory=list)

    def draw(self, d, x, y, w):
        d.vertex(x, y, w * 0.6, 18, self.tag, LABEL + "fontSize=11;fontStyle=2;", centre=False)
        d.vertex(x, y + 18, w * 0.62, 30, self.title, LABEL + "fontStyle=1;fontSize=18;", centre=False)
        height = 50
        if self.subtitle:
            d.vertex(x, y + 48, w * 0.62, 34, self.subtitle, LABEL + "fontSize=11;verticalAlign=top;", centre=False)
            height = 84
        if self.buttons:
            draw_buttons(d, self.buttons, x + w, y + 20)
        return height


@dataclass
class Notice(Block):
    """An information box (dashed border), e.g. a rule shown on the page."""
    text: str
    lines: int = 1

    def draw(self, d, x, y, w):
        height = 20 * self.lines + 14
        d.vertex(x, y, w, height, self.text, BOX + "dashed=1;align=left;spacingLeft=12;fontSize=11;", centre=False)
        return height


# --- the page -----------------------------------------------------------------------------------------------------
HEADER = 46                  # height of the app's top bar
MENU_TITLE = "CHỨC NĂNG HỆ THỐNG"


@dataclass
class Menu:
    """The left menu of a portal: 'Tổng quan', then groups of links. Only the active group shows its links."""
    groups: list[tuple[str, list[str]]]
    user: str                # name shown in the user card at the bottom
    role: str                # role shown under the name


@dataclass
class Screen:
    """One page of the app. With a menu: the app shell (left menu, top bar); without: a sign-in style page."""
    title: str               # screen name (used for the file and the figure, not drawn)
    route: str               # shown next to the section label of the page header
    body: list[Block]
    menu: Menu | None = None
    active: str = ""         # the active menu link

    def draw(self) -> Diagram:
        d = Diagram(self.title)
        if self.menu is None:
            body_x = PAD
            y = PAD
        else:
            body_x = MENU_WIDTH + PAD
            self.draw_top_bar(d)
            y = HEADER + 18
        body_w = WIDTH - body_x - PAD
        for block in self.body:
            y += block.draw(d, body_x, y, body_w) + GAP
        height = max(HEIGHT, y + PAD)
        if self.menu is not None:
            self.draw_menu(d, height)
        d.cells.insert(0, "")
        frame = Diagram()
        frame.vertex(0, 0, WIDTH, height, "", BOX, centre=False)
        d.cells[0] = frame.cells[0].replace('id="c2"', 'id="frame"')
        return d

    def draw_top_bar(self, d: Diagram) -> None:
        d.vertex(MENU_WIDTH + 16, 0, 360, HEADER, "Hệ thống Quản trị & Bán trú Tiểu học",
                 LABEL + "fontSize=11;", centre=False)
        d.vertex(WIDTH - 470, 8, 100, 30, "[ Thông báo ]", ROUND + "fontSize=11;", centre=False)
        d.vertex(WIDTH - 360, 0, 344, HEADER, "Xin chào, " + self.menu.user, LABEL_RIGHT + "fontSize=11;",
                 centre=False)
        d.vertex(MENU_WIDTH, HEADER, WIDTH - MENU_WIDTH, 1, "", LINE, centre=False)

    def draw_menu(self, d: Diagram, height: float) -> None:
        d.vertex(MENU_WIDTH, 0, 1, height, "", "line;direction=south;strokeWidth=1;", centre=False)
        d.vertex(16, 8, MENU_WIDTH - 32, 30, "SAWP  Primary School", LABEL + "fontStyle=1;fontSize=14;",
                 centre=False)
        y = 54.0
        d.vertex(16, y, MENU_WIDTH - 32, 16, MENU_TITLE, LABEL + "fontSize=9;", centre=False)
        y += 22
        y = self.menu_link(d, "Tổng quan", 12, y)
        for group, links in self.menu.groups:
            is_open = self.active in links
            d.vertex(12, y, MENU_WIDTH - 24, 28, group + ("  ▾" if is_open else "  ›"),
                     LABEL + "spacingLeft=10;fontStyle=1;", centre=False)
            y += 30
            if is_open:
                for link in links:
                    y = self.menu_link(d, link, 24, y)
        bottom = height - 118
        d.vertex(12, bottom, MENU_WIDTH - 24, 44, self.menu.user + "<br>" + self.menu.role,
                 ROUND + "align=left;spacingLeft=10;fontSize=11;", centre=False)
        d.vertex(12, bottom + 52, MENU_WIDTH - 24, 26, "Hồ sơ cá nhân", ROUND + "fontSize=11;", centre=False)
        d.vertex(12, bottom + 84, MENU_WIDTH - 24, 26, "Đăng xuất", ROUND + "fontSize=11;", centre=False)

    def menu_link(self, d: Diagram, link: str, indent: float, y: float) -> float:
        if link == self.active:
            d.vertex(indent, y, MENU_WIDTH - indent - 12, 26, link,
                     INPUT + "fontStyle=1;strokeWidth=1.5;fontSize=11;spacingLeft=8;", centre=False)
        else:
            d.vertex(indent, y, MENU_WIDTH - indent - 12, 26, link, LABEL + "spacingLeft=8;fontSize=11;",
                     centre=False)
        return y + 28

    def save(self, path: Path) -> Path:
        return self.draw().save(path)
