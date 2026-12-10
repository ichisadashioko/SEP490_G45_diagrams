"""Figure 1.2.1 - Front-end package diagram (sawp-frontend/src)."""
from common import out
from pkg_helpers import package, dep
from sawpdraw.core import Canvas


def main():
    c = Canvas(1100, 860)
    c.folder(14, 14, 1072, 832, 'sawp-frontend/src', 'gray', size=15, fill='#FCFCFC')
    # row 1
    package(c, 36, 64, 690, 170, 'pages', 'orange', cols=3, subs=[
        ('Auth', 'Login, Forgot/SetPassword, Profile'), ('Dashboard', 'DashboardPage'),
        ('TeacherPortal', 'Attendance, LeaveApproval, ContactBook'),
        ('ParentPortal', 'ChildDashboard, Lunch, Requests, EContactBook'),
        ('OfficeStaffPortal', 'Students · Classes · AccountRequests'),
        ('Admin · System · Shared', 'Users, Config, AuditLogs, Broadcast')], sub_h=50)
    package(c, 752, 64, 312, 170, 'layouts + App', 'purple', cols=1, subs=[
        ('App.tsx · main.tsx', 'routes, RequireAuth, Toaster'),
        ('MainLayout.tsx', 'role menu, header, NotificationBell')], sub_h=50)
    # row 2
    package(c, 36, 300, 690, 170, 'components', 'blue', cols=3, subs=[
        ('attendance', 'roster table, status toggle, summary'),
        ('classes', 'class dialogs, placement, import'),
        ('students', 'student form, Excel import, guardians'),
        ('parent', 'child selector'),
        ('auth', 'password forms'),
        ('common', 'GeometricModal, ConfirmDialog, Bell')], sub_h=50)
    package(c, 752, 300, 150, 170, 'hooks', 'green', note='useAttendanceSheet\nuseUnreadCount\nuseUnsaved-\nChangesWarning')
    package(c, 914, 300, 150, 170, 'contexts', 'green', note='ParentChildContext\n(linked children,\nactive child)')
    # row 3
    package(c, 36, 540, 520, 286, 'services', 'yellow', cols=1, subs=[
        ('contracts', 'IAuthApi · IAttendanceApi · INotificationApi (TypeScript interfaces)'),
        ('implementations', 'auth · student · class · guardian · attendance · leaveRequest · lunch · '
                            'administrativeRequest · contactBook · accountRequest · admin · notification'),
        ('apiClient.ts', 'axios instance · baseURL /api · Bearer token · 401 → /login?expired=1')], sub_h=60)
    package(c, 580, 540, 150, 132, 'types', 'teal', note='auth, student, class, guardian, attendance, lunch, '
                                                        'notification, common (ApiResponse)')
    package(c, 746, 540, 150, 132, 'utils', 'teal', note='apiError.ts (ApiError, unwrap, unwrapData)\ndate.ts')
    package(c, 912, 540, 152, 132, 'constants', 'teal', note='messages.ts (SYSTEM_MESSAGES)\nlunch.ts')
    package(c, 580, 694, 316, 132, 'styles + assets', 'gray', note='tokens.css (design tokens), base.css, '
                                                                   'components.css, App.css, index.css; '
                                                                   'hero.png and icons')
    package(c, 912, 694, 152, 132, 'tooling', 'gray', note='vite.config.ts\n.env.development\n(VITE_API_URL)\noxlint')

    # dependencies
    dep(c, [(380, 234), (380, 300)], dx=28, dy=0)
    dep(c, [(989, 234), (989, 300)], dx=28, dy=0)
    dep(c, [(752, 150), (726, 150)], None)
    dep(c, [(300, 470), (300, 540)], dx=28, dy=0)
    dep(c, [(827, 470), (827, 500), (500, 500), (500, 540)], '«use»', dx=0, dy=-10)
    dep(c, [(1040, 470), (1040, 518), (530, 518), (530, 540)], None)
    dep(c, [(556, 600), (580, 600)], None)
    dep(c, [(746, 606), (730, 606)], None)
    dep(c, [(896, 606), (912, 606)], None)
    c.save(out('fig_1_2_1_frontend_packages.png'))


if __name__ == '__main__':
    main()
