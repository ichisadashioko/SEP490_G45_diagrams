"""Figure 3.3.4 - Assign Students to Class and publish the placement (UC-16).

Target design (user, 11/12/2026): an age that differs from the standard age of the class's grade is a warning, never
a refusal (BR-79, UC-16 E2): the first save returns the warnings (MSG99 older, MSG324 younger); Office Staff
acknowledge them and save again, and the audit entry records the acknowledged warnings.
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'AssignStudentsModal', 'ClassesPage')
    ctl(sd, 'api', 'ClassesController')
    svc(sd, 'svc', 'ClassService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open class, choose Phân lớp')
    sd.call('fe', 'api', 'GET /api/classes/{id}/eligible-students')
    sd.call('api', 'svc', 'GetEligibleStudentsForAssignmentAsync(classId)')
    sd.call('svc', 'repo', 'students without an active assignment in the year')
    sd.call('repo', 'db', 'SELECT Students WHERE no active ClassAssignment in the year')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'students')
    sd.ret('svc', 'api', 'RosterStudentItemDto[]')
    sd.ret('api', 'fe', '200 OK')
    sd.call('u', 'fe', 'tick students, save')
    sd.call('fe', 'api', 'POST /api/classes/{id}/assign-students {studentIds, ageWarningsAcknowledged}')
    sd.call('api', 'svc', 'AssignStudentsToClassAsync(classId, dto, actor)')
    sd.call('svc', 'repo', 'Classes.GetClassWithDetailsAsync(classId); active assignments in year')
    sd.call('repo', 'db', 'SELECT Classes, ClassAssignments')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'class + assignments')
    with sd.alt('no student selected or class not found') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('enrolled + selected > Capacity (BR-15)')
        sd.ret('svc', 'api', 'Fail(MSG15)')
        a.else_('a student already has an active class in the year (BR-17)')
        sd.ret('svc', 'api', 'Fail(MSG15)')
        a.else_('an age differs from the standard age of the grade, not yet acknowledged (BR-79)')
        sd.ret('svc', 'api', 'Warning(MSG99 / MSG324 per student); nothing saved')
        sd.ret('api', 'fe', '200 OK with the warnings')
        sd.ret('fe', 'u', 'show the warnings; Office Staff acknowledge and save again')
        a.else_('valid (any age warning acknowledged)')
        sd.call('svc', 'repo', 'add ClassAssignment per student (IsActive, StartDate); SaveChanges; '
                               'audit with the acknowledged age warnings')
        sd.call('repo', 'db', 'INSERT ClassAssignments, AuditLogs')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG16)')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.ret('fe', 'u', 'toast "Đã cập nhật phân lớp cho học sinh."')
    sd.call('u', 'fe', 'publish the class list')
    sd.call('fe', 'api', 'POST /api/classes/{id}/publish-placement')
    sd.call('api', 'svc', 'PublishPlacementAsync(classId, actor)')
    sd.self_call('svc', 'IsPlacementPublished = true')
    sd.call('svc', 'repo', 'notify the linked parents of each student; SaveChanges; audit')
    sd.call('repo', 'db', 'UPDATE Classes; INSERT Notifications, AuditLogs')
    sd.ret('db', 'repo', 'ok')
    sd.ret('repo', 'svc', 'saved')
    sd.ret('svc', 'api', 'Ok(PublishPlacementResultDto, MSG08)')
    sd.ret('api', 'fe', '200 OK')
    sd.render(out('fig_3_3_4_assign_students_seq.png'))


if __name__ == '__main__':
    main()
