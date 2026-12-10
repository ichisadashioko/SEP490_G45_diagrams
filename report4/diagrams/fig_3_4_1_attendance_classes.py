"""Figure 3.4.1 - Attendance & Leave Management class diagram (contact notes, OVR-10)."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('ac', 'AttendanceController', 20, 20, 'controller', color='orange',
           ops=['+ GetMyClasses(date, session)', '+ GetAttendanceSheet(classId, date, session)',
                '+ SubmitAttendanceSheet(classId, dto)', '+ CorrectAttendance(recordId, dto)',
                '+ GetClassSummary(classId, from, to)', '+ GetStudentHistory(studentId, from, to)',
                '+ GetContactNotes · AddContactNote · SupersedeContactNote', '+ GetAbsencesWithoutContactNote(from, to)',
                '+ RequestReattendance · Unlock · Lock · Reject'])
    cd.cls('lc', 'LeaveRequestsController', 20, 270, 'controller', color='orange',
           ops=['+ SubmitLeaveRequest(CreateLeaveRequestDto)', '+ GetMyLeaveRequests() · GetClassLeaveRequests()',
                '+ GetLeaveRequestDetails(id)', '+ ReviewLeaveRequest(id, ReviewLeaveRequestDto)',
                '+ CancelLeaveRequest(id)', '+ UploadAttachment(file) · GetAttachmentFile(path)'])
    cd.cls('as', 'AttendanceService', 440, 20, 'service · IAttendanceService', color='green',
           ops=['+ GetMyClassesAsync(user, roles, date, session)', '+ GetAttendanceSheetAsync(...)',
                '+ RecordDailyAttendanceAsync(classId, dto, user)', '+ CorrectAttendanceAsync(recordId, dto, user)',
                '+ GetClassSummaryAsync(...) · GetStudentHistoryAsync(...)',
                '+ AddContactNoteAsync(recordId, dto, user)', '+ SupersedeContactNoteAsync(noteId, dto, user)',
                '+ RequestReattendanceAsync · UnlockAttendanceSheetAsync', '- CanRecordAsync(classId, date, user)',
                '- CanViewClassAsync(classId, user, roles)', '- ValidateSchoolDayAsync(date)'])
    cd.cls('ls', 'LeaveRequestService', 440, 320, 'service · ILeaveRequestService', color='green',
           ops=['+ SubmitLeaveRequestAsync(parent, dto)', '+ GetMyLeaveRequestsAsync(parent)',
                '+ GetClassLeaveRequestsAsync(teacher, …)', '+ ReviewLeaveRequestAsync(id, reviewer, dto)',
                '+ CancelLeaveRequestAsync · WithdrawLeaveRequestAsync',
                '+ UploadAttachmentAsync(file) · GetAttachmentAsync(path)'])
    cd.cls('lun', 'ILunchService', 870, 320, 'interface', color='green',
           ops=['+ CancelMealForLeaveAsync(student, date, reason)', '+ RestoreMealForStudentAsync(...)'])
    cd.cls('fs', 'IFileStorageService', 870, 320, 'interface · infrastructure', color='purple',
           ops=['+ SaveFileAsync(stream, name, folder)', '+ GetFileAsync(path)'])
    cd.cls('arepo', 'IAttendanceRepository', 870, 20, 'interface', color='yellow',
           ops=['+ GetDailyClassAttendanceAsync(class, date, session)', '+ GetActiveLeavesCoveringDateAsync(...)',
                '+ GetSubmittedClassIdsAsync(...)', '+ GetStudentAttendanceHistoryAsync(...)'])
    cd.cls('clock', 'ISchoolClock', 870, 450, 'interface', color='purple',
           ops=['+ Now, Today: DateTime (UTC+7)'])
    cd.cls('rec', 'AttendanceRecord', 20, 560, 'entity', color='blue',
           attrs=['+ StudentId, ClassId: int', '+ Date: date · Session: AttendanceSession',
                  '+ Status: AttendanceStatus', '+ Remarks, CorrectionReason: string?',
                  '+ RecordedByUserId, UpdatedByUserId?', '+ LeaveRequestId: int?',
                  ])
    cd.cls('cn', 'AbsenceContactNote', 20, 560, 'entity', color='blue',
           attrs=['+ AttendanceRecordId: int', '+ GuardianId: int?', '+ Channel: ContactChannel',
                  '+ Outcome: ContactOutcome', '+ Note: string', '+ ContactedAt, CreatedByUserId',
                  '+ SupersededAt, SupersedeReason?'])
    cd.cls('lr', 'LeaveRequest', 440, 600, 'entity', color='blue',
           attrs=['+ StartDate, EndDate: DateTime', '+ Session: LeaveSession', '+ KeepLunchService: bool',
                  '+ IsLunchCancelled: bool', '+ Reason, DoctorNoteAttachmentUrl'])
    cd.cls('ar', 'AdministrativeRequest', 760, 600, 'entity', color='blue',
           attrs=['+ RequestNumber "LR-yyyyMMdd-xxxxxx"', '+ RequestType = "Leave"', '+ Status: RequestStatus',
                  '+ RequesterUserId, ReviewerUserId?', '+ ReviewerNotes, ProcessedDate'])
    cd.cls('st', 'AttendanceStatus', 20, 830, 'enumeration', color='gray',
           attrs=['Present = 1 · ExcusedAbsence = 2', 'UnexcusedAbsence = 3 · Late = 4'])
    cd.cls('rs', 'RequestStatus', 760, 830, 'enumeration', color='gray',
           attrs=['Submitted = 1 · UnderReview = 2', 'Approved = 3 · Rejected = 4 · Cancelled = 5'])


    # col A controllers (+ ISchoolClock below the first one), col B services, col C interfaces; the entities in a
    # row underneath: AttendanceRecord - LeaveRequest - AdministrativeRequest, enumerations below them
    G = 90
    cd.move('ac', 20, 20)
    cd.move('as', cd.right('ac') + G, 20)
    xc = max(cd.right('as'), cd.right('ls')) + G
    cd.move('arepo', xc, 20)
    cd.move('cn', xc, cd.bottom('arepo') + 20)
    cd.move('clock', 20, cd.bottom('ac') + 12)
    y2 = max(cd.bottom('as'), cd.bottom('clock')) + 70
    cd.move('lc', 20, y2)
    cd.move('ls', cd.box('as')['x'], y2)
    cd.move('lun', xc, y2)
    cd.move('fs', xc, cd.bottom('lun') + 25)
    y3 = max(cd.bottom(k) for k in ('lc', 'ls', 'lun', 'fs')) + 70
    cd.move('rec', 20, y3)
    cd.move('lr', cd.box('as')['x'], y3)
    cd.move('ar', xc, y3)
    y4 = max(cd.bottom(k) for k in ('rec', 'lr', 'ar')) + 60
    cd.move('st', 20, y4)
    cd.move('rs', xc, y4)

    cd.rel('ac', 'as', 'dep', '«use»', at=90)
    cd.rel('lc', 'ls', 'dep', '«use»')
    cd.rel('as', 'arepo', 'dep', None, 'r', 'l')
    cd.rel('ls', 'lun', 'dep', 'meal sync')
    cd.rel('ls', 'fs', 'dep', 'files')
    cd.rel('as', 'cn', 'dep', '«create»', 'r', 'l')
    cd.rel('as', 'clock', 'dep', None, 'l', 'r')
    cd.rel('rec', 'lr', 'assoc', 'excused by', 'r', 'l', ma='0..*', mb='0..1')
    cd.rel('lr', 'ar', 'comp', None, 'r', 'l', ma='0..1', mb='1')
    cd.rel('rec', 'st', 'dep', None, 'b', 't')
    cd.rel('ar', 'rs', 'dep', None, 'b', 't')
    cd.render(out('fig_3_4_1_attendance_classes.png'))


if __name__ == '__main__':
    main()
