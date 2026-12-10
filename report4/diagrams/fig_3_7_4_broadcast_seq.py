"""Figure 3.7.4 - Publish a school notice (UC-47, OVR-27)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff / School Board')
    page(sd, 'fe', 'BroadcastNotificationsPage', 'React page')
    ctl(sd, 'api', 'NotificationsController')
    svc(sd, 'svc', 'NotificationService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'choose the audience (school, role, grade or class), enter title and content')
    sd.call('fe', 'api', 'POST /api/notifications/broadcast {audience, title, content}')
    sd.self_call('api', '[Authorize(Roles = "OfficeStaff,SchoolBoard")]')
    sd.call('api', 'svc', 'BroadcastAsync(sender, dto)')
    sd.self_call('svc', 'title 5–150 and content 5–450 characters, else MSG01')
    sd.call('svc', 'repo', 'recipient user ids of the audience (class: homeroom Teacher and managing Parents)')
    sd.call('repo', 'db', 'SELECT Users, UserRoles, Classes, ClassAssignments, StudentGuardians')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'user ids')
    with sd.alt('no recipient') as a:
        sd.ret('svc', 'api', 'Fail(MSG43)')
        sd.ret('api', 'fe', '400 with the reason')
        a.else_('recipients found')
        sd.call('svc', 'repo', 'one Notification per recipient (Type SCHOOL_NOTICE); audit')
        sd.call('repo', 'db', 'INSERT Notifications, AuditLogs')
        sd.ret('db', 'repo', 'committed')
        sd.ret('svc', 'api', 'Ok(BroadcastNotificationResultDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'number of recipients; the history shows the read count')
    sd.render(out('fig_3_7_4_broadcast_seq.png'))


if __name__ == '__main__':
    main()
