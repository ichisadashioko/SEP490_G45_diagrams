"""Figure 3.6.1 - Administrative Requests class diagram (shared request workflow).

Target design of the SRS (user, 11/12/2026: Report 4 follows the SRS): every status change is recorded in
RequestStatusHistory (BR-35, UC-43), the files of a request in RequestAttachment and an issued school document in
IssuedDocument (BR-40, UC-42), the three planned entities of the SRS entity table (1.4.6). The audit log keeps
recording the actions (BR-11), but the history is not read from it. The app does not have the three tables yet.
"""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('rc', 'RequestsController', 20, 20, 'controller', color='orange',
           ops=['+ SubmitClassTransfer · SubmitDocument · SubmitOther', '+ GetMyRequests · GetRequest · GetHistory',
                '+ Resubmit(id) · Cancel(id)', '+ RequestAmendment · StaffReject',
                '+ EndorseTransfer · EndorseDocument · DirectIssue', '+ ExecuteTransfer(id)',
                '+ GetBoard · BoardDecision(id, dto)', '+ GetStatistics()'])
    cd.cls('eng', 'RequestWorkflowEngine', 470, 20, 'service · IRequestWorkflowEngine', color='green',
           ops=['+ SubmitClassTransferRequestAsync(user, dto)', '+ SubmitDocumentRequestAsync(user, dto)',
                '+ RequestAmendmentAsync · StaffRejectRequestAsync', '+ EndorseTransferAsync · EndorseDocumentAsync',
                '+ DirectIssueDocumentAsync(id, staff, dto)', '+ ProcessBoardDecisionAsync(id, board, dto)',
                '+ ExecuteClassTransferAsync(id, staff)', '+ CancelRequestAsync · ResubmitRequestAsync',
                '+ GetRequestHistoryAsync(id, user)'])
    cd.cls('notif', 'Notification', 900, 20, 'entity', color='blue',
           attrs=['+ UserId, Title, Content', '+ Type, LinkUrl, ReferenceKey', '+ IsRead: bool'])
    cd.cls('audit', 'IAuditService', 900, 170, 'interface', color='purple',
           ops=['+ LogActionAsync(...)'])
    cd.cls('ar', 'AdministrativeRequest', 470, 330, 'entity', color='blue',
           attrs=['+ RequestNumber · RequesterUserId · StudentId?', '+ RequestType: Leave | ClassTransfer | Document | Other',
                  '+ Status: RequestStatus', '+ SubmissionDate · ProcessedDate?',
                  '+ ReviewerUserId? · ReviewerNotes?', '+ RequiresAmendment · AmendmentNotes?',
                  '+ SchoolBoardNotes? · SchoolBoardApprovedAt?', '+ AttachmentUrl?'])
    cd.cls('lr', 'LeaveRequest', 20, 560, 'entity', color='blue',
           attrs=['+ StartDate, EndDate, Session', '+ KeepLunchService, Reason'])
    cd.cls('ct', 'ClassTransferDetail', 290, 560, 'entity', color='blue',
           attrs=['+ FromClassId, ToClassId: int', '+ TransferReason · EffectiveDate?', '+ StaffRecommendation?',
                  '+ IsExecuted · ExecutedAt?'])
    cd.cls('dr', 'DocumentRequestDetail', 600, 560, 'entity', color='blue',
           attrs=['+ DocumentType · NumberOfCopies · Purpose', '+ StaffEndorsement?', '+ IssuedDocumentUrl?',
                  '+ CertificateNumber? · IssuedDate?'])
    cd.cls('hist', 'RequestStatusHistory', 0, 0, 'entity', color='blue',
           attrs=['+ FromStatus? · ToStatus: RequestStatus', '+ ActorUserId · Note?', '+ ChangedAt'])
    cd.cls('att', 'RequestAttachment', 0, 0, 'entity', color='blue',
           attrs=['+ FileName · StorageKey', '+ ContentType · FileSizeBytes', '+ UploadedByUserId · UploadedAt'])
    cd.cls('doc', 'IssuedDocument', 0, 0, 'entity', color='blue',
           attrs=['+ CertificateNumber · IssuedDate', '+ DigitalSignatureInfo?', '+ IssuedByUserId',
                  '+ RequestAttachmentId?'])
    cd.cls('rs', 'RequestStatus', 900, 330, 'enumeration', color='gray',
           attrs=['Submitted · UnderReview · Approved', 'Rejected · Cancelled · Completed', 'NeedMoreInfo · ReturnedToStaff'])

    G = 90
    ar = cd.box('ar')
    ar['w'] = 560
    cd.move('rc', 20, 20)
    xr = cd.right('rc') + G
    cd.move('eng', xr, 20)
    cd.move('notif', cd.right('eng') + G, 20)
    cd.move('audit', cd.right('eng') + G, cd.bottom('notif') + 20)
    # The enumeration sits in the top row, above the right end of AdministrativeRequest.
    cd.move('rs', cd.right('notif') + G, 20)
    y1 = max(cd.bottom('eng'), cd.bottom('audit'), cd.bottom('rc'), cd.bottom('rs')) + 70
    cd.move('ar', xr, y1)
    cd.move('lr', 20, y1)
    # The four parts of a request in one row under it; AdministrativeRequest spans the whole row, so each
    # composition is one straight vertical line.
    y2 = cd.bottom('ar') + 70
    cd.move('ct', xr, y2)
    cd.move('dr', cd.right('ct') + 40, y2)
    cd.move('hist', cd.right('dr') + 40, y2)
    cd.move('att', cd.right('hist') + 40, y2)
    ar['w'] = cd.right('att') - xr
    y3 = max(cd.bottom('dr'), cd.bottom('hist'), cd.bottom('att')) + 70
    cd.move('doc', cd.box('dr')['x'], y3)

    cd.rel('rc', 'eng', 'dep', '«use»', at=70)
    cd.rel('eng', 'ar', 'dep', 'manages', 'b', 't')
    cd.rel('eng', 'notif', 'dep', '«create»', 'r', 'l')
    cd.rel('eng', 'audit', 'dep', None, 'r', 'l')
    cd.rel('ar', 'lr', 'comp', None, 'l', 'r', mb='0..1')
    cd.rel('ar', 'ct', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'dr', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'rs', 'dep', None, 't', 'b')
    cd.rel('ar', 'hist', 'comp', None, 'b', 't', mb='0..*')
    cd.rel('ar', 'att', 'comp', None, 'b', 't', mb='0..*')
    cd.rel('dr', 'doc', 'assoc', None, 'b', 't', mb='0..1')
    cd.rel('doc', 'att', 'assoc', None, 'r', 'b', mb='0..1')
    cd.render(out('fig_3_6_1_request_classes.png'))


if __name__ == '__main__':
    main()
