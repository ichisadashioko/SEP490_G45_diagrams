"""Figure 3.3.5 - Import class assignments into a Draft school year (UC-69, OVR-06, OVR-13)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'ClassImportPage', 'React page')
    ctl(sd, 'api', 'ClassesController')
    svc(sd, 'svc', 'ClassImporter')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'choose a Draft school year and the .xlsx file (sheets Classes and Students)')
    sd.self_call('fe', 'read the workbook into rows in the browser')
    sd.call('fe', 'api', 'POST /api/classes/school-years/{id}/import/preview-rows {classes, students}')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff")]')
    sd.call('api', 'svc', 'PreviewAsync(schoolYearId, rows)')
    sd.call('svc', 'repo', 'students by code, teachers by code, existing classes of the year')
    sd.call('repo', 'db', 'SELECT Students, StaffProfiles, Classes, ClassAssignments')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'lookup data')
    sd.self_call('svc', 'check every row: student exists, active, listed once; one grade per class; teacher exists')
    sd.ret('svc', 'api', 'ClassImportPreviewDto')
    sd.ret('api', 'fe', 'classes to create, students per class, refused rows, warnings')
    with sd.alt('any row refused') as a:
        sd.ret('fe', 'u', 'MSG323: nothing imported; fix the rows or the file')
        a.else_('all rows valid')
        sd.call('u', 'fe', 'confirm the import')
        sd.call('fe', 'api', 'POST …/import/confirm {rows}')
        sd.call('api', 'svc', 'ImportAsync(schoolYearId, rows, actor)')
        sd.call('svc', 'repo', 'BeginTransaction; classes, draft ClassAssignments, homeroom teachers; audit')
        sd.call('repo', 'db', 'INSERT Classes, ClassAssignments, AuditLogs; Commit')
        sd.ret('db', 'repo', 'committed')
        sd.ret('svc', 'api', 'Ok(ClassImportResultDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'result with the number of classes and students')
    sd.render(out('fig_3_3_5_import_classes_seq.png'))


if __name__ == '__main__':
    main()
