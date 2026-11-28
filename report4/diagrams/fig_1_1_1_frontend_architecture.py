"""Figure 1.1.1 - Front-end architecture (sawp-frontend, React SPA)."""
from common import out
from sawpdraw.core import Canvas, MUTED

INK = '#333333'


def main():
    W = 1100
    c = Canvas(W, 1010)
    cx = W / 2
    c.actor(cx, 14, 36)
    c.text(cx + 30, 34, 'User (browser)', 13, True, anchor='lm')
    c.arrow([(cx, 56), (cx, 80)], INK, 1.4)

    c.container(16, 82, W - 32, 846, 'sawp-frontend (React 19 + TypeScript, Vite)', 'blue', size=14)
    # entry and routing
    c.box(300, 118, 500, 56, 'main.tsx → App.tsx', 'BrowserRouter · <Toaster> (react-hot-toast) · StrictMode',
          'blue', size=13.5, sub_size=11)
    c.arrow([(cx, 174), (cx, 196)], INK, 1.4)
    c.box(240, 196, 620, 62, 'Routing (react-router 7, App.tsx)',
          '/login is public · RequireAuth checks the JWT in localStorage · unknown paths → /dashboard',
          'blue', size=13.5, sub_size=11)
    c.arrow([(cx, 258), (cx, 280)], INK, 1.4)
    c.box(240, 280, 620, 62, 'MainLayout (layouts/)',
          'role-filtered menu · header with NotificationBell · ParentChildProvider for parents · <Outlet/>',
          'purple', size=13.5, sub_size=11)

    # portals
    c.container(32, 366, W - 64, 150, 'Pages (pages/) – one folder per role portal', 'gray', size=13)
    portals = [
        ('Auth', 'LoginPage', 'red'),
        ('Dashboard', 'DashboardPage', 'gray'),
        ('TeacherPortal', 'Attendance, LeaveApproval, HomeroomRoster', 'green'),
        ('ParentPortal', 'ChildDashboard, ChildAttendance, LeaveRequest', 'yellow'),
        ('OfficeStaffPortal', 'Students, Classes, LinkRequests', 'orange'),
        ('ServiceStaffPortal', 'MealHeadcount', 'teal'),
    ]
    bw, gap, x = 160, 8, 48
    for name, sub, col in portals:
        c.box(x, 404, bw, 96, name, sub, col, size=12.5, sub_size=10.5)
        x += bw + gap
    c.arrow([(cx, 342), (cx, 366)], INK, 1.4)
    c.label(cx + 60, 354, 'renders route', 11, bg=None)

    # shared UI
    c.container(32, 540, W - 64, 128, 'Shared UI building blocks', 'gray', size=13)
    shared = [
        ('components/', 'attendance · classes · students · parent · auth · common (modals, dialogs, NotificationBell)',
         'white', 400),
        ('hooks/', 'useAttendanceSheet · useUnreadCount (60 s polling) · useUnsavedChangesWarning', 'white', 316),
        ('contexts/', 'ParentChildContext: linked children, active child', 'white', 256),
    ]
    x = 48
    for name, sub, col, w in shared:
        c.box(x, 576, w, 78, name, sub, col, size=13, sub_size=10.5, width=1.1)
        x += w + 10
    c.arrow([(cx, 516), (cx, 540)], INK, 1.4)

    # services
    c.container(32, 692, 700, 138, 'API access layer (services/)', 'green', size=13)
    c.box(48, 728, 200, 88, 'contracts/', 'IAuthApi · IAttendanceApi · INotificationApi (TypeScript interfaces)',
          'green', size=13, sub_size=10.5)
    c.box(290, 728, 214, 88, 'implementations/', 'authApi · studentApi · classApi · guardianApi · attendanceApi · '
                                                  'leaveRequestApi · lunchApi · notificationApi', 'green', size=13,
          sub_size=10.5)
    c.box(528, 728, 190, 88, 'apiClient.ts', 'axios · baseURL /api · Bearer token · 401 → /login?expired=1',
          'orange', size=13, sub_size=10.5)
    c.arrow([(290, 772), (248, 772)], INK, 1.3, head='hollow', dash=(5, 3))
    c.arrow([(504, 772), (528, 772)], INK, 1.3)
    c.arrow([(cx - 120, 668), (cx - 120, 692)], INK, 1.4)

    # cross-cutting
    c.container(748, 692, 320, 220, 'Cross-cutting', 'gray', size=13)
    for i, (t, s) in enumerate([('types/', '*.types.ts – DTO shapes of the API'),
                                ('constants/', 'SYSTEM_MESSAGES (MSG01–MSG50)'),
                                ('utils/', 'apiError.ts (ApiError, unwrap) · date.ts'),
                                ('styles/', 'tokens.css · base.css · components.css')]):
        c.box(762, 726 + i * 46, 292, 40, None, None, 'white', width=1.0)
        c.text(772, 746 + i * 46, t, 12.5, True, anchor='lm')
        c.text(848, 746 + i * 46, s, 10.5, color=MUTED, anchor='lm')

    # backend
    c.box(363, 952, 520, 50, 'SAWP REST API (ASP.NET Core 8)',
          'JSON envelope ApiResponse<T> { success, code, message, data, errors }', 'orange', size=13.5, sub_size=11)
    c.arrow([(623, 816), (623, 952)], INK, 1.5, head='filled', tail='filled')
    c.label(473, 884, 'HTTPS · JSON · Authorization: Bearer <JWT>', 11)
    c.save(out('fig_1_1_1_frontend_architecture.png'))


if __name__ == '__main__':
    main()
