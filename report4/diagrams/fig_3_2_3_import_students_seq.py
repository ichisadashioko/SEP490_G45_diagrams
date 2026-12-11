"""Figure 3.2.3 - Import Student Records sequence (UC-09): parse -> preview -> confirm, all or nothing.

Design of the decisions OVR-13 (one explicit mode, all or nothing), OVR-18 (no class in the student import), OVR-11
(guardian records matched by email only), OVR-25 (no account is created here), OVR-39 (two dialogs: new students,
and updates of students with their primary guardian) and OVR-52 (three acknowledged warnings in the update dialog).
Method names are those of StudentImporter at main 9a310dc (the mode is a parameter there).
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'Import dialog', 'StudentsPage')
    ctl(sd, 'api', 'StudentsController')
    svc(sd, 'imp', 'StudentImporter', 'service (ClosedXML)')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open "new students" or "update students", choose the .xlsx file')
    sd.call('fe', 'api', 'POST /api/students/import/parse (file, mode)')
    sd.call('api', 'imp', 'ParseExcelAsync(stream, mode)')
    sd.call('imp', 'repo', 'students, guardian records and e-mail addresses in use; audit entries (update)')
    sd.call('repo', 'db', 'SELECT Students, Guardians, StudentGuardians, Users, AuditLogs')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'imp', 'data')
    with sd.alt('the file cannot be read') as a:
        sd.ret('imp', 'api', 'Fail(MSG41)')
        a.else_('file read')
        sd.self_call('imp', 'check every row; match guardian records by e-mail only; '
                            'update: changed since last import, changed guardian name, age for the grade')
        sd.ret('imp', 'api', 'Ok(rows: valid, refused with reason, warnings)')
    sd.ret('api', 'fe', '200 OK preview / 400')
    with sd.alt('any row refused') as a:
        sd.ret('fe', 'u', 'refused rows with reasons, file with a result column (MSG323); nothing saved')
        a.else_('no row refused')
        sd.call('u', 'fe', 'acknowledge each warning (MSG336, MSG337, MSG99), confirm')
        sd.call('fe', 'api', 'POST /api/students/import/confirm {rows, mode, acknowledged}')
        sd.call('api', 'imp', 'ImportStudentsAsync(dto, actorUserId)')
        sd.call('imp', 'repo', 'one transaction: students, primary guardian records and links; audit entries')
        sd.call('repo', 'db', 'INSERT / UPDATE Students, Guardians, StudentGuardians; INSERT AuditLogs')
        sd.ret('db', 'repo', 'committed (or rolled back as a whole)')
        sd.ret('repo', 'imp', 'ok')
        sd.ret('imp', 'api', 'Ok(totals, MSG48)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'totals (MSG48)')
    sd.render(out('fig_3_2_3_import_students_seq.png'))


if __name__ == '__main__':
    main()
