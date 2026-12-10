"""Figure 3.5.3 - View Daily Meal List and Count sequence (UC-33)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Lunch Service Staff')
    page(sd, 'fe', 'MealHeadcountPage')
    ctl(sd, 'api', 'LunchController')
    svc(sd, 'svc', 'LunchService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open Báo cáo suất ăn Bếp (date = today)')
    sd.call('fe', 'api', 'GET /api/lunch/headcount?date=')
    sd.self_call('api', '[Authorize(Roles = "ServiceStaff,OfficeStaff,SchoolBoard,Admin")]')
    sd.call('api', 'svc', 'GetMealHeadcountAsync(date)')
    sd.call('svc', 'repo', 'LunchServiceDays for the date')
    sd.call('repo', 'db', 'SELECT LunchServiceDays WHERE Date = @date')
    sd.ret('db', 'repo', 'row?')
    sd.ret('repo', 'svc', 'service day?')
    sd.self_call('svc', 'IsServiceDay (row or weekday); IsFinalized = past day or now ≥ 08:15')
    with sd.alt('not a service day') as a:
        sd.ret('svc', 'api', 'Ok(MealHeadcountDto {IsServiceDay = false})')
        a.else_('service day')
        sd.call('svc', 'repo', 'Lunch.GetHeadcountRowsAsync(date)')
        sd.call('repo', 'db', 'SELECT registrations + active class of each student')
        sd.ret('db', 'repo', 'HeadcountRow[]')
        sd.ret('repo', 'svc', 'rows')
        sd.call('svc', 'repo', 'Attendance.GetSubmittedClassIdsAsync(classIds, date, Morning)')
        sd.call('repo', 'db', 'SELECT DISTINCT ClassId FROM AttendanceRecords')
        sd.ret('db', 'repo', 'class ids')
        sd.ret('repo', 'svc', 'classes with morning attendance')
        sd.self_call('svc', 'count active rows (BR-32) per meal type and class; count meals deducted '
                            'by attendance / leave')
        sd.ret('svc', 'api', 'Ok(MealHeadcountDto)')
    sd.ret('api', 'fe', '200 OK')
    sd.ret('fe', 'u', 'KPI cards, class breakdown, attendance-submitted flags, print hand-over sheet')
    sd.render(out('fig_3_5_3_meal_count_seq.png'))


if __name__ == '__main__':
    main()
