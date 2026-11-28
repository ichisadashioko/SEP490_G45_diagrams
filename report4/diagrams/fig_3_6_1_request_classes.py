"""Figure 3.6.1 - Administrative Requests class diagram (shared request workflow, mostly planned)."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('rc', 'RequestsController', 20, 20, 'controller', color='orange',
           ops=['+ SubmitClassTransfer(ClassTransferRequestDto)', '+ SubmitDocumentRequest(DocumentIssuanceRequestDto)',
                '+ GetRequests(filter) · GetRequest(id)', '+ Review(id, ProcessRequestDto)',
                '+ ApplyTransfer(id) · IssueDocument(id, file)', '+ Cancel(id)'])
    cd.cls('eng', 'RequestWorkflowEngine', 470, 20, 'service · IRequestWorkflowEngine', color='green',
           ops=['+ SubmitClassTransferRequestAsync(user, dto)', '+ SubmitDocumentRequestAsync(user, dto)',
                '+ ProcessRequestAsync(id, reviewer, dto)', '+ ApplyClassTransferAsync(id, actor) ',
                '+ IssueDocumentAsync(id, file, actor) ', '+ CancelRequestAsync(id, parent) ',
                '- ChangeStatus(request, to, actor, note) '])
    cd.cls('notif', 'Notification', 900, 20, 'entity', color='blue',
           attrs=['+ UserId, Title, Content', '+ Type, LinkUrl, ReferenceKey', '+ IsRead: bool'])
    cd.cls('audit', 'IAuditService', 900, 170, 'interface', color='purple', ops=['+ LogActionAsync(...)'])
    cd.cls('ar', 'AdministrativeRequest', 470, 330, 'entity', color='blue',
           attrs=['+ Id: int · RequestNumber: string', '+ RequesterUserId · StudentId?',
                  '+ RequestType: Leave | ClassTransfer | Document', '+ Status: RequestStatus',
                  '+ SubmissionDate · ProcessedDate?', '+ ReviewerUserId? · ReviewerNotes?'])
    cd.cls('lr', 'LeaveRequest', 20, 560, 'entity', color='blue',
           attrs=['+ StartDate, EndDate, Session', '+ KeepLunchService, Reason'])
    cd.cls('ct', 'ClassTransferDetail', 290, 560, 'entity', color='blue',
           attrs=['+ FromClassId, ToClassId: int', '+ TransferReason: string'])
    cd.cls('dr', 'DocumentRequestDetail', 560, 560, 'entity', color='blue',
           attrs=['+ DocumentType: string', '+ NumberOfCopies: int', '+ Purpose · IssuedDate?'])
    cd.cls('gl', 'GuardianLinkDetail', 830, 560, 'entity', color='blue',
           attrs=['+ StudentCode, Relationship', '+ AutoVerificationPassed'])
    cd.cls('hist', 'RequestStatusHistory', 900, 300, 'entity', color='teal',
           attrs=['+ RequestId, FromStatus, ToStatus', '+ ActorUserId, Note, ChangedAt'])
    cd.cls('att', 'RequestAttachment', 20, 330, 'entity', color='teal',
           attrs=['+ RequestId, FileName, StoredPath', '+ ContentType, Size, UploadedBy'])
    cd.cls('doc', 'IssuedDocument', 290, 760, 'entity', color='teal',
           attrs=['+ RequestId, IssueDate, IssuerUserId', '+ ReferenceNumber, StoredPath'])
    cd.cls('rs', 'RequestStatus', 620, 760, 'enumeration', color='gray',
           attrs=['Submitted · UnderReview · Approved', 'Rejected · Cancelled · (Completed)'])


    # AdministrativeRequest in the middle: the workflow engine above it, the four detail entities below
    # (comp), planned entities on its left (attachments) and right (history, status enum)
    G = 90
    ar = cd.box('ar')
    ar['w'] = 560                                    # wide enough for three detail boxes below it
    cd.move('rc', 20, 20)
    xr = cd.right('rc') + G
    cd.move('eng', xr, 20)
    cd.move('notif', cd.right('eng') + G, 20)
    cd.move('audit', cd.right('eng') + G, cd.bottom('notif') + 20)
    y1 = max(cd.bottom('eng'), cd.bottom('audit'), cd.bottom('rc')) + 70
    cd.move('ar', xr, y1)
    axr = cd.right('ar')
    cd.move('att', 20, y1)
    cd.move('hist', axr + G, y1)
    cd.move('lr', 20, cd.bottom('att') + 20)
    cd.move('rs', axr + G, cd.bottom('hist') + 20)
    y2 = cd.bottom('ar') + 70
    cd.move('ct', xr - 60, y2)
    cd.move('dr', cd.right('ct') + 30, y2)
    cd.move('gl', cd.right('dr') + 30, y2)
    cd.move('doc', cd.box('dr')['x'], cd.bottom('dr') + 90)

    cd.rel('rc', 'eng', 'dep', '«use»', at=70)
    cd.rel('eng', 'ar', 'dep', 'manages', 'b', 't')
    cd.rel('eng', 'notif', 'dep', '«create»', 'r', 'l')
    cd.rel('eng', 'audit', 'dep', None, 'r', 'l')
    cd.rel('ar', 'lr', 'comp', None, 'l', 'r', mb='0..1')
    cd.rel('ar', 'ct', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'dr', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'gl', 'comp', None, 'b', 't', mb='0..1')
    cd.rel('ar', 'hist', 'comp', None, 'r', 'l', mb='0..*')
    cd.rel('ar', 'att', 'comp', None, 'l', 'r', mb='0..*')
    cd.rel('dr', 'doc', 'assoc', 'issued as', 'b', 't', ma='1', mb='0..1')
    cd.rel('ar', 'rs', 'dep', None, 'r', 'l')
    cd.render(out('fig_3_6_1_request_classes.png'))


if __name__ == '__main__':
    main()
