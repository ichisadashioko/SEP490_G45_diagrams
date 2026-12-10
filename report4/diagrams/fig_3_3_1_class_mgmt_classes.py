"""Figure 3.3.1 - School Year, Class & Placement Management class diagram."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('cc', 'ClassesController', 20, 20, 'controller', color='orange',
           ops=['+ CreateSchoolYear(dto) · GetSchoolYears() · DeleteSchoolYear(id)', '+ ActivateSchoolYear(id)',
                '+ PreviewImport · PreviewImportRows · ConfirmImport', '+ CreateClass(dto) · UpdateClass(id, dto)',
                '+ GetClasses(year, grade, status) · MarkReviewed(id)', '+ GetEligibleTeachers(year)',
                '+ AssignHomeroomTeacher(id, dto) · Unassign…', '+ AssignStudents(id, dto)',
                '+ RemoveStudent(id, studentId) · RemoveStudents(id, ids)',
                '+ GetClassRoster(id) · GetMyHomeroomClass()'])
    cd.cls('cs', 'ClassService', 440, 20, 'service · IClassService', color='green',
           attrs=['- _unitOfWork: IUnitOfWork', '- _auditService: IAuditService'],
           ops=['+ CreateSchoolYearAsync / ActivateSchoolYearAsync', '+ DeleteSchoolYearAsync (Draft only)',
                '+ CreateClassAsync / UpdateClassAsync', '+ MarkClassReviewedAsync(classId)',
                '+ AssignHomeroomTeacherAsync(classId, dto)', '+ AssignStudentsToClassAsync(classId, dto)',
                '+ RemoveStudentFromClassAsync(classId, sid)', '+ GetClassRosterAsync(classId, user, role)'])
    cd.cls('imp', 'ClassImporter', 440, 20, 'service · IClassImporter', color='green',
           ops=['+ PreviewAsync(schoolYearId, rows)', '+ ImportAsync(schoolYearId, rows, actor)'])
    cd.cls('repo', 'IClassRepository', 870, 20, 'interface', color='yellow',
           ops=['+ GetClassWithDetailsAsync(id)', '+ GetClassesBySchoolYearAsync(year, grade)',
                '+ GetHomeroomClassByTeacherUserIdAsync(uid)', '+ GetActiveSchoolYearAsync()',
                '+ GetEligibleTeachersAsync()', '+ GetEligibleStudentsForAssignmentAsync(year)'])
    cd.cls('sy', 'SchoolYear', 20, 400, 'entity', color='blue',
           attrs=['+ YearName: string', '+ StartDate, EndDate: DateTime', '+ Status: Draft / Active / Archived'])
    cd.cls('cal', 'SchoolCalendarDay', 20, 600, 'entity', color='blue',
           attrs=['+ Date: DateTime', '+ IsSchoolDay: bool', '+ Note: string?'])
    cd.cls('cl', 'Class', 350, 400, 'entity', color='blue',
           attrs=['+ ClassName: string', '+ Grade: int (1–5)', '+ Capacity: int (default 35)', '+ Status: string', '+ IsReviewed: bool',
                  '+ HomeroomTeacherId: int?'])
    cd.cls('ca', 'ClassAssignment', 680, 400, 'entity', color='blue',
           attrs=['+ ClassId, StudentId: int', '+ SchoolYearId: int', '+ StartDate, EndDate?', '+ IsActive, IsDraft: bool'])
    cd.cls('st', 'Student', 990, 420, 'entity', color='blue', attrs=['+ StudentCode', '+ FullName'], min_w=130)
    cd.cls('sp', 'StaffProfile', 350, 640, 'entity', color='blue',
           attrs=['+ UserId: int', '+ StaffCode: string', '+ Position, Department', '+ IsHomeroomTeacher: bool'])


    # row 0: controller -> service -> repository; below the repository the entities, with the Class entity in
    # the middle: SchoolYear/ClassSchedule on its left, ClassAssignment/Student on its right, StaffProfile below
    G = 90
    cd.move('cc', 20, 20)
    cd.move('cs', cd.right('cc') + G, 20)
    cd.move('repo', cd.right('cs') + G, 20)
    cd.move('imp', cd.box('cs')['x'], cd.bottom('cs') + 40)
    y1 = max(cd.bottom(k) for k in ('cc', 'imp', 'repo')) + 70
    xb = cd.box('cs')['x']
    cd.move('cl', cd.box('repo')['x'], y1)
    cd.move('sy', xb, y1)
    cd.move('cal', 20, y1)
    cd.move('ca', cd.right('cl') + G, y1)
    cd.move('st', cd.right('ca') + G, y1)
    cd.move('sp', cd.box('cl')['x'], cd.bottom('cl') + 50)

    cd.rel('cc', 'cs', 'dep', '«use»', at=70)
    cd.rel('cs', 'repo', 'dep', '«use»', at=70)
    cd.rel('cs', 'imp', 'dep', None, 'b', 't')
    cd.rel('repo', 'cl', 'dep', 'returns', 'b', 't')
    cd.rel('cl', 'sy', 'assoc', None, 'l', 'r', ma='0..*', mb='1', at=y1 + 40)
    cd.rel('cal', 'sy', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('ca', 'cl', 'assoc', None, 'l', 'r', ma='0..*', mb='1')
    cd.rel('ca', 'st', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('cl', 'sp', 'assoc', 'homeroom', 'b', 't', ma='0..*', mb='0..1')
    cd.render(out('fig_3_3_1_class_mgmt_classes.png'))


if __name__ == '__main__':
    main()
