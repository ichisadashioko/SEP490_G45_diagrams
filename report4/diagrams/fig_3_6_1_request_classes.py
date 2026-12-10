"""Figure 3.6.1 - Administrative Requests class diagram (shared request workflow, as built)."""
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
           ops=['+ LogActionAsync(...)', '  (the history of a request is read from it)'])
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
    y1 = max(cd.bottom('eng'), cd.bottom('audit'), cd.bottom('rc')) + 70
    cd.move('ar', xr, y1)
    cd.move('rs', cd.right('ar') + G, y1)
    cd.move('lr', 20, y1)
    y2 = cd.bottom('ar') + 70
    cd.move('ct', xr, y2)
    cd.move('dr', cd.right('ct') + 40, y2)

    cd.rel('rc', 'eng', 'dep', '«use»', at=70)
    cd.rel('eng', 'ar', 'dep', 'manages', 'b', 't')
    cd.rel('eng', 'notif', 'dep', '«create»', 'r', 'l')
    cd.rel('eng', 'audit', 'dep', None, 'r', 'l')
    cd.rel('ar', 'lr', 'comp', None, 'l', 'r', mb='0..1')
    cd.rel('ar', 'ct', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'dr', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'rs', 'dep', None, 'r', 'l')
    cd.render(out('fig_3_6_1_request_classes.png'))


if __name__ == '__main__':
    main()
