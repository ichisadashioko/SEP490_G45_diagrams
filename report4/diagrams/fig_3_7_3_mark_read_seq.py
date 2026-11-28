"""Figure 3.7.3 - Mark Notifications as Read (UC-47). Controller -> NotificationService -> repository
(implemented, IMP-01 done)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Any signed-in user')
    page(sd, 'fe', 'NotificationBell', 'React component')
    ctl(sd, 'api', 'NotificationsController')
    svc(sd, 'svc', 'NotificationService', 'service · INotificationService')
    repo(sd, 'repo', 'NotificationRepository', 'IUnitOfWork.Notifications')
    db(sd)
    sd.call('u', 'fe', 'click one notification')
    sd.call('fe', 'api', 'PATCH /api/notifications/{id}/read')
    sd.call('api', 'svc', 'MarkAsReadAsync(userId, id)')
    sd.call('svc', 'repo', 'GetByIdAsync(id)')
    sd.call('repo', 'db', 'SELECT notification')
    sd.ret('db', 'repo', 'row')
    sd.ret('repo', 'svc', 'Notification?')
    with sd.alt('not found or owned by another user (BR-43)') as a:
        sd.ret('svc', 'api', 'Fail(not found)')
        sd.ret('api', 'fe', '404 Not Found')
        a.else_('own notification')
        sd.self_call('svc', 'IsRead = true')
        sd.call('svc', 'repo', 'SaveChangesAsync()')
        sd.call('repo', 'db', 'UPDATE Notifications SET IsRead = 1')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(true)')
        sd.ret('api', 'fe', '200 OK')
        sd.self_call('fe', 'refresh badge; navigate to LinkUrl')
    sd.call('u', 'fe', 'click Đánh dấu tất cả đã đọc')
    sd.call('fe', 'api', 'PATCH /api/notifications/read-all')
    sd.call('api', 'svc', 'MarkAllReadAsync(userId)')
    sd.call('svc', 'repo', 'MarkAllReadAsync(userId)')
    sd.call('repo', 'db', 'UPDATE … WHERE UserId = @u AND IsRead = 0')
    sd.ret('db', 'repo', 'rows changed')
    sd.ret('repo', 'svc', 'n')
    sd.ret('svc', 'api', 'Ok(n)')
    sd.ret('api', 'fe', '200 OK {n} (MSG37)')
    sd.ret('fe', 'u', 'toast "Đã đánh dấu thông báo là đã đọc."')
    sd.render(out('fig_3_7_3_mark_read_seq.png'))


if __name__ == '__main__':
    main()
