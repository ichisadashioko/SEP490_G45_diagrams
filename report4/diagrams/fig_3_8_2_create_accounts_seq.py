"""Figure 3.8.2 - Create Parent accounts from guardian records (UC-67, OVR-25 as decided: created at once)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db, infra


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'AccountRequestsPage', 'React page')
    ctl(sd, 'api', 'AccountRequestsController')
    svc(sd, 'svc', 'AccountRequestService')
    repo(sd, 'repo')
    db(sd)
    infra(sd, 'mail', 'EmailService', 'MailKit · activation link')
    sd.call('u', 'fe', 'select guardians without an account')
    sd.call('fe', 'api', 'GET /api/account-requests/guardians-without-account/paged · POST …/check {guardianIds}')
    sd.call('api', 'svc', 'GetGuardiansWithoutAccountAsync · CheckRowsAsync(guardianIds)')
    sd.call('svc', 'repo', 'guardians, their students, e-mail addresses in use by enabled accounts')
    sd.call('repo', 'db', 'SELECT Guardians, StudentGuardians, Users')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'data')
    sd.ret('svc', 'api', 'per row: ready, or the reason')
    sd.ret('api', 'fe', '200 OK (no e-mail, address taken, no managed child, duplicate)')
    sd.call('u', 'fe', 'check each address against the enrolment form, confirm (MSG325)')
    sd.call('fe', 'api', 'POST /api/account-requests {guardianIds}')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff")]')
    sd.call('api', 'svc', 'CreateParentAccountsAsync(userId, dto)')
    with sd.loop('each valid row, on its own (BR-67)'):
        sd.call('svc', 'repo', 'Users (Parent role, Pending Activation, enabled, BR-73) + Guardian.UserId; creation row; token; audit')
        sd.call('repo', 'db', 'INSERT Users, UserRoles, AccountRequestItems, VerificationTokens, AuditLogs; UPDATE Guardians')
        sd.ret('db', 'repo', 'committed')
        sd.call('svc', 'mail', 'send the activation link (UC-66)')
        sd.ret('mail', 'svc', 'sent, or failed: account stays, link resent later (MSG292)')
    sd.ret('svc', 'api', 'Ok(CreateParentAccountsResultDto)')
    sd.ret('api', 'fe', '200 OK')
    sd.ret('fe', 'u', 'per row: created, or refused (MSG291)')
    sd.render(out('fig_3_8_2_create_accounts_seq.png'))


if __name__ == '__main__':
    main()
