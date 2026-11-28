"""Figure 3.3.3 - Assign Teacher (homeroom) sequence (UC-15)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'AssignTeacherModal', 'ClassesPage')
    ctl(sd, 'api', 'ClassesController')
    svc(sd, 'svc', 'ClassService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open class, choose Phân công GVCN')
    sd.call('fe', 'api', 'GET /api/classes/eligible-teachers?schoolYearId=')
    sd.call('api', 'svc', 'GetEligibleTeachersAsync(schoolYearId)')
    sd.call('svc', 'repo', 'Classes.GetEligibleTeachersAsync()')
    sd.call('repo', 'db', 'SELECT StaffProfiles + current homeroom classes')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'teachers')
    sd.ret('svc', 'api', 'TeacherOptionDto[]')
    sd.ret('api', 'fe', '200 OK')
    sd.call('u', 'fe', 'select teacher, save')
    sd.call('fe', 'api', 'POST /api/classes/{id}/assign-homeroom-teacher {staffProfileId}')
    sd.call('api', 'svc', 'AssignHomeroomTeacherAsync(classId, dto, actor)')
    sd.call('svc', 'repo', 'load class, staff profile; IsTeacherAssignedToActiveHomeroomAsync(...)')
    sd.call('repo', 'db', 'SELECT Classes, StaffProfiles, homeroom classes of the teacher')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'class, teacher, conflict?')
    with sd.alt('class or teacher not found') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('teacher already homeroom of another class in the year (BR-16)')
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('valid')
        sd.self_call('svc', 'HomeroomTeacherId = staffProfileId; IsHomeroomTeacher = true')
        sd.call('svc', 'repo', 'add Notification to the teacher; SaveChanges; audit')
        sd.call('repo', 'db', 'UPDATE Classes, StaffProfiles; INSERT Notifications, AuditLogs')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG08)')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.ret('fe', 'u', 'toast "Lưu thông tin thành công." or the error')
    sd.render(out('fig_3_3_3_assign_teacher_seq.png'))


if __name__ == '__main__':
    main()
