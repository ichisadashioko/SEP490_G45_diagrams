"""Figure 3.2.1 - Student & Guardian Record Management class diagram."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('sc', 'StudentsController', 20, 20, 'controller', color='orange',
           ops=['+ CreateStudent(CreateStudentDto)', '+ GetStudents(StudentFilterDto)', '+ GetStudentProfile(id)',
                '+ UpdateStudent(id, UpdateStudentDto)', '+ ActivateStudent(id)', '+ CheckDuplicate(studentCode)',
                '+ ResolveDuplicate(ResolveDuplicateStudentDto)', '+ ParseExcel(IFormFile file)',
                '+ ConfirmImport(ImportStudentsConfirmDto)', '+ DownloadTemplate()'])
    cd.cls('gc', 'GuardiansController', 20, 330, 'controller', color='orange',
           ops=['+ SubmitChildLinkRequest(SubmitChildLinkDto)', '+ GetLinkRequests(status)',
                '+ VerifyChildLinkRequest(id, VerifyChildLinkDto)', '+ GetMyChildren()',
                '+ GetChildDashboard(studentId)'])
    cd.cls('ss', 'StudentService', 430, 20, 'service · IStudentService', color='green',
           ops=['+ GetStudentProfileAsync(id, user, role)', '+ GetStudentsPagedAsync(filter)',
                '+ CreateStudentAsync(dto, actor)', '+ UpdateStudentAsync(id, dto, actor)',
                '+ CheckDuplicateAsync(studentCode)', '+ ResolveDuplicateAsync(dto, actor)',
                '+ ActivateStudentAsync(id, actor)'])
    cd.cls('si', 'StudentImporter', 430, 255, 'service · IStudentImporter', color='green',
           ops=['+ ParseExcelAsync(Stream): rows + errors', '+ ImportStudentsAsync(confirm, actor)',
                '+ GenerateExcelTemplateAsync(): byte[]'])
    cd.cls('gs', 'GuardianService', 430, 395, 'service · IGuardianService', color='green',
           ops=['+ SubmitChildLinkRequestAsync(parent, dto)', '+ GetLinkRequestsAsync(status)',
                '+ VerifyChildLinkRequestAsync(id, reviewer, dto)', '+ GetMyLinkedChildrenAsync(parent)',
                '+ GetChildDashboardAsync(parent, studentId)'])
    cd.cls('repo', 'IStudentRepository', 840, 20, 'interface', color='yellow',
           ops=['+ GetStudentWithProfileAsync(id)', '+ GetByStudentCodeAsync(code)',
                '+ ExistsByStudentCodeAsync(code, excludeId)', '+ GetLinkedStudentsByParentUserIdAsync(uid)',
                '+ IsGuardianOfAsync(studentId, userId)', '+ GetGuardianUserIdsAsync(studentIds)'])
    cd.cls('audit', 'IAuditService', 840, 230, 'interface', color='purple',
           ops=['+ LogActionAsync(userId, action, entity,', '    entityId, oldValues, newValues, ip)'])
    cd.cls('st', 'Student', 20, 600, 'entity', color='blue',
           attrs=['+ Id: int', '+ StudentCode: string (unique)', '+ FullName: string', '+ DateOfBirth: DateTime',
                  '+ Gender: string', '+ EnrollmentDate: DateTime', '+ Status: string'])
    cd.cls('sg', 'StudentGuardian', 330, 640, 'entity', color='blue',
           attrs=['+ StudentId: int', '+ GuardianId: int', '+ Relationship: RelationshipTypes',
                  '+ IsPrimaryContact: bool'])
    cd.cls('g', 'Guardian', 640, 640, 'entity', color='blue',
           attrs=['+ Id: int', '+ UserId: int', '+ IdentityCardNumber: string', '+ Occupation, Address'])
    cd.cls('ar', 'AdministrativeRequest', 940, 380, 'entity', color='blue',
           attrs=['+ RequestNumber: string', '+ RequestType = "GuardianLink"', '+ Status: RequestStatus',
                  '+ RequesterUserId, StudentId?'])
    cd.cls('gl', 'GuardianLinkDetail', 940, 580, 'entity', color='blue',
           attrs=['+ StudentCode: string', '+ StudentDateOfBirth: DateTime?', '+ Relationship',
                  '+ GuardianPhone, GuardianIdentityCard', '+ AutoVerificationPassed: bool'])


    # columns: A controllers/Student, B services/StudentGuardian, C audit/AdministrativeRequest/Guardian,
    # D repository/GuardianLinkDetail
    G = 90
    cd.move('sc', 20, 20)
    xb = cd.right('sc') + G
    cd.move('ss', xb, 20)
    cd.move('si', xb, cd.bottom('ss') + 30)
    cd.move('gs', xb, cd.bottom('si') + 40)
    cd.move('sg', xb, cd.bottom('gs') + 60)
    cd.move('gc', 20, cd.box('gs')['y'])
    cd.move('st', 20, cd.box('sg')['y'])
    xc = max(cd.right(k) for k in ('ss', 'si', 'gs', 'sg')) + G
    cd.move('audit', xc, cd.box('si')['y'])
    cd.move('ar', xc, cd.box('gs')['y'])
    cd.move('g', xc, cd.box('sg')['y'])
    xd = max(cd.right(k) for k in ('audit', 'ar', 'g')) + G
    cd.move('repo', xd, 20)
    cd.move('gl', xd, cd.box('ar')['y'])

    cd.rel('sc', 'ss', 'dep', '«use»', at=70)
    cd.rel('sc', 'si', 'dep', '«use»', 'r', 'l')
    cd.rel('gc', 'gs', 'dep', '«use»', 'r', 'l')
    cd.rel('ss', 'repo', 'dep', None, 'r', 'l', at=60)
    cd.rel('ss', 'audit', 'dep', None, 'r', 't', a_t=0.8, b_t=0.5)
    cd.rel('si', 'audit', 'dep', None, 'r', 'l')
    cd.rel('gs', 'ar', 'dep', '«create»', 'r', 'l')
    cd.rel('ar', 'gl', 'comp', None, 'r', 'l', ma='1', mb='0..1')
    cd.rel('sg', 'st', 'assoc', None, 'l', 'r', ma='0..*', mb='1')
    cd.rel('sg', 'g', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('gs', 'sg', 'dep', '«create»', 'b', 't')
    cd.render(out('fig_3_2_1_student_classes.png'))


if __name__ == '__main__':
    main()
