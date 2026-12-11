"""Figure 3.8.3 - Change the e-mail address of a Parent account (UC-11 A2, BR-64, BR-69, OVR-21, OVR-63).

Office Staff change the address with no review; the link goes to the new address; when it is used the old address is
told (MSG340). Methods of AccountRequestService, AuthService and AccountLinkService at main 9a310dc (10/12/2026).
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db, infra


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    sd.actor('h', 'Holder of the new address')
    page(sd, 'fe', 'AccountRequestsPage · ConfirmEmailChangePage', 'React pages')
    ctl(sd, 'api', 'AccountRequests · Auth', 'API controllers')
    svc(sd, 'svc', 'AccountRequestService · AuthService', 'services')
    repo(sd, 'repo')
    db(sd)
    infra(sd, 'mail', 'EmailService', 'MailKit')
    sd.call('u', 'fe', 'confirm the identity outside SAWP, enter the new address')
    sd.call('fe', 'api', 'POST /api/account-requests/email-change {guardianId, newEmail}')
    sd.call('api', 'svc', 'ChangeParentEmailAsync(staffId, dto)')
    sd.call('svc', 'repo', 'guardian record, its account, enabled accounts with the new address')
    sd.call('repo', 'db', 'SELECT Guardians, Users')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'data')
    with sd.alt('no account, same address, or address used (BR-64, BR-68)') as a:
        sd.ret('svc', 'api', 'Fail(MSG01 with the reason)')
        a.else_('valid')
        sd.call('svc', 'repo', 'VerificationToken (e-mail change, NewEmail); audit')
        sd.call('repo', 'db', 'INSERT VerificationTokens, AuditLogs')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'token')
        sd.call('svc', 'mail', 'confirmation link to the new address')
        sd.ret('mail', 'svc', 'sent (or MSG59)')
        sd.ret('svc', 'api', 'Ok: link sent to the new address')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.call('h', 'fe', 'open the link, confirm')
    sd.call('fe', 'api', 'POST /api/auth/confirm-email-change {token}')
    sd.call('api', 'svc', 'ConfirmEmailChangeAsync(token)')
    sd.call('svc', 'repo', 'Users.Email and Guardians.Email = new; end every open link; audit')
    sd.call('repo', 'db', 'UPDATE Users, Guardians, VerificationTokens; INSERT AuditLogs')
    sd.ret('db', 'repo', 'committed')
    sd.ret('repo', 'svc', 'saved')
    sd.call('svc', 'mail', 'notice to the old address (MSG340): no link, no new address')
    sd.ret('mail', 'svc', 'sent or failed: the change stands, the result is audit-logged')
    sd.ret('svc', 'api', 'Ok')
    sd.ret('api', 'fe', '200 OK / 400 (MSG57)')
    sd.ret('fe', 'h', 'the new address is the sign-in name')
    sd.render(out('fig_3_8_3_change_email_seq.png'))


if __name__ == '__main__':
    main()
