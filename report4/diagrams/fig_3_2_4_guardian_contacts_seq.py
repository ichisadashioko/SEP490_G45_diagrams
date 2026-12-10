"""Figure 3.2.4 - Link, order and unlink the guardian contacts of a student (UC-10), OVR-02: Office Staff link directly."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'StudentFormPages', 'React page')
    ctl(sd, 'api', 'StudentsController')
    svc(sd, 'svc', 'StudentService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open the student, search a guardian record, choose relationship and calling order')
    sd.call('fe', 'api', 'POST /api/students/{id}/guardians {guardianId, relationship, order, isPrimary}')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff")]')
    sd.call('api', 'svc', 'LinkGuardianAsync(studentId, dto, actor)')
    sd.call('svc', 'repo', 'student with links; guardian record')
    sd.call('repo', 'db', 'SELECT Students, StudentGuardians, Guardians')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'student, guardian')
    with sd.alt('guardian already linked, or unlink would leave no primary guardian') as a:
        sd.ret('svc', 'api', 'Fail(MSG01 / MSG09)')
        sd.ret('api', 'fe', '400 / 409 with the reason')
        a.else_('valid')
        sd.self_call('svc', 'one guardian manages the child (BR-76); contacts keep their calling order')
        sd.call('svc', 'repo', 'INSERT StudentGuardians; audit STUDENT_GUARDIAN_LINK; SaveChanges')
        sd.call('repo', 'db', 'INSERT StudentGuardians, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('svc', 'api', 'Ok(StudentProfileDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'toast MSG13 "Đã cập nhật liên kết phụ huynh/người giám hộ."')
    sd.render(out('fig_3_2_4_guardian_contacts_seq.png'))


if __name__ == '__main__':
    main()
