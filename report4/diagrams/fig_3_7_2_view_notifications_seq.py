"""Figure 3.7.2 - View Notifications (UC-45/46). Shown with the layer that must exist: controller -> service ->
repository (implemented, IMP-01 done)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Any signed-in user')
    page(sd, 'fe', 'NotificationBell', 'useUnreadCount')
    ctl(sd, 'api', 'NotificationsController')
    svc(sd, 'svc', 'NotificationService', 'service · INotificationService')
    repo(sd, 'repo', 'NotificationRepository', 'IUnitOfWork.Notifications')
    db(sd)
    with sd.loop('every 60 s while the layout is open'):
        sd.call('fe', 'api', 'GET /api/notifications/unread-count')
        sd.self_call('api', 'userId = User.GetRequiredUserId()')
        sd.call('api', 'svc', 'GetUnreadCountAsync(userId)')
        sd.call('svc', 'repo', 'CountUnreadAsync(userId)')
        sd.call('repo', 'db', 'SELECT COUNT(*) WHERE UserId = @u AND IsRead = 0')
        sd.ret('db', 'repo', 'n')
        sd.ret('repo', 'svc', 'n')
        sd.ret('svc', 'api', 'UnreadCountDto')
        sd.ret('api', 'fe', '200 OK {count}')
        sd.self_call('fe', 'update badge')
    sd.call('u', 'fe', 'open the bell')
    sd.call('fe', 'api', 'GET /api/notifications?page=1&size=20')
    sd.self_call('api', 'clamp page ≥ 1 and 1 ≤ size ≤ 100')
    sd.call('api', 'svc', 'GetNotificationsAsync(userId, page, size)')
    sd.call('svc', 'repo', 'GetPagedAsync(userId, page, size)')
    sd.call('repo', 'db', 'SELECT … ORDER BY CreatedAt DESC OFFSET/FETCH')
    sd.ret('db', 'repo', 'rows + total')
    sd.ret('repo', 'svc', 'PaginatedResult<Notification>')
    sd.self_call('svc', 'map Notification → NotificationDto')
    sd.ret('svc', 'api', 'PaginatedResult<NotificationDto>')
    sd.ret('api', 'fe', '200 OK PaginatedResult<NotificationDto>')
    sd.ret('fe', 'u', 'list (newest first) or MSG43 "Không có dữ liệu phù hợp để hiển thị."')
    sd.render(out('fig_3_7_2_view_notifications_seq.png'))


if __name__ == '__main__':
    main()
