"""Figure 3.8.1 - Parent Accounts class diagram (UC-66, UC-67, UC-11)."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('ac', 'AccountRequestsController', 20, 20, 'controller', color='orange',
           ops=['+ GuardiansWithoutAccountPaged(search, page)', '+ Check(guardianIds)',
                '+ Create(CreateParentAccountsDto)', '+ ResendActivation(itemId)', '+ CreatedPaged(search, page)',
                '+ GuardiansWithAccountPaged(search, page)', '+ ChangeParentEmail(ChangeParentEmailDto)'])
    cd.cls('as', 'AccountRequestService', 450, 20, 'service · IAccountRequestService', color='green',
           ops=['+ GetGuardiansWithoutAccountPagedAsync(search)', '+ CheckRowsAsync(guardianIds)',
                '+ CreateParentAccountsAsync(staff, dto)', '+ ResendActivationAsync(user, itemId, dto)',
                '+ GetCreatedAccountsPagedAsync(createdBy?, search)', '+ ChangeParentEmailAsync(staff, dto)'])
    cd.cls('link', 'AccountLinkService', 450, 330, 'service · IAccountLinkService', color='green',
           ops=['+ IssueAsync(user, purpose, newEmail?)', '+ FindUsableAsync(rawToken)',
                '+ SendActivationLinkAsync(user)', '+ SendEmailChangeLinkAsync(user, newEmail)',
                '+ SendEmailChangedNoticeAsync(user, oldEmail, at)'])
    cd.cls('mail', 'IEmailService', 880, 330, 'interface · infrastructure', color='purple',
           ops=['+ SendAsync(to, subject, body)'])
    cd.cls('audit', 'IAuditService', 880, 20, 'interface', color='purple', ops=['+ LogActionAsync(...)'])
    cd.cls('req', 'AccountRequest', 20, 620, 'entity', color='blue',
           attrs=['+ CreatedByUserId: int', '+ Source: AccountRequestSource', '+ SourceReference?', '+ CreatedAt'])
    cd.cls('item', 'AccountRequestItem', 340, 620, 'entity', color='blue',
           attrs=['+ AccountRequestId, GuardianId: int', '+ Email · CheckResult?', '+ Status · Reason?',
                  '+ CreatedUserId: int?'])
    cd.cls('g', 'Guardian', 660, 620, 'entity', color='blue',
           attrs=['+ FullName, Phone, Email', '+ UserId: int? (the account)'])
    cd.cls('tok', 'VerificationToken', 880, 620, 'entity', color='blue',
           attrs=['+ UserId · Purpose', '+ NewEmail? (e-mail change)', '+ TokenHash · ExpiresAt · UsedAt?'])
    cd.cls('u', 'User', 660, 850, 'entity', color='blue',
           attrs=['+ Email · Status: AccountStatus · IsEnabled', '+ MustChangePassword · SessionVersion'])

    G = 90
    cd.move('ac', 20, 20)
    cd.move('as', cd.right('ac') + G, 20)
    cd.move('audit', cd.right('as') + G, 20)
    cd.move('link', cd.box('as')['x'], cd.bottom('as') + 60)
    cd.move('mail', cd.right('link') + G, cd.box('link')['y'])
    y1 = max(cd.bottom('link'), cd.bottom('ac')) + 70
    cd.move('req', 20, y1)
    cd.move('item', cd.right('req') + G, y1)
    cd.move('g', cd.right('item') + G, y1)
    cd.move('tok', cd.right('g') + G, y1)
    y2 = cd.bottom('item') + 70
    cd.move('u', cd.box('g')['x'], y2)

    cd.rel('ac', 'as', 'dep', '«use»', at=70)
    cd.rel('as', 'link', 'dep', '«use»', 'b', 't')
    cd.rel('as', 'audit', 'dep', None, 'r', 'l', at=70)
    cd.rel('link', 'mail', 'dep', None, 'r', 'l')
    cd.rel('req', 'item', 'comp', None, 'r', 'l', ma='1', mb='1..*')
    cd.rel('item', 'g', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('g', 'u', 'assoc', 'account', 'b', 't', ma='0..1', mb='0..1')
    cd.rel('tok', 'u', 'assoc', None, 'b', 'r', ma='0..*', mb='1')
    cd.render(out('fig_3_8_1_parent_accounts_classes.png'))


if __name__ == '__main__':
    main()
