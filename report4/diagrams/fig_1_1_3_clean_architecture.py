"""Figure 1.1.3 - Clean (onion) architecture of SAWP.Backend and the real project references."""
from common import out
from sawpdraw.core import Canvas, PALETTE, MUTED

INK = '#333333'


def ring(c, cx, cy, r, color):
    fill, stroke = PALETTE[color]
    c.ellipse(cx - r, cy - r, 2 * r, 2 * r, fill=fill, outline=stroke, width=1.6)


def main():
    c = Canvas(1100, 640)
    cx, cy = 320, 320
    ring(c, cx, cy, 300, 'blue')
    ring(c, cx, cy, 212, 'green')
    ring(c, cx, cy, 120, 'yellow')
    # outer ring is shared by API (left) and Infrastructure (right)
    c.polyline([(cx, cy - 300), (cx, cy - 212)], PALETTE['blue'][1], 1.6)
    c.polyline([(cx, cy + 212), (cx, cy + 300)], PALETTE['blue'][1], 1.6)
    c.text(cx, cy - 22, 'Core', 18, True, anchor='mm')
    for i, t in enumerate(['Entities · Enums', 'Interfaces · DTOs', 'Constants · Configuration']):
        c.text(cx, cy + 4 + i * 18, t, 12, color=MUTED, anchor='mm')
    c.text(cx, cy - 166, 'Services', 17, True, anchor='mm')
    c.text(cx, cy - 146, 'business rules / use cases', 12, color=MUTED, anchor='mm')
    c.text(cx, cy + 150, 'I*Service + implementations', 12, color=MUTED, anchor='mm')
    c.text(cx, cy + 168, 'StudentImporter (ClosedXML) · BCrypt', 12, color=MUTED, anchor='mm')
    c.text(cx - 160, cy - 214, 'API', 17, True, anchor='mm')
    c.text(cx - 166, cy - 194, 'presentation', 12, color=MUTED, anchor='mm')
    for i, t in enumerate(['Controllers', 'Middlewares', 'Program.cs', '(DI root)']):
        c.text(cx - 256, cy - 30 + i * 18, t, 11.5, anchor='mm')
    c.text(cx + 160, cy - 214, 'Infrastructure', 17, True, anchor='mm')
    c.text(cx + 166, cy - 194, 'data access, adapters', 12, color=MUTED, anchor='mm')
    for i, t in enumerate(['EF Core', 'DbContext', 'Repositories', 'UnitOfWork', 'Email · Files', 'Clock']):
        c.text(cx + 256, cy - 48 + i * 18, t, 11.5, anchor='mm')

    # legend: actual project references
    x0 = 660
    c.text(x0, 30, 'Project references (*.csproj)', 15, True, anchor='lm')
    rows = [('API', 'Core, Services, Infrastructure', 'blue'),
            ('Services', 'Core, Infrastructure', 'green'),
            ('Infrastructure', 'Core', 'blue'),
            ('Core', 'no project or package references', 'yellow')]
    for i, (proj, refs, col) in enumerate(rows):
        y = 58 + i * 52
        c.box(x0, y, 130, 40, proj, None, col, size=13)
        c.arrow([(x0 + 130, y + 20), (x0 + 170, y + 20)], INK, 1.3, dash=(5, 3), head='open')
        c.text(x0 + 178, y + 20, refs, 12.5, anchor='lm')
    c.text(x0, 292, 'Dependency rule', 15, True, anchor='lm')
    rules = [
        '• Source dependencies point inwards: Core knows no other',
        '  project; Services depend on Core interfaces only for data',
        '  access (IUnitOfWork, I*Repository, ISchoolClock).',
        '• Infrastructure implements the Core interfaces',
        '  (UnitOfWork, repositories, SchoolClock).',
        '• API wires the layers together in Program.cs.',
        '• Deviations: IEmailService and IFileStorageService are',
        '  declared in Infrastructure.ExternalServices (not Core),',
        '  and Services.csproj references Infrastructure although',
        '  no service class uses it.',
    ]
    for i, t in enumerate(rules):
        c.text(x0, 322 + i * 22, t, 12.5, anchor='lm')
    c.save(out('fig_1_1_3_clean_architecture.png'))


if __name__ == '__main__':
    main()
