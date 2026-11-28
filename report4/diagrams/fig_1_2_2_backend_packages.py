"""Figure 1.2.2 - Back-end package diagram (SAWP.Backend solution)."""
from common import out
from pkg_helpers import package, dep
from sawpdraw.core import Canvas


def main():
    c = Canvas(1100, 790)
    c.folder(14, 14, 1072, 762, 'SAWP.Backend (SAWP.sln, .NET 8)', 'gray', size=15, fill='#FCFCFC')
    package(c, 60, 64, 1004, 142, 'API  (ASP.NET Core Web API)', 'orange', cols=4, subs=[
        ('Controllers', '8 controllers + 3 empty placeholders'),
        ('Middlewares', 'ExceptionHandlingMiddleware (+2 unused)'),
        ('Extensions', 'ClaimsPrincipalExtensions'),
        ('Program.cs', 'DI composition root, pipeline'),
    ], sub_h=56, note='appsettings.json: ConnectionStrings, Jwt (Issuer, Audience, ExpiresHours), School '
                      '(TimeZoneId, LunchCutoffTime) · Swagger UI at /swagger')
    package(c, 60, 290, 420, 180, 'Services', 'green', cols=1, subs=[
        ('Interfaces', 'IAuthService, IStudentService, IClassService, … (11)'),
        ('Implementations', 'business rules · ClosedXML import · BCrypt hashing'),
    ], sub_h=56)
    package(c, 560, 290, 504, 180, 'Infrastructure', 'yellow', cols=2, subs=[
        ('Data', 'ApplicationDbContext · Configurations'),
        ('Data/Migrations', 'migrations · DbInitializer seed'),
        ('Repositories', 'Repository<T> · UnitOfWork · 7 repos'),
        ('ExternalServices · Common', 'Email, FileStorage · SchoolClock'),
    ], sub_h=56)
    package(c, 60, 560, 1004, 196, 'Core  (no dependencies)', 'blue', cols=3, subs=[
        ('Entities', '22 entity classes (EF Core POCOs)'),
        ('Enums', 'UserRoles, AttendanceStatus, RequestStatus, …'),
        ('DTOs', 'request/response DTOs per feature · ApiResponse<T>'),
        ('Interfaces', 'IRepository<T>, IUnitOfWork, I*Repository, ISchoolClock'),
        ('Constants', 'SystemMessages, NotificationTemplates, RequestTypes'),
        ('Configuration', 'SchoolOptions (time zone, lunch cutoff)'),
    ], sub_h=56)

    dep(c, [(270, 206), (270, 290)], dx=30, dy=0)
    dep(c, [(812, 206), (812, 290)], dx=30, dy=0)
    dep(c, [(270, 470), (270, 560)], dx=30, dy=0)
    dep(c, [(812, 470), (812, 560)], dx=30, dy=0)
    dep(c, [(480, 380), (560, 380)], '«reference»', dy=-12)
    dep(c, [(60, 135), (36, 135), (36, 660), (60, 660)], None)
    c.label(36, 400, '«use»', 10.5, color='#555555', italic=True)
    c.save(out('fig_1_2_2_backend_packages.png'))


if __name__ == '__main__':
    main()
