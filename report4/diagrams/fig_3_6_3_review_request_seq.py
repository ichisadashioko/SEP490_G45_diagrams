"""Figure 3.6.3 - Review, approve and issue administrative requests (UC-37, UC-38, UC-41, UC-42).

Endpoints and engine methods of RequestsController / RequestWorkflowEngine (main 9a310dc, 10/12/2026). Target design of
the SRS (user, 11/12/2026): every status change writes a RequestStatusHistory row with actor, time and note (BR-35,
UC-43) besides the audit entry; a file goes into RequestAttachments and an issued document into IssuedDocuments
(BR-40, UC-42). The app does not have these three tables yet. Messages are those of the use cases (Report 3,
Section 4.2); MSG31 to MSG33 are retired.
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def save_status_change(sd, what, extra_tables=''):
    """The engine saves a status change: request row, status history row, audit entry and the notification.

    extra_tables: further tables the same save inserts into, e.g. 'RequestAttachments, ' (ends with ', ').
    """
    sd.call('eng', 'repo', what)
    sd.call('repo', 'db', 'UPDATE AdministrativeRequests; INSERT ' + extra_tables
            + 'RequestStatusHistories, AuditLogs, Notifications')
    sd.ret('db', 'repo', 'ok')
    sd.ret('repo', 'eng', 'saved')


def main():
    sd = new()
    sd.actor('o', 'Office Staff')
    sd.actor('b', 'School Board')
    page(sd, 'fe', 'Request pages', 'React pages')
    ctl(sd, 'api', 'RequestsController')
    svc(sd, 'eng', 'RequestWorkflowEngine')
    repo(sd, 'repo')
    db(sd)
    sd.call('o', 'fe', 'open a Submitted request')
    sd.call('fe', 'api', 'GET /api/requests/office/paged · GET /api/requests/{id}')
    sd.call('api', 'eng', 'GetOfficeStaffRequestsPagedAsync · GetRequestDetailAsync')
    sd.call('eng', 'repo', 'request with its detail row')
    sd.call('repo', 'db', 'SELECT AdministrativeRequests + detail table')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'eng', 'request')
    sd.ret('eng', 'api', 'Ok(request)')
    sd.ret('api', 'fe', '200 OK')
    sd.call('o', 'fe', 'choose the action and enter the note')
    with sd.alt('the status does not allow the action') as a:
        sd.call('fe', 'api', 'POST …/{id}/{action}')
        sd.call('api', 'eng', 'action method')
        sd.ret('eng', 'api', 'Fail(MSG09)')
        a.else_('ask the parent for more information (UC-37, UC-41)')
        sd.call('fe', 'api', 'POST …/{id}/request-amendment {note}')
        sd.call('api', 'eng', 'RequestAmendmentAsync(id, staffId, dto)')
        save_status_change(sd, 'Status = NeedMoreInfo; notify the parent (MSG223)')
        sd.ret('eng', 'api', 'Ok(MSG222)')
        a.else_('endorse a transfer or a document to the School Board')
        sd.call('fe', 'api', 'POST …/{id}/endorse-transfer · …/endorse-document {note, file}')
        sd.call('api', 'eng', 'EndorseTransferAsync · EndorseDocumentAsync')
        save_status_change(sd, 'file → RequestAttachments; Status = UnderReview; notify the School Board (MSG219)',
                           'RequestAttachments, ')
        sd.ret('eng', 'api', 'Ok(MSG220 / MSG263)')
        a.else_('issue a routine document directly (UC-42)')
        sd.call('fe', 'api', 'POST …/{id}/direct-issue (stamped file)')
        sd.call('api', 'eng', 'DirectIssueDocumentAsync(id, staffId, dto)')
        sd.self_call('eng', 'IFileStorageService.SaveFileAsync(file)')
        save_status_change(sd, 'file → RequestAttachments; IssuedDocuments row: number, issue date, issuer (BR-40); '
                               'Status = Completed; notify the parent', 'RequestAttachments, IssuedDocuments, ')
        sd.ret('eng', 'api', 'Ok(MSG36)')
        a.else_('reject with a reason')
        sd.call('fe', 'api', 'POST …/{id}/staff-reject {reason}')
        sd.call('api', 'eng', 'StaffRejectRequestAsync(id, staffId, dto)')
        save_status_change(sd, 'Status = Rejected; notify the parent (MSG226)')
        sd.ret('eng', 'api', 'Ok(MSG225)')
    sd.ret('api', 'fe', '200 OK / 400 / 409')
    sd.call('b', 'fe', 'decide an endorsed request (UC-38, BR-41)')
    sd.call('fe', 'api', 'POST /api/requests/{id}/board-decision {decision, note, file}')
    sd.call('api', 'eng', 'ProcessBoardDecisionAsync(id, boardUserId, dto)')
    save_status_change(sd, 'Approved / Rejected / ReturnedToStaff; notify the parent and Office Staff')
    sd.ret('eng', 'api', 'Ok(MSG235 / MSG238 / MSG236 / MSG240)')
    sd.ret('api', 'fe', '200 OK')
    sd.render(out('fig_3_6_3_review_request_seq.png'))


if __name__ == '__main__':
    main()
