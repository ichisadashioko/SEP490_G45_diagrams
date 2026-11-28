"""Figure 1.1.2 - Back-end architecture: request pipeline and runtime layers (SAWP.Backend)."""
from common import out
from sawpdraw.core import Canvas, MUTED

INK = '#333333'


def step(c, y, title, sub, color, x=150, w=480, h=60):
    c.box(x, y, w, h, title, sub, color, size=13.5, sub_size=11)
    return y + h


def main():
    c = Canvas(1110, 1040)
    # client
    c.box(150, 16, 480, 52, 'Client: React SPA or Swagger UI', 'HTTPS request · JSON body · Authorization: Bearer <JWT>',
          'blue', size=13.5, sub_size=11)
    c.arrow([(390, 68), (390, 96)], INK, 1.5)

    c.container(120, 96, 540, 540, 'API project – HTTP pipeline (Program.cs)', 'orange', size=14)
    y = 136
    steps = [
        ('ExceptionHandlingMiddleware', 'catches unhandled exceptions → HTTP 500 with ApiResponse MSG50', 'red'),
        ('Swagger / Swagger UI · HTTPS redirection · CORS', '/swagger with Bearer scheme · redirect outside Development · '
                                                          'policy "AllowAll"', 'gray'),
        ('UseAuthentication – JWT Bearer', 'HS256 signing key, issuer SAWP.Backend, audience SAWP.Client, '
                                           'lifetime, ClockSkew = 0', 'orange'),
        ('UseAuthorization', '[Authorize], [Authorize(Roles = "Teacher,OfficeStaff,…")], [AllowAnonymous]', 'orange'),
        ('Controllers (MapControllers)', 'route api/[controller] · read user id and roles from the claims · '
                                         'BaseApiController.ToActionResult', 'orange'),
    ]
    for i, (t, s, col) in enumerate(steps):
        y = step(c, y, t, s, col)
        if i < len(steps) - 1:
            c.arrow([(390, y), (390, y + 22)], INK, 1.4)
            y += 22

    # services and data access
    c.arrow([(390, 636), (390, 664)], INK, 1.5)
    c.label(452, 650, 'interface call', 11, bg=None)
    c.container(120, 664, 540, 206, 'Services project – business rules', 'green', size=14)
    c.box(150, 702, 230, 150, 'Service interfaces', 'IAuthService · IStudentService · IStudentImporter · IClassService · '
                                                    'IGuardianService · IAttendanceService · ILeaveRequestService · '
                                                    'ILunchService · IAuditService', 'green', size=13, sub_size=10.5)
    c.box(400, 702, 230, 150, 'Implementations', 'validate input and data scope, apply business rules (BR-xx), '
                                                 'write audit entries, create in-system notifications, return '
                                                 'ApiResponse<T> with SRS message codes', 'green', size=13,
          sub_size=10.5)
    c.arrow([(400, 777), (380, 777)], INK, 1.3, head='hollow', dash=(5, 3))

    c.arrow([(390, 870), (390, 898)], INK, 1.5)
    c.container(120, 898, 540, 126, 'Infrastructure project – data access', 'yellow', size=14)
    c.box(150, 934, 230, 74, 'UnitOfWork', 'repositories · BeginTransaction / Commit / Rollback · SaveChangesAsync',
          'yellow', size=13, sub_size=10.5)
    c.box(400, 934, 230, 74, 'ApplicationDbContext', 'EF Core 8 · Fluent API configurations · 22 DbSets',
          'yellow', size=13, sub_size=10.5)
    c.arrow([(380, 971), (400, 971)], INK, 1.3)

    # right column: external resources and cross-cutting
    c.cylinder(760, 908, 180, 116, title='SQL Server', subtitle='SAWP_DB', size=13)
    c.arrow([(630, 990), (760, 990)], INK, 1.5, head='filled', tail='filled')
    c.label(695, 976, 'SQL', 11)

    c.container(700, 96, 394, 540, 'Cross-cutting services (DI)', 'purple', size=14)
    cross = [
        ('ISchoolClock → SchoolClock', 'singleton · school time zone "SE Asia Standard Time" (UTC+7) · '
                                      'Now / Today (BR-53)', 'purple'),
        ('IOptions<SchoolOptions>', 'School:TimeZoneId · School:LunchCutoffTime = 08:30', 'purple'),
        ('IAuditService → AuditService', 'append-only AuditLogs entries (BR-11, BR-45)', 'purple'),
        ('SystemMessages (Core.Constants)', 'MSG01–MSG50 with the exact Vietnamese SRS texts', 'purple'),
        ('IEmailService → EmailService', 'MailKit message builder; SMTP delivery not yet enabled', 'teal'),
        ('IFileStorageService', 'local folder Storage/ (attachments); transient', 'teal'),
    ]
    for i, (t, s, col) in enumerate(cross):
        c.box(718, 134 + i * 82, 358, 70, t, s, col, size=13, sub_size=10.5)
    c.arrow([(660, 777), (680, 777), (680, 380), (700, 380)], INK, 1.3, dash=(5, 3))
    c.label(682, 590, 'uses', 11)
    c.folder(960, 666, 134, 96, 'Storage/', 'yellow', size=12.5)
    c.text(1027, 728, 'uploaded files', 11, color=MUTED, anchor='mm')
    c.arrow([(1027, 614), (1027, 666)], INK, 1.3)
    c.save(out('fig_1_1_2_backend_architecture.png'))


if __name__ == '__main__':
    main()
