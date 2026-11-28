"""Figure 3.4.4 - Send Absence Notice sequence (OVR-01, action on UC-23 View Class Attendance). Planned."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'Class attendance history', 'React page')
    ctl(sd, 'api', 'AttendanceController')
    svc(sd, 'svc', 'AttendanceService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'select an Absent record, click Gửi thông báo vắng mặt')
    sd.call('fe', 'api', 'POST /api/attendance/records/{recordId}/absence-notice')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff")] – Teacher and School Board get 403')
    sd.call('api', 'svc', 'SendAbsenceNoticeAsync(recordId, userId)')
    sd.call('svc', 'repo', 'record with student, class, leave; guardian user ids of the student')
    sd.call('repo', 'db', 'SELECT AttendanceRecords, StudentGuardians, Guardians')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'record, parent user ids')
    with sd.alt('not UnexcusedAbsence, covered by an approved leave, or AbsenceNoticeSentAt set') as a:
        sd.ret('svc', 'api', 'Fail(MSG09)')
        sd.ret('api', 'fe', '409 "Không thể thực hiện thao tác với trạng thái hiện tại."')
        a.else_('unexcused absence, no notice sent yet')
        sd.call('svc', 'repo', 'BeginTransaction; one Notification per linked parent '
                               '(Type ATTENDANCE_ABSENT, ReferenceKey ATT_ABSENT:{studentId}:{date})')
        sd.call('svc', 'repo', 'AbsenceNoticeSentByUserId = userId, AbsenceNoticeSentAt = now')
        sd.call('svc', 'repo', 'audit ABSENCE_NOTICE_SENT; SaveChanges; Commit')
        sd.call('repo', 'db', 'INSERT Notifications, AuditLogs; UPDATE AttendanceRecords')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'ok')
        sd.ret('svc', 'api', 'Ok(notifiedCount)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'toast "Đã gửi thông báo vắng mặt cho phụ huynh."')
    sd.render(out('fig_3_4_4_absence_notice_seq.png'))


if __name__ == '__main__':
    main()
