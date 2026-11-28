"""Figure 3.3.1 - School Year, Class & Schedule Management class diagram."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('cc', 'ClassesController', 20, 20, 'controller', color='orange',
           ops=['+ CreateSchoolYear(dto) · GetSchoolYears()', '+ GetActiveSchoolYear() · ActivateSchoolYear(id)',
                '+ CreateClass(dto) · InitializeBatchClasses(dto)', '+ GetClasses(year, grade, status)',
                '+ GetClassDetails(id) · UpdateClass(id, dto)', '+ GetEligibleTeachers(year)',
                '+ AssignHomeroomTeacher(id, AssignTeacherDto)', '+ GetEligibleStudents(id)',
                '+ AssignStudents(id, AssignStudentsDto)', '+ RemoveStudent(id, studentId)',
                '+ PublishPlacement(id) · PublishAllPlacements(year)', '+ GetClassRoster(id) · GetMyHomeroomClass()'])
    cd.cls('cs', 'ClassService', 440, 20, 'service · IClassService', color='green',
           attrs=['- _unitOfWork: IUnitOfWork', '- _auditService: IAuditService'],
           ops=['+ CreateSchoolYearAsync / ActivateSchoolYearAsync', '+ CreateClassAsync / UpdateClassAsync',
                '+ InitializeBatchClassesAsync(dto)', '+ AssignHomeroomTeacherAsync(classId, dto)',
                '+ AssignStudentsToClassAsync(classId, dto)', '+ RemoveStudentFromClassAsync(classId, sid)',
                '+ PublishPlacementAsync(classId)', '+ GetClassRosterAsync(classId, user, role)'])
    cd.cls('repo', 'IClassRepository', 870, 20, 'interface', color='yellow',
           ops=['+ GetClassWithDetailsAsync(id)', '+ GetClassesBySchoolYearAsync(year, grade)',
                '+ GetHomeroomClassByTeacherUserIdAsync(uid)', '+ IsTeacherAssignedToActiveHomeroomAsync(…)',
                '+ GetActiveSchoolYearAsync()', '+ GetEligibleTeachersAsync()',
                '+ GetEligibleStudentsForAssignmentAsync(year)'])
    cd.cls('sy', 'SchoolYear', 20, 400, 'entity', color='blue',
           attrs=['+ YearName: string', '+ StartDate, EndDate: DateTime', '+ IsActive: bool (one active)'])
    cd.cls('cal', 'SchoolCalendarDay', 20, 600, 'entity', color='blue',
           attrs=['+ Date: DateTime', '+ IsSchoolDay: bool', '+ Note: string?'])
    cd.cls('cl', 'Class', 350, 400, 'entity', color='blue',
           attrs=['+ ClassName: string', '+ Grade: int (1–5)', '+ Capacity: int (default 35)', '+ Status: string',
                  '+ IsPlacementPublished: bool', '+ HomeroomTeacherId: int?'])
    cd.cls('ca', 'ClassAssignment', 680, 400, 'entity', color='blue',
           attrs=['+ ClassId, StudentId: int', '+ AcademicYear: string', '+ StartDate, EndDate?', '+ IsActive: bool'])
    cd.cls('st', 'Student', 990, 420, 'entity', color='blue', attrs=['+ StudentCode', '+ FullName'], min_w=130)
    cd.cls('sp', 'StaffProfile', 350, 640, 'entity', color='blue',
           attrs=['+ UserId: int', '+ StaffCode: string', '+ Position, Department', '+ IsHomeroomTeacher: bool'])
    cd.cls('sch', 'ClassSchedule', 680, 620, 'entity', color='blue',
           attrs=['+ DayOfWeek, Period (1–10)', '+ Subject: string', '+ TeacherStaffId: int',
                  '+ EffectiveFrom, EffectiveTo?'])


    # row 0: controller -> service -> repository; below the repository the entities, with the Class entity in
    # the middle: SchoolYear/ClassSchedule on its left, ClassAssignment/Student on its right, StaffProfile below
    G = 90
    cd.move('cc', 20, 20)
    cd.move('cs', cd.right('cc') + G, 20)
    cd.move('repo', cd.right('cs') + G, 20)
    y1 = max(cd.bottom(k) for k in ('cc', 'cs', 'repo')) + 70
    xb = cd.box('cs')['x']
    cd.move('cl', cd.box('repo')['x'], y1)
    cd.move('sy', xb, y1)
    cd.move('cal', 20, y1)
    cd.move('sch', xb, cd.bottom('sy') + 22)
    cd.move('ca', cd.right('cl') + G, y1)
    cd.move('st', cd.right('ca') + G, y1)
    cd.move('sp', cd.box('cl')['x'], cd.bottom('cl') + 50)

    cd.rel('cc', 'cs', 'dep', '«use»', at=70)
    cd.rel('cs', 'repo', 'dep', '«use»', at=70)
    cd.rel('repo', 'cl', 'dep', 'returns', 'b', 't')
    cd.rel('cl', 'sy', 'assoc', None, 'l', 'r', ma='0..*', mb='1', at=y1 + 40)
    cd.rel('cal', 'sy', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('ca', 'cl', 'assoc', None, 'l', 'r', ma='0..*', mb='1')
    cd.rel('ca', 'st', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('cl', 'sp', 'assoc', 'homeroom', 'b', 't', ma='0..*', mb='0..1')
    cd.rel('sch', 'cl', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('sch', 'sp', 'assoc', 'teaches', 'r', 'l', ma='0..*', mb='1')
    cd.render(out('fig_3_3_1_class_mgmt_classes.png'))


if __name__ == '__main__':
    main()
