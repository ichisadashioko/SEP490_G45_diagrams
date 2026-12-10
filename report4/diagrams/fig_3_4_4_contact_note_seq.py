"""Figure 3.4.4 - Record a contact note on an unexcused absence (UC-23, OVR-10). SAWP sends no notice to the parent."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Homeroom Teacher / Office Staff')
    page(sd, 'fe', 'AttendancePage', 'React page')
    ctl(sd, 'api', 'AttendanceController')
    svc(sd, 'svc', 'AttendanceService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open Ghi chú liên hệ on an Unexcused absence')
    sd.call('fe', 'api', 'GET /api/attendance/records/{recordId}/contact-notes')
    sd.call('api', 'svc', 'GetContactNotesAsync(recordId, userId, roles)')
    sd.ret('svc', 'api', 'notes and guardians')
    sd.ret('api', 'fe', 'notes in effect and superseded; guardians in calling order')
    sd.call('u', 'fe', 'enter contact time, guardian, channel, outcome, note')
    sd.call('fe', 'api', 'POST /api/attendance/records/{recordId}/contact-notes')
    sd.self_call('api', '[Authorize(Roles = "Teacher,OfficeStaff")]')
    sd.call('api', 'svc', 'AddContactNoteAsync(recordId, dto, userId, roles)')
    sd.call('svc', 'repo', 'record with student, class, guardians')
    sd.call('repo', 'db', 'SELECT AttendanceRecords, StudentGuardians')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'record')
    with sd.alt('status is not UnexcusedAbsence, caller is not the homeroom Teacher or Office Staff, '
                'or a field is invalid') as a:
        sd.ret('svc', 'api', 'Fail(MSG09 / MSG10 / MSG01)')
        sd.ret('api', 'fe', '409 / 403 / 400')
        a.else_('valid')
        sd.call('svc', 'repo', 'INSERT AbsenceContactNotes (author, time); audit without the note text (OVR-26)')
        sd.call('repo', 'db', 'INSERT AbsenceContactNotes, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('svc', 'api', 'Ok(AbsenceContactNoteDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'note listed; toast MSG55')
    with sd.opt('a note is wrong'):
        sd.call('fe', 'api', 'POST /api/attendance/contact-notes/{id}/supersede {reason 5–500}')
        sd.call('api', 'svc', 'SupersedeContactNoteAsync → the note stays as history, no longer in effect')
    sd.render(out('fig_3_4_4_contact_note_seq.png'))


if __name__ == '__main__':
    main()
