"""Figure 3.5.5 - Configure a Lunch Service Day sequence (UC-32): serving, cutoff and menu of a day.

Endpoint of LunchController (`PUT /api/lunch/service-days`, Service Staff only) and LunchService. Target design (user,
11/12/2026): when Service Staff move a day's cutoff earlier before it has passed, the Parents of the children
registered for that day are notified (BR-28, MSG339); a later cutoff needs no notice. The cutoff is 06:00-11:00; a day
without its own time uses the school default (08:15).
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Lunch Service Staff')
    page(sd, 'fe', 'Daily Summary & Lock Meals', 'React page')
    ctl(sd, 'api', 'LunchController')
    svc(sd, 'svc', 'LunchService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'select a date, Cấu hình ngày: serving or not, cutoff, menu and remarks (the day or its week)')
    sd.call('fe', 'api', 'PUT /api/lunch/service-days {dates, isServing, cutoffTime, remarks}')
    sd.self_call('api', '[Authorize(Roles = "ServiceStaff")]')
    sd.call('api', 'svc', 'UpsertServiceDaysAsync(userId, dto)')
    sd.call('svc', 'repo', 'service days of the dates; active registrations of those days')
    sd.call('repo', 'db', 'SELECT LunchServiceDays, LunchRegistrations')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'days + registrations')
    with sd.alt('cutoff outside 06:00-11:00, or a date in the past') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('valid')
        sd.call('svc', 'repo', 'INSERT/UPDATE LunchServiceDays (IsServing, CutoffTime, Remarks); audit')
        with sd.opt('a cutoff moved earlier before it has passed (BR-28)'):
            sd.call('svc', 'repo', 'notify the Parents of the registered children (MSG339: old and new time)')
        sd.call('repo', 'db', 'INSERT/UPDATE LunchServiceDays; INSERT Notifications, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(LunchServiceDayConfigDto[])')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.ret('fe', 'u', 'calendar shows the new settings')
    sd.render(out('fig_3_5_5_service_day_seq.png'))


if __name__ == '__main__':
    main()
