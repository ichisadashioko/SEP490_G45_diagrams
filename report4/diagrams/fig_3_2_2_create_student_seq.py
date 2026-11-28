"""Figure 3.2.2 - Create Student Record sequence (UC-07)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'CreateStudentModal', 'StudentsPage')
    ctl(sd, 'api', 'StudentsController')
    svc(sd, 'svc', 'StudentService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'fill student profile (+ optional first guardian)')
    sd.call('fe', 'api', 'POST /api/students {CreateStudentDto}')
    sd.call('api', 'svc', 'CreateStudentAsync(dto, actorUserId)')
    with sd.alt('student code or full name missing') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('required fields present')
        sd.call('svc', 'repo', 'Students.ExistsByStudentCodeAsync(code)')
        sd.call('repo', 'db', 'SELECT 1 FROM Students WHERE StudentCode = @code')
        sd.ret('db', 'repo', 'exists?')
        sd.ret('repo', 'svc', 'bool')
        with sd.alt('code already used (BR-09)') as b:
            sd.ret('svc', 'api', 'Fail(MSG12)')
            b.else_('code is new')
            sd.call('svc', 'repo', 'Students.AddAsync(student); SaveChangesAsync()')
            sd.call('repo', 'db', 'INSERT Students')
            sd.ret('db', 'repo', 'Id')
            sd.ret('repo', 'svc', 'student')
            with sd.opt('first guardian given'):
                sd.call('svc', 'repo', 'find user by phone, else create Parent account + Guardian')
                sd.call('repo', 'db', 'INSERT Users, UserRoles, Guardians, StudentGuardians (primary)')
                sd.ret('db', 'repo', 'ok')
                sd.ret('repo', 'svc', 'linked')
            sd.call('svc', 'repo', 'AuditService.LogActionAsync("CreateStudent", …)  (BR-11)')
            sd.call('repo', 'db', 'INSERT AuditLogs')
            sd.ret('db', 'repo', 'ok')
            sd.ret('repo', 'svc', 'saved')
            sd.ret('svc', 'api', 'Ok(StudentProfileDto, MSG08)')
    sd.ret('api', 'fe', '200 OK / 400 / 409 with message code')
    sd.ret('fe', 'u', 'toast "Lưu thông tin thành công." or the error message')
    sd.render(out('fig_3_2_2_create_student_seq.png'))


if __name__ == '__main__':
    main()
