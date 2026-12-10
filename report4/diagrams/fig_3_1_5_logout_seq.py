"""Figure 3.1.5 - Logout sequence (UC-05): the server raises Users.SessionVersion so every older token stops working."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'User')
    page(sd, 'fe', 'MainLayout', 'React layout')
    ctl(sd, 'api', 'AuthController')
    svc(sd, 'svc', 'AuthService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'click Đăng xuất')
    sd.call('fe', 'api', 'POST /api/auth/logout (Bearer JWT)')
    sd.call('api', 'svc', 'LogoutAsync(userId)')
    sd.call('svc', 'repo', 'Users.SessionVersion += 1; audit USER_LOGOUT')
    sd.call('repo', 'db', 'UPDATE Users; INSERT AuditLogs')
    sd.ret('db', 'repo', 'ok')
    sd.ret('repo', 'svc', 'saved')
    sd.ret('svc', 'api', 'Ok(true)')
    sd.ret('api', 'fe', '200 OK')
    sd.self_call('fe', 'remove sawp_token and sawp_user from localStorage')
    sd.self_call('fe', 'navigate to /login')
    sd.ret('fe', 'u', 'toast MSG06 "Đã đăng xuất khỏi hệ thống."')
    sd.render(out('fig_3_1_5_logout_seq.png'))


if __name__ == '__main__':
    main()
