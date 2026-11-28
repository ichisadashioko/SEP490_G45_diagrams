"""Figure 3.2.3 - Import Student Records sequence (UC-09): parse → preview → confirm."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'ExcelImportModal', 'StudentsPage')
    ctl(sd, 'api', 'StudentsController')
    svc(sd, 'imp', 'StudentImporter', 'service (ClosedXML)')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'choose .xlsx file (template from GET import/template)')
    sd.call('fe', 'api', 'POST /api/students/import/parse (multipart file)')
    sd.call('api', 'imp', 'ParseExcelAsync(stream)')
    sd.call('imp', 'repo', 'Repository<Student>.GetAllAsync()')
    sd.call('repo', 'db', 'SELECT StudentCode FROM Students')
    sd.ret('db', 'repo', 'codes')
    sd.ret('repo', 'imp', 'existing codes')
    with sd.loop('each data row (row 2 … n)'):
        sd.self_call('imp', 'read 9 columns; check code and name; duplicate in file / in database (MSG12)')
    with sd.alt('file unreadable or no sheet') as a:
        sd.ret('imp', 'api', 'Fail(MSG41)')
        a.else_('no data rows')
        sd.ret('imp', 'api', 'Fail(MSG49)')
        a.else_('rows parsed')
        sd.ret('imp', 'api', 'Ok(rows with IsValid, IsDuplicate, ErrorMessage)')
    sd.ret('api', 'fe', '200 OK preview / 400 error')
    sd.call('u', 'fe', 'review preview, confirm valid rows and school year')
    sd.call('fe', 'api', 'POST /api/students/import/confirm {validRows, schoolYearId}')
    sd.call('api', 'imp', 'ImportStudentsAsync(dto, actorUserId)')
    sd.call('imp', 'repo', 'BeginTransactionAsync()')
    with sd.loop('each valid row'):
        sd.call('imp', 'repo', 'skip if code exists; add Student; ClassAssignment if class name matches')
        sd.call('imp', 'repo', 'find guardian user by phone or create Parent account + Guardian; '
                               'add StudentGuardian')
    sd.call('imp', 'repo', 'SaveChanges; Commit; audit "ImportStudents"')
    sd.call('repo', 'db', 'INSERT … (one transaction)')
    sd.ret('db', 'repo', 'committed')
    sd.ret('repo', 'imp', 'ok')
    with sd.alt('all rows saved') as b:
        sd.ret('imp', 'api', 'Ok(summary: success / skipped / errors, MSG48)')
        b.else_('exception')
        sd.ret('imp', 'api', 'Rollback → Fail(MSG50)')
    sd.ret('api', 'fe', '200 OK summary or error')
    sd.ret('fe', 'u', 'show result table and toast (MSG48 / MSG49)')
    sd.render(out('fig_3_2_3_import_students_seq.png'))


if __name__ == '__main__':
    main()
