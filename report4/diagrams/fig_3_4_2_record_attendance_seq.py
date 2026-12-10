"""Figure 3.4.2 - Record Daily Attendance sequence (UC-21), no automatic parent notice (OVR-01)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Teacher')
    page(sd, 'fe', 'AttendancePage', 'useAttendanceSheet')
    ctl(sd, 'api', 'AttendanceController')
    svc(sd, 'svc', 'AttendanceService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open Điểm danh lớp, pick date and session')
    sd.call('fe', 'api', 'GET /api/attendance/classes/{classId}/sheet?date=&session=')
    sd.call('api', 'svc', 'GetAttendanceSheetAsync(classId, date, session, user, roles)')
    sd.call('svc', 'repo', 'roster, existing records, approved/pending leaves, lunch registrations')
    sd.call('repo', 'db', 'SELECT …')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'data')
    sd.self_call('svc', 'CanEdit / LockReason: school day, today, homeroom or first-period teacher')
    sd.ret('svc', 'api', 'AttendanceSheetDto (entries with leave indicator, suggested status)')
    sd.ret('api', 'fe', '200 OK')
    sd.call('u', 'fe', 'set Present / Late / Absent per student, submit')
    sd.call('fe', 'api', 'PUT /api/attendance/classes/{classId}/sheet {date, session, entries}')
    sd.call('api', 'svc', 'RecordDailyAttendanceAsync(classId, dto, user, roles)')
    with sd.alt('past day for a Teacher') as a:
        sd.ret('svc', 'api', 'Fail(MSG19)')
        a.else_('future day, not a school day, roster mismatch, bad status')
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('not homeroom or first-period teacher (BR-21)')
        sd.ret('svc', 'api', 'Fail(MSG20)')
        a.else_('valid')
        sd.self_call('svc', 'Excused absence only with an approved leave; diff with existing records')
        sd.call('svc', 'repo', 'BeginTransaction; upsert AttendanceRecords (unique student/date/session)')
        with sd.opt('morning session'):
            sd.call('svc', 'repo', 'cancel lunch of newly excused; restore lunch of attending students '
                                   'before 08:15 cutoff')
        sd.call('svc', 'repo', 'SaveChanges; audit ATTENDANCE_SUBMIT / UPDATE; Commit')
        sd.call('repo', 'db', 'INSERT/UPDATE AttendanceRecords, LunchRegistrations, AuditLogs')
        sd.ret('db', 'repo', 'committed (unique violation → rollback, MSG09)')
        sd.ret('repo', 'svc', 'ok')
        sd.ret('svc', 'api', 'Ok(summary, lunch changes, warnings, MSG18)')
    sd.ret('api', 'fe', '200 OK / 400 / 403 / 409')
    sd.ret('fe', 'u', 'toast "Đã lưu điểm danh." + warnings')
    sd.render(out('fig_3_4_2_record_attendance_seq.png'))


if __name__ == '__main__':
    main()
