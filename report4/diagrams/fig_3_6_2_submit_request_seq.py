"""Figure 3.6.2 - Submit class transfer or school document request (UC-36, UC-40).

Target design of the SRS (user, 11/12/2026): the supporting files go into RequestAttachments and the first status
history entry (→ Submitted) into RequestStatusHistories (BR-35), besides the audit entry. The app has neither table yet.
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Parent')
    page(sd, 'fe', 'Requests page', 'React page')
    ctl(sd, 'api', 'RequestsController')
    svc(sd, 'eng', 'RequestWorkflowEngine')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'choose child, request type, fill details (+ attachments)')
    sd.call('fe', 'api', 'POST /api/requests/class-transfer {studentId, toClassId, reason} · …/document '
                         '{studentId, documentType, copies, purpose} · …/other {studentId, title, content}')
    sd.call('api', 'eng', 'SubmitClassTransferRequestAsync / SubmitDocumentRequestAsync / SubmitOtherRequestAsync')
    sd.call('eng', 'repo', 'IsGuardianOf(student, user); current class; open requests of the same type')
    sd.call('repo', 'db', 'SELECT StudentGuardians, ClassAssignments, AdministrativeRequests')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'eng', 'checks')
    with sd.alt('child not linked (BR-34)') as a:
        sd.ret('eng', 'api', 'Fail(MSG10)')
        a.else_('missing / invalid fields (BR-39)')
        sd.ret('eng', 'api', 'Fail(MSG01)')
        a.else_('valid')
        sd.call('eng', 'repo', 'BeginTransaction; AdministrativeRequest (RequestNumber, Submitted) + '
                               'ClassTransferDetail or DocumentRequestDetail + RequestAttachments')
        sd.call('eng', 'repo', 'status history (→ Submitted, BR-35); audit entry; notify Office Staff (BR-42); Commit')
        sd.call('repo', 'db', 'INSERT …')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'eng', 'request id')
        sd.ret('eng', 'api', 'Ok(requestNumber, MSG30)')
    sd.ret('api', 'fe', '200 OK / 400 / 403')
    sd.ret('fe', 'u', 'toast "Đã gửi yêu cầu hành chính."')
    sd.render(out('fig_3_6_2_submit_request_seq.png'))


if __name__ == '__main__':
    main()
