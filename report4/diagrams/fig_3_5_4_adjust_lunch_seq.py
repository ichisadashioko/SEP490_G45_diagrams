"""Figure 3.5.4 - Adjust Lunch Registration sequence (UC-34): restore a meal and lock the day."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Lunch Service Staff')
    page(sd, 'fe', 'MealHeadcountPage', 'live board')
    ctl(sd, 'api', 'LunchController')
    svc(sd, 'svc', 'LunchService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'student on leave is at school: restore meal with a reason')
    sd.call('fe', 'api', 'POST /api/lunch/restore-meal {studentId, date, reason}')
    sd.call('api', 'svc', 'RestoreMealForStudentAsync(studentId, date, reason)')
    sd.call('svc', 'repo', 'registration of the student for the date')
    sd.call('repo', 'db', 'SELECT LunchRegistrations WHERE StudentId, Date')
    sd.ret('db', 'repo', 'row?')
    sd.ret('repo', 'svc', 'LunchRegistration?')
    with sd.alt('no cancelled registration') as a:
        sd.ret('svc', 'api', 'Ok(false, "nothing to restore")')
        a.else_('cancelled registration found')
        sd.self_call('svc', 'IsActive = true; clear cancellation fields; Remarks = reason + time')
        sd.call('svc', 'repo', 'SaveChanges (+ audit with reason, BR-31)')
        sd.call('repo', 'db', 'UPDATE LunchRegistrations')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(true)')
    sd.ret('api', 'fe', '200 OK')
    sd.call('u', 'fe', 'Chốt suất ăn (after the 08:30 cutoff)')
    sd.call('fe', 'api', 'POST /api/lunch/lock-day {date, notes}')
    sd.call('api', 'svc', 'LockDailyMealAsync(dto)')
    sd.call('svc', 'repo', 'LunchServiceDay for the date (create if missing)')
    sd.self_call('svc', 'IsLocked = true, LockedAt = now, Remarks = notes')
    sd.call('repo', 'db', 'INSERT/UPDATE LunchServiceDays')
    sd.ret('db', 'repo', 'ok')
    sd.ret('repo', 'svc', 'saved')
    sd.ret('svc', 'api', 'Ok(true, "… giờ chốt 08:30")')
    sd.ret('api', 'fe', '200 OK')
    sd.ret('fe', 'u', 'board shows the locked count')
    sd.render(out('fig_3_5_4_adjust_lunch_seq.png'))


if __name__ == '__main__':
    main()
