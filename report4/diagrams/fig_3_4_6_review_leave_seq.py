"""Figure 3.4.6 - Review leave request and sync attendance + lunch (UC-26, UC-27)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Teacher / School Board')
    page(sd, 'fe', 'LeaveApprovalPage')
    ctl(sd, 'api', 'LeaveRequestsController')
    svc(sd, 'svc', 'LeaveRequestService')
    svc(sd, 'lunch', 'LunchService', 'ILunchService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'open request, choose approve / reject / forward')
    sd.call('fe', 'api', 'PUT /api/leaverequests/{id}/review {isApproved, isForwardToSchoolBoard, reviewerNotes}')
    sd.call('api', 'svc', 'ReviewLeaveRequestAsync(id, reviewerUserId, dto)')
    sd.call('svc', 'repo', 'request with LeaveRequest and Student')
    sd.call('repo', 'db', 'SELECT AdministrativeRequests, LeaveRequests, Students')
    sd.ret('db', 'repo', 'row')
    sd.ret('repo', 'svc', 'request')
    with sd.alt('not Submitted / UnderReview') as a:
        sd.ret('svc', 'api', 'Fail(MSG09)')
        a.else_('Teacher forwards (leave ≥ 3 days, BR-25)')
        sd.call('svc', 'repo', 'Status = UnderReview; notify School Board users and the parent')
        sd.call('repo', 'db', 'UPDATE AdministrativeRequests; INSERT Notifications')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(UnderReview)')
        a.else_('reject (notes required)')
        sd.call('svc', 'repo', 'Status = Rejected; audit; notify parent (MSG23)')
        sd.call('repo', 'db', 'UPDATE AdministrativeRequests; INSERT AuditLogs, Notifications')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(Rejected)')
        a.else_('approve – Teacher (< 3 days) or School Board (escalated, UC-27)')
        sd.self_call('svc', 'Status = Approved')
        with sd.loop('each day and session of the leave'):
            sd.call('svc', 'repo', 'existing record → ExcusedAbsence + LeaveRequestId; else pre-create '
                                   'ExcusedAbsence record')
        with sd.opt('KeepLunchService = false and the leave covers the morning'):
            with sd.loop('each day still before its 08:15 cutoff'):
                sd.call('svc', 'lunch', 'CancelMealForLeaveAsync(studentId, date, reason)')
                sd.call('lunch', 'repo', 'IsActive = false, CancellationSource = Leave')
                sd.call('repo', 'db', 'UPDATE LunchRegistrations')
                sd.ret('db', 'repo', 'ok')
                sd.ret('repo', 'lunch', 'saved')
                sd.ret('lunch', 'svc', 'cancelled?')
        sd.call('svc', 'repo', 'IsLunchCancelled; audit; notify parent (MSG22 + meal note); SaveChanges')
        sd.call('repo', 'db', 'UPDATE AdministrativeRequests, LeaveRequests; INSERT/UPDATE AttendanceRecords, Notifications, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(SyncLeaveResultDto: status, cancelled meal dates)')
    sd.ret('api', 'fe', '200 OK / 400')
    sd.ret('fe', 'u', 'toast with the review result')
    sd.render(out('fig_3_4_6_review_leave_seq.png'))


if __name__ == '__main__':
    main()
