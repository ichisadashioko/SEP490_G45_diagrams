"""Figure 3.7.1 - Notifications class diagram (back end and front-end polling, school notices)."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('bell', 'NotificationBell', 20, 20, 'React component', color='blue',
           ops=['+ shows unread badge and latest items', '+ marks item read on click, navigates to LinkUrl'])
    cd.cls('hook', 'useUnreadCount', 20, 170, 'React hook', color='blue',
           ops=['+ polls unread count every 60 s', '+ refresh() after mark-as-read'])
    cd.cls('api', 'notificationApi', 20, 320, 'INotificationApi', color='blue',
           ops=['+ getUnreadCount()', '+ getNotifications(page, size)', '+ markAsRead(id)', '+ markAllRead()'])
    cd.cls('nc', 'NotificationsController', 420, 20, 'controller · [Authorize]', color='orange',
           attrs=['- _notificationService: INotificationService'],
           ops=['+ GetUnreadCount(): UnreadCountDto', '+ GetNotifications(page = 1, size = 20)',
                '+ MarkAsRead(id)', '+ MarkAllRead()', '+ Broadcast(dto) · GetBroadcastHistory()'])
    cd.cls('ns', 'NotificationService', 420, 220, 'service · INotificationService', color='green',
           attrs=['- _unitOfWork: IUnitOfWork'],
           ops=['+ GetUnreadCountAsync(userId)', '+ GetNotificationsAsync(userId, page, size)',
                '+ MarkAsReadAsync(userId, id)  (owner check)', '+ MarkAllReadAsync(userId)',
                '+ BroadcastAsync(sender, dto)', '+ GetBroadcastHistoryAsync(...)'])
    cd.cls('repo', 'INotificationRepository', 420, 420, 'interface', color='yellow',
           ops=['+ CountUnreadAsync(userId)', '+ GetPagedAsync(userId, page, size)', '+ MarkAllReadAsync(userId)',
                '+ GetExistingKeysAsync(userIds, keys)'])
    cd.cls('n', 'Notification', 820, 20, 'entity', color='blue',
           attrs=['+ Id, UserId: int', '+ Title (≤ 200), Content', '+ Type (≤ 50), LinkUrl?',
                  '+ ReferenceKey? (unique per user)', '+ IsRead: bool', '+ CreatedAt: DateTime'])
    cd.cls('tpl', 'NotificationTemplates', 820, 250, 'constants', color='gray',
           attrs=['+ Type, Title and Content texts of the built-in events'])
    cd.cls('dto', 'PaginatedResult<NotificationDto>', 420, 420, 'DTO · returned by GetNotifications', color='gray',
           attrs=['+ Items, TotalCount', '+ PageIndex, PageSize'])
    cd.cls('prod', 'Producers (services)', 820, 400, 'writers', color='green',
           ops=['+ LeaveRequestService – submit / review', '+ ClassService – assignment, placement',
                '+ RequestWorkflowEngine – status changes', '+ EContactBookService – evaluation, comments',
                '+ AccountRequestService – account events'])

    # col A: front end (api on top, hook and bell below it); col B: controller -> service -> repository;
    # col C: DTO (beside the service), entity (beside the repository), producers below the entity
    G = 90
    cd.stack(['api', 'hook', 'bell'], 20, 20, gap=50)
    xb = max(cd.right(k) for k in ('bell', 'hook', 'api')) + G
    cd.move('nc', xb, cd.box('api')['y'])
    cd.move('ns', xb, cd.bottom('nc') + 50)
    cd.move('repo', xb, cd.bottom('ns') + 50)
    xc = max(cd.right(k) for k in ('nc', 'ns', 'repo')) + G
    cd.move('dto', xc, cd.box('ns')['y'])
    cd.move('n', xc, cd.box('repo')['y'])
    cd.move('prod', xc, cd.bottom('n') + 60)
    cd.move('tpl', cd.box('prod')['x'] - G - cd.box('tpl')['w'], cd.box('prod')['y'])

    cd.rel('bell', 'hook', 'dep', None, 't', 'b')
    cd.rel('hook', 'api', 'dep', None, 't', 'b')
    cd.rel('api', 'nc', 'dep', 'HTTP', 'r', 'l')
    cd.rel('nc', 'ns', 'dep', '«use»', 'b', 't')
    cd.rel('ns', 'repo', 'dep', '«use»', 'b', 't')
    cd.rel('ns', 'dto', 'dep', '«create»', 'r', 'l')
    cd.rel('repo', 'n', 'dep', 'reads / updates', 'r', 'l')
    cd.rel('prod', 'n', 'dep', '«create»', 't', 'b')
    cd.rel('prod', 'tpl', 'dep', None, 'l', 'r')
    cd.render(out('fig_3_7_1_notification_classes.png'))


if __name__ == '__main__':
    main()
