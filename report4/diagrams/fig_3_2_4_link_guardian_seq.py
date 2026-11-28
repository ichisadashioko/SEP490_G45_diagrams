"""Figure 3.2.4 - Link Guardian to Student sequence (UC-10): parent request, auto check, Office Staff review."""
from common import out
from seq_common import new, page, ctl, svc, repo, db, db


def main():
    sd = new()
    sd.actor('p', 'Parent')
    sd.actor('o', 'Office Staff')
    page(sd, 'fe', 'LinkChildModal / LinkRequestsPage', 'React')
    ctl(sd, 'api', 'GuardiansController')
    svc(sd, 'svc', 'GuardianService')
    repo(sd, 'repo')
    db(sd)
    sd.call('p', 'fe', 'enter student code, date of birth, relationship, phone / ID card')
    sd.call('fe', 'api', 'POST /api/guardians/link-requests {SubmitChildLinkDto}')
    sd.call('api', 'svc', 'SubmitChildLinkRequestAsync(parentUserId, dto)')
    sd.call('svc', 'repo', 'find student by code with current guardians')
    sd.call('repo', 'db', 'SELECT Students, StudentGuardians, Guardians WHERE StudentCode = @code')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'student?')
    with sd.alt('student not found') as a:
        sd.ret('svc', 'api', 'Fail(MSG11)')
        a.else_('already linked')
        sd.ret('svc', 'api', 'Ok(MSG13)')
        a.else_('new link')
        sd.self_call('svc', 'autoVerified = DOB matches AND phone or ID card matches a guardian on record')
        sd.call('svc', 'repo', 'add AdministrativeRequest (Approved if auto, else UnderReview) + '
                               'GuardianLinkDetail')
        with sd.opt('autoVerified'):
            sd.call('svc', 'repo', 'add StudentGuardian (primary) + notification to parent')
        sd.call('repo', 'db', 'INSERT AdministrativeRequests, GuardianLinkDetails (+ StudentGuardians, Notifications)')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(ChildLinkRequestResultDto)')
    sd.ret('api', 'fe', '200 OK (status Approved / UnderReview)')
    sd.ret('fe', 'p', 'show request status')
    sd.call('o', 'fe', 'open link requests (status = UnderReview)')
    sd.call('fe', 'api', 'GET /api/guardians/link-requests?status=…')
    sd.ret('api', 'fe', 'requests with verification details')
    sd.call('o', 'fe', 'approve or reject with note')
    sd.call('fe', 'api', 'POST /api/guardians/link-requests/{id}/verify {isApproved, notes}')
    sd.call('api', 'svc', 'VerifyChildLinkRequestAsync(id, reviewerId, dto)')
    with sd.alt('request already processed') as b:
        sd.ret('svc', 'api', 'Fail(MSG09)')
        b.else_('approve')
        sd.call('svc', 'repo', 'status Approved; add StudentGuardian; notify parent')
        sd.call('repo', 'db', 'UPDATE AdministrativeRequests; INSERT StudentGuardians, Notifications')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG13)')
        b.else_('reject')
        sd.call('svc', 'repo', 'status Rejected; notify parent with the reason')
        sd.call('repo', 'db', 'UPDATE AdministrativeRequests; INSERT Notifications')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok')
    sd.ret('api', 'fe', '200 OK / 409')
    sd.ret('fe', 'o', 'toast "Đã cập nhật liên kết phụ huynh/người giám hộ."')
    sd.render(out('fig_3_2_4_link_guardian_seq.png'))


if __name__ == '__main__':
    main()
