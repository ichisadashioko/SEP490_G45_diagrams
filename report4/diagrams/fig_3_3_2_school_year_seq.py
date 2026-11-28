"""Figure 3.3.2 - Manage School Years sequence (UC-13): create and activate."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'ClassesPage')
    ctl(sd, 'api', 'ClassesController')
    svc(sd, 'svc', 'ClassService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'enter year name, start and end date')
    sd.call('fe', 'api', 'POST /api/classes/school-years {yearName, startDate, endDate, isActive}')
    sd.call('api', 'svc', 'CreateSchoolYearAsync(dto, actor)')
    with sd.alt('name empty or start ≥ end (BR-14)') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('year name already exists')
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('valid')
        with sd.opt('isActive = true'):
            sd.self_call('svc', 'set IsActive = false on the current active year')
        sd.call('svc', 'repo', 'add SchoolYear; SaveChanges; audit')
        sd.call('repo', 'db', 'INSERT SchoolYears, AuditLogs')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(SchoolYearDto, MSG08)')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.call('u', 'fe', 'activate a school year')
    sd.call('fe', 'api', 'PUT /api/classes/school-years/{id}/activate')
    sd.call('api', 'svc', 'ActivateSchoolYearAsync(id, actor)')
    sd.call('svc', 'repo', 'Classes.GetAllSchoolYearsAsync()')
    sd.call('repo', 'db', 'SELECT SchoolYears')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'years')
    sd.self_call('svc', 'for each year: IsActive = (Id == id) → only one active year')
    sd.call('svc', 'repo', 'SaveChanges; audit "ActivateSchoolYear"')
    sd.call('repo', 'db', 'UPDATE SchoolYears; INSERT AuditLogs')
    sd.ret('db', 'repo', 'ok')
    sd.ret('repo', 'svc', 'saved')
    sd.ret('svc', 'api', 'Ok(MSG08)')
    sd.ret('api', 'fe', '200 OK')
    sd.ret('fe', 'u', 'toast "Lưu thông tin thành công."')
    sd.render(out('fig_3_3_2_school_year_seq.png'))


if __name__ == '__main__':
    main()
