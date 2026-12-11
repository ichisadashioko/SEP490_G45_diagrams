"""Figure 3.2.4 - Link, order and unlink the guardian contacts of a student (UC-10), OVR-02: Office Staff link directly.

Unlinking (UC-10 A2, OVR-65): the confirmation MSG118 also shows the warning MSG341 when the guardian record has a
Parent account; the primary guardian of an active student cannot be unlinked (MSG01).
"""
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
    with sd.alt('guardian already linked') as a:
        sd.ret('svc', 'api', 'Fail(MSG01 / MSG09)')
        sd.ret('api', 'fe', '400 / 409 with the reason')
        a.else_('valid')
        sd.self_call('svc', 'one guardian manages the child (BR-76); contacts keep their calling order')
        sd.call('svc', 'repo', 'INSERT StudentGuardians; audit STUDENT_GUARDIAN_LINK; SaveChanges')
        sd.call('repo', 'db', 'INSERT StudentGuardians, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(StudentProfileDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'toast MSG13 "Đã cập nhật liên kết phụ huynh/người giám hộ."')
    # Unlink a guardian (UC-10 A2)
    sd.call('u', 'fe', 'click [Gỡ liên kết] on a guardian')
    sd.ret('fe', 'u', 'confirmation MSG118')
    with sd.opt('the guardian record has a Parent account'):
        sd.ret('fe', 'u', 'warning MSG341 in the confirmation')
    sd.call('u', 'fe', 'confirm')
    sd.call('fe', 'api', 'DELETE /api/students/{id}/guardians/{guardianId}')
    sd.call('api', 'svc', 'UnlinkGuardianAsync(studentId, guardianId, actor)')
    sd.call('svc', 'repo', 'student; link')
    sd.call('repo', 'db', 'SELECT Students, StudentGuardians')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'student, link')
    with sd.alt('primary guardian of an active student') as a:
        sd.ret('svc', 'api', 'Fail(MSG01 with the reason)')
        sd.ret('api', 'fe', '400 with the reason')
        a.else_('other guardian')
        sd.call('svc', 'repo', 'DELETE StudentGuardians; audit STUDENT_GUARDIAN_UNLINK; SaveChanges')
        sd.call('repo', 'db', 'DELETE StudentGuardians; INSERT AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(StudentProfileDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'contact list without the guardian')
    sd.render(out('fig_3_2_4_guardian_contacts_seq.png'))


if __name__ == '__main__':
    main()
