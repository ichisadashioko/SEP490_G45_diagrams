"""Figure 3.4.5 - Submit Leave or Absence Request (UC-23). The attachment upload is shown as it must be built:
controller -> service -> IFileStorageService (implemented, IMP-02 done)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Parent')
    page(sd, 'fe', 'LeaveRequestPage')
    ctl(sd, 'api', 'LeaveRequestsController')
    svc(sd, 'svc', 'LeaveRequestService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'choose child, dates, session, reason, keep lunch?, optional file')
    with sd.opt('attachment chosen'):
        sd.call('fe', 'api', 'POST /api/leaverequests/upload-attachment (multipart)')
        sd.call('api', 'svc', 'UploadAttachmentAsync(file)')
        with sd.alt('empty, > 10 MB or type not allowed (BR-50)') as a:
            sd.ret('svc', 'api', 'Fail(MSG41)')
            sd.ret('api', 'fe', '400 (MSG41)')
            a.else_('valid file')
            sd.self_call('svc', 'IFileStorageService.SaveFileAsync(stream, name, "attachments") → relative '
                                'path (GUID prefix)')
            sd.ret('svc', 'api', 'Ok(savedPath)')
            sd.ret('api', 'fe', '200 OK {savedPath}')
    sd.call('fe', 'api', 'POST /api/leaverequests {studentId, startDate, endDate, session, '
                         'keepLunchService, reason, doctorNoteAttachmentUrl}')
    sd.call('api', 'svc', 'SubmitLeaveRequestAsync(parentUserId, dto)')
    sd.call('svc', 'repo', 'guardian of the parent with linked students')
    sd.call('repo', 'db', 'SELECT Guardians, StudentGuardians, AdministrativeRequests (overlap check)')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'guardian')
    with sd.alt('child not linked to the parent (BR-06, BR-34)') as b:
        sd.ret('svc', 'api', 'Fail(MSG10)')
        b.else_('dates invalid or overlap an active request (BR-24)')
        sd.ret('svc', 'api', 'Fail(MSG24)')
        b.else_('valid')
        sd.call('svc', 'repo', 'add AdministrativeRequest (LR-yyyyMMdd-xxxxxx, Submitted) + LeaveRequest')
        sd.call('svc', 'repo', 'notify the homeroom teacher of the current class')
        sd.call('repo', 'db', 'INSERT AdministrativeRequests, LeaveRequests, Notifications')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(LeaveRequestItemDto, MSG21)')
    sd.ret('api', 'fe', '200 OK / 400 / 403')
    sd.ret('fe', 'u', 'toast "Đã gửi đơn xin nghỉ/vắng học."')
    sd.render(out('fig_3_4_5_submit_leave_seq.png'))


if __name__ == '__main__':
    main()
