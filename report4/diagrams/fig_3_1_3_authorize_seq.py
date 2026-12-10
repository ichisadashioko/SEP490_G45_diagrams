"""Figure 3.1.3 - Protected request authorization (JWT + role + data scope), UC-01 / BR-01."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Signed-in user')
    page(sd, 'fe', 'Any page', 'React page · apiClient')
    ctl(sd, 'api', 'AttendanceController', 'API controller · pipeline')
    svc(sd, 'svc', 'AttendanceService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open a page that loads data, e.g. the attendance sheet of class 12')
    sd.self_call('fe', 'apiClient adds header Authorization: Bearer <JWT>')
    sd.call('fe', 'api', 'GET /api/attendance/classes/12/sheet (HTTPS)')
    sd.self_call('api', 'JwtBearer: validate signature, issuer, audience, expiry; SessionValidator: account active and SessionVersion current')
    with sd.alt('token missing, invalid, expired or session ended') as a:
        sd.ret('api', 'fe', '401 Unauthorized')
        sd.self_call('fe', 'clear token → /login?expired=1')
        sd.ret('fe', 'u', 'MSG07 "Phiên đăng nhập đã hết hạn"')
        a.else_('token valid')
        sd.self_call('api', '[Authorize(Roles = "...")]: role of the user must be allowed')
        with sd.alt('role not allowed') as b:
            sd.ret('api', 'fe', '403 Forbidden')
            b.else_('role allowed')
            sd.self_call('api', 'User.GetRequiredUserId(), User.GetRoles()')
            sd.call('api', 'svc', 'GetAttendanceSheetAsync(classId, date, session, userId, roles)')
            sd.call('svc', 'repo', 'class, homeroom teacher, roster')
            sd.call('repo', 'db', 'SELECT Classes, StaffProfiles, ClassAssignments')
            sd.ret('db', 'repo', 'rows')
            sd.ret('repo', 'svc', 'data')
            sd.self_call('svc', 'data scope check (CanViewClassAsync)')
            with sd.alt('outside the user\'s data scope') as c:
                sd.ret('svc', 'api', 'Fail(MSG10)')
                sd.ret('api', 'fe', '403 Forbidden (MSG10) via ToActionResult')
                c.else_('in scope')
                sd.ret('svc', 'api', 'Ok(AttendanceSheetDto)')
                sd.ret('api', 'fe', '200 OK ApiResponse<AttendanceSheetDto>')
                sd.ret('fe', 'u', 'the sheet')
    sd.render(out('fig_3_1_3_authorize_seq.png'))


if __name__ == '__main__':
    main()
