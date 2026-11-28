"""Figure 3.5.2 - Register child for lunch / cancel a lunch day (UC-29, UC-30). Planned."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Parent')
    page(sd, 'fe', 'Lunch registration page', 'React page')
    ctl(sd, 'api', 'LunchController')
    svc(sd, 'svc', 'LunchService')
    repo(sd, 'repo', 'LunchRepository', 'IUnitOfWork.Lunch')
    db(sd)
    sd.call('u', 'fe', 'choose child and month, confirm registration')
    sd.call('fe', 'api', 'POST /api/lunch/registrations {studentId, month}')
    sd.call('api', 'svc', 'RegisterLunchAsync(parentUserId, dto)')
    sd.call('svc', 'repo', 'IsGuardianOf; open LunchServiceDays of the month; existing registrations')
    sd.call('repo', 'db', 'SELECT StudentGuardians, LunchServiceDays, LunchRegistrations')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'data')
    with sd.alt('child not linked') as a:
        sd.ret('svc', 'api', 'Fail(MSG10)')
        a.else_('no open service day (BR-27, BR-30)')
        sd.ret('svc', 'api', 'Fail(MSG28)')
        a.else_('first day already past its cutoff (BR-28)')
        sd.ret('svc', 'api', 'Fail(MSG27)')
        a.else_('already registered for the days (BR-29)')
        sd.ret('svc', 'api', 'Ok(MSG29) – nothing added')
        a.else_('valid')
        sd.call('svc', 'repo', 'add one active LunchRegistration per open day (unique StudentId + Date)')
        sd.call('repo', 'db', 'INSERT LunchRegistrations')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG25)')
    sd.ret('api', 'fe', '200 OK / 400 / 403')
    sd.call('u', 'fe', 'cancel one day in the lunch calendar')
    sd.call('fe', 'api', 'POST /api/lunch/registrations/{studentId}/{date}/cancel')
    sd.call('api', 'svc', 'CancelLunchDayAsync(parentUserId, studentId, date)')
    with sd.alt('now ≥ date + School:LunchCutoffTime (08:30)') as b:
        sd.ret('svc', 'api', 'Fail(MSG27)')
        b.else_('before cutoff')
        sd.call('svc', 'repo', 'IsActive = false, CancellationSource = Parent, CancelledAt, CancelledBy')
        sd.call('repo', 'db', 'UPDATE LunchRegistrations')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG26)')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.ret('fe', 'u', 'toast "Đã hủy đăng ký ăn trưa." or "Đã quá thời hạn …"')
    sd.render(out('fig_3_5_2_register_lunch_seq.png'))


if __name__ == '__main__':
    main()
