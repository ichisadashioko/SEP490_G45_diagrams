"""Figure 3.4.3 - Edit Attendance Record sequence (UC-22): Office Staff correction with a reason.

Target design (user, 11/12/2026): a past day's Unexcused absence may become Excused only while a contact note in
effect shows that the family had told the school (UC-22 A3, E2: MSG79 otherwise); that day's lunch meal is not
changed (BR-74).
"""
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
    sd.call('u', 'fe', 'select a locked record, new status, remarks and correction reason')
    sd.call('fe', 'api', 'PATCH /api/attendance/records/{recordId}/correction {status, remarks, correctionReason}')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff,Admin")]')
    sd.call('api', 'svc', 'CorrectAttendanceAsync(recordId, dto, user)')
    sd.call('svc', 'repo', 'Attendance.GetByIdWithStudentClassAsync(recordId)')
    sd.call('repo', 'db', 'SELECT record + student + class + contact notes in effect')
    sd.ret('db', 'repo', 'row')
    sd.ret('repo', 'svc', 'record?')
    with sd.alt('record not found') as a:
        sd.ret('svc', 'api', 'Fail(MSG43)')
        a.else_('reason not 5–500 chars, bad status, excused without approved leave')
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('a past day: Unexcused to Excused without a contact note in effect (UC-22 E2)')
        sd.ret('svc', 'api', 'Fail(MSG79)')
        a.else_('nothing changed')
        sd.ret('svc', 'api', 'Fail(MSG09)')
        a.else_('valid (BR-22)')
        sd.call('svc', 'repo', 'BeginTransaction; set Status, Remarks, CorrectionReason, UpdatedBy/At, '
                               'LeaveRequestId')
        with sd.opt('morning record of today'):
            sd.call('svc', 'repo', 'to excused → cancel lunch (source Staff); back from excused → restore '
                                   'if before 08:15')
        with sd.opt('past day excused with the contact note (UC-22 A3)'):
            sd.self_call('svc', 'reason cites the contact; lunch of that day unchanged (BR-74)')
        sd.call('svc', 'repo', 'SaveChanges; audit ATTENDANCE_CORRECTION (old/new values); Commit')
        sd.call('repo', 'db', 'UPDATE AttendanceRecords, LunchRegistrations; INSERT AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'ok')
        sd.ret('svc', 'api', 'Ok(AttendanceSheetEntryDto, MSG18)')
    sd.ret('api', 'fe', '200 OK / 400 / 404 / 409')
    sd.ret('fe', 'u', 'toast "Đã lưu điểm danh."')
    sd.render(out('fig_3_4_3_edit_attendance_seq.png'))


if __name__ == '__main__':
    main()
