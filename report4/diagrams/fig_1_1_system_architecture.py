"""Figure 1.1 - SAWP system (deployment) architecture."""
from common import out
from sawpdraw.core import Canvas, PALETTE, MUTED

ROLES = ['Parent', 'Teacher', 'Office Staff (Giáo vụ)', 'Lunch Service Staff', 'School Board (Ban Giám hiệu)',
         'System Administrator']


def main():
    c = Canvas(1120, 690)
    # ---------------------------------------------------------------- client tier
    c.container(16, 16, 250, 656, 'Client tier', 'blue', size=14)
    y = 58
    for role in ROLES:
        c.actor(46, y, 30)
        c.text(70, y + 16, role, 12.5, anchor='lm')
        y += 52
    c.box(30, 380, 222, 270, None, None, 'gray', radius=8)
    c.text(141, 398, 'Web browser', 14, True, anchor='mm')
    c.text(141, 416, 'Chrome, Edge, Firefox, mobile browsers', 11, color=MUTED, anchor='mm')
    c.box(44, 434, 194, 202, None, None, 'blue', radius=6)
    c.text(141, 452, 'SAWP single-page app', 13, True, anchor='mm')
    c.text(141, 470, 'React 19 + TypeScript (Vite build)', 11, color=MUTED, anchor='mm')
    for i, (t, s) in enumerate([('Role portals and pages', 'react-router, MainLayout menu'),
                                ('API service layer', 'contracts + axios apiClient'),
                                ('JWT in localStorage', 'Bearer header, 401 → /login')]):
        c.box(56, 488 + i * 48, 170, 40, t, s, 'white', size=11.5, sub_size=10, radius=4, width=1.0)

    # ---------------------------------------------------------------- edge services
    c.box(330, 250, 170, 86, 'Cloudflare', 'DNS + HTTPS (TLS) proxy; tunnel to the team PC in staging',
          'orange', size=14, sub_size=11)
    c.box(330, 380, 170, 84, 'SMTP mail server', 'external e-mail service for system e-mails',
          'red', size=14, sub_size=11)

    # ---------------------------------------------------------------- application host
    c.container(552, 16, 552, 656, 'Application host (production VPS · staging team PC)', 'green', size=14)
    c.box(578, 56, 236, 78, 'Static web server', 'serves the React build (index.html, JS, CSS)', 'blue',
          size=13.5, sub_size=11)
    c.rect(578, 160, 502, 318, fill='#F7FBF6', outline=PALETTE['green'][1], width=1.4, radius=8)
    c.text(592, 180, 'SAWP API – ASP.NET Core 8 Web API (Kestrel)', 14, True, anchor='lm')
    layers = [
        ('Middleware pipeline', 'exception handling · CORS · JWT Bearer authentication · [Authorize(Roles)]',
         'orange'),
        ('Controllers  /api/*', 'Auth, Students, Guardians, Classes, Attendance, LeaveRequests, Lunch, '
                                'Notifications', 'orange'),
        ('Services (business rules)', 'Auth, Student, Importer, Class, Guardian, Attendance, Leave, Lunch, Audit',
         'green'),
        ('Infrastructure', 'UnitOfWork + repositories (EF Core 8) · EmailService (MailKit) · FileStorageService',
         'yellow'),
    ]
    for i, (t, s, col) in enumerate(layers):
        c.box(596, 196 + i * 68, 466, 58, t, s, col, size=13, sub_size=11)
    c.cylinder(600, 520, 170, 110, title='SQL Server', subtitle='SAWP_DB · reachable from the host only', size=13)
    c.folder(822, 522, 186, 102, 'File storage', 'yellow', size=13)
    c.text(915, 580, 'Storage/attachments', 11.5, color=MUTED, anchor='mm')
    c.text(915, 598, '(leave-request files)', 11.5, color=MUTED, anchor='mm')

    # ---------------------------------------------------------------- connections
    ink = '#333333'
    c.arrow([(266, 293), (330, 293)], ink, 1.4, head='filled', tail='filled')
    c.label(298, 279, 'HTTPS', 11.5)
    c.arrow([(415, 250), (415, 95), (578, 95)], ink, 1.4, head='filled')
    c.label(470, 82, 'static files', 11.5)
    c.arrow([(500, 318), (578, 318)], ink, 1.4, head='filled')
    c.label(539, 304, '/api/*', 11.5)
    c.arrow([(685, 478), (685, 520)], ink, 1.4, head='filled', tail='filled')
    c.label(745, 499, 'EF Core (TDS)', 11.5)
    c.arrow([(915, 478), (915, 522)], ink, 1.4, head='filled')
    c.label(960, 499, 'file I/O', 11.5)
    c.arrow([(578, 422), (500, 422)], ink, 1.4, head='filled', dash=(6, 4))
    c.label(539, 408, 'SMTP', 11.5)
    c.save(out('fig_1_1_system_architecture.png'))


if __name__ == '__main__':
    main()
