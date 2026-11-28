"""Figure 3.1.5 - Logout sequence (UC-05) with the planned server-side revocation."""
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
    with sd.opt('server-side session revocation (BR-03)'):
        sd.call('fe', 'api', 'POST /api/auth/logout (Bearer JWT)')
        sd.call('api', 'svc', 'LogoutAsync(userId, jti)')
        sd.call('svc', 'repo', 'mark UserSession(jti) revoked')
        sd.call('repo', 'db', 'UPDATE UserSessions SET RevokedAt = now')
        sd.ret('db', 'repo', 'ok')
        sd.ret('repo', 'svc', 'saved')
        sd.ret('svc', 'api', 'Ok(MSG06)')
        sd.ret('api', 'fe', '200 OK')
    sd.self_call('fe', 'remove sawp_token and sawp_user from localStorage')
    sd.self_call('fe', 'navigate to /login')
    sd.ret('fe', 'u', 'toast MSG06 "Đã đăng xuất khỏi hệ thống."')
    sd.render(out('fig_3_1_5_logout_seq.png'))


if __name__ == '__main__':
    main()
