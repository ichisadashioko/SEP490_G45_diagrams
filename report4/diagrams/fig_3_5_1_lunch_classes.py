"""Figure 3.5.1 - School Lunch Service Management class diagram."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('lc', 'LunchController', 20, 20, 'controller', color='orange',
           ops=['+ GetServiceDays · GetStudentSchedule', '+ RegisterBatch · Cancel',
                '+ GetHeadcount · GetLiveBoard · GetDailyCount', '+ LockDay · UnlockDay · RestoreMeal',
                '+ PutServiceDays · NotifyRegistrationWindow', '+ GetPeriodReport'])
    cd.cls('ls', 'LunchService', 420, 20, 'service · ILunchService', color='green',
           attrs=['- _unitOfWork: IUnitOfWork', '- _clock: ISchoolClock', '- _options: SchoolOptions'],
           ops=['+ GetMealHeadcountAsync(date): MealHeadcountDto', '+ GetDailyMealBoardAsync(date)',
                '+ GetDailyMealCountAsync(date)', '+ LockDailyMealAsync(dto)',
                '+ CancelMealForLeaveAsync(student, date, reason)', '+ RestoreMealForStudentAsync(...)',
                '+ RegisterLunchBatchAsync(user, roles, dto)', '+ CancelRegistrationByParentAsync(...)',
                '+ GetStudentScheduleAsync(student, month, ...)'])
    cd.cls('repo', 'ILunchRepository', 850, 20, 'interface', color='yellow',
           ops=['+ GetDailyRegistrationsAsync(date)', '+ GetStudentRegistrationForDateAsync(s, d)',
                '+ GetRegistrationsForStudentsAsync(ids, d)', '+ GetHeadcountRowsAsync(date)'])
    cd.cls('opt', 'SchoolOptions', 850, 200, 'configuration', color='purple',
           attrs=['+ TimeZoneId = "SE Asia Standard Time"', '+ LunchCutoffTime = "08:15"',
                  '+ LunchCutoff: TimeSpan'])
    cd.cls('reg', 'LunchRegistration', 20, 330, 'entity', color='blue',
           attrs=['+ StudentId: int · Date: date', '+ IsActive: bool',
                  '+ CancellationSource: LunchCancellationSource?', '+ CancelledAt, CancelledByUserId?',
                  '+ CancellationReason, Remarks'])
    cd.cls('day', 'LunchServiceDay', 420, 360, 'entity', color='blue',
           attrs=['+ Date: DateTime', '+ IsServing: bool', '+ CutoffTime: TimeSpan', '+ IsLocked: bool',
                  '+ LockedAt: DateTime?'])
    cd.cls('menu', 'LunchMenuService', 850, 560, 'service · ILunchMenuService', color='green',
           ops=['+ Dishes: Get / Create / Update / Delete', '+ Weekly templates: CRUD', '+ ApplyTemplateAsync(id, dto)'])
    cd.cls('row', 'HeadcountRow', 850, 360, 'record', color='gray',
           attrs=['StudentId, ClassId, ClassName', 'IsActive, CancellationSource'])
    cd.cls('src', 'LunchCancellationSource', 260, 560, 'enumeration', color='gray',
           attrs=['Parent = 1 · Leave = 2', 'Attendance = 3 · Staff = 4'])
    cd.cls('dto', 'MealHeadcountDto', 600, 560, 'DTO', color='gray',
           attrs=['+ IsServiceDay, IsFinalized', '+ TotalMeals (one standard lunch)',
                  '+ DeductedByAttendance / ByLeave', '+ Classes: ClassHeadcountDto[]'])


    # row 0: controller -> service -> repository/options (-> HeadcountRow); the entities hang below the service
    # and the enumerations below LunchRegistration
    G = 90
    cd.move('lc', 20, 20)
    cd.move('ls', cd.right('lc') + G, 20)
    xc = cd.right('ls') + G
    cd.move('repo', xc, 20)
    cd.move('opt', xc, cd.bottom('repo') + 20)
    cd.move('row', cd.right('repo') + G, 20)
    y1 = max(cd.bottom('ls'), cd.bottom('opt')) + 70
    lsx, lsw = cd.box('ls')['x'], cd.box('ls')['w']
    cd.move('day', lsx + (lsw - cd.box('day')['w']) / 2, y1)
    cd.move('reg', cd.box('day')['x'] - cd.box('reg')['w'] - 40, y1)
    cd.move('dto', cd.box('day')['x'] + cd.box('day')['w'] + 40, y1)
    y2 = max(cd.bottom('reg'), cd.bottom('day'), cd.bottom('dto')) + 60
    rx, rw = cd.box('reg')['x'], cd.box('reg')['w']
    cd.move('src', rx, y2)

    cd.move('menu', cd.box('dto')['x'] + cd.box('dto')['w'] + 40, y1)
    cd.rel('lc', 'ls', 'dep', '«use»', at=70)
    cd.rel('ls', 'repo', 'dep', '«use»', at=70)
    cd.rel('ls', 'opt', 'dep', None, 'r', 'l')
    cd.rel('repo', 'row', 'dep', 'returns', 'r', 'l')
    cd.rel('ls', 'reg', 'dep', None, 'b', 't')
    cd.rel('ls', 'day', 'dep', None, 'b', 't')
    cd.rel('ls', 'dto', 'dep', '«create»', 'b', 't')
    cd.rel('reg', 'src', 'dep', None, 'b', 't')
    cd.render(out('fig_3_5_1_lunch_classes.png'))


if __name__ == '__main__':
    main()
