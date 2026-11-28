"""Figure 3.1.4 - Change Password sequence (UC-04)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'User')
    page(sd, 'fe', 'ChangePasswordModal', 'React component')
    ctl(sd, 'api', 'AuthController')
    svc(sd, 'svc', 'AuthService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'enter current, new and confirm password')
    sd.self_call('fe', 'check confirmation matches (MSG04)')
    sd.call('fe', 'api', 'POST /api/auth/change-password {currentPassword, newPassword}')
    sd.self_call('api', 'User.GetUserId() (none → 401 MSG07)')
    sd.call('api', 'svc', 'ChangePasswordAsync(userId, dto)')
    with sd.alt('field empty') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        a.else_('new password breaks policy (BR-02: ≥ 8 chars, upper, lower, digit, special)')
        sd.ret('svc', 'api', 'Fail(MSG04)')
        a.else_('policy ok')
        sd.call('svc', 'repo', 'Users.GetByIdAsync(userId)')
        sd.call('repo', 'db', 'SELECT user')
        sd.ret('db', 'repo', 'row')
        sd.ret('repo', 'svc', 'User')
        with sd.alt('user inactive') as b:
            sd.ret('svc', 'api', 'Fail(MSG03)')
            b.else_('current password wrong')
            sd.ret('svc', 'api', 'Fail(MSG02)')
            b.else_('current password correct')
            sd.self_call('svc', 'PasswordHash = BCrypt.HashPassword(new); UpdatedAt = now')
            sd.call('svc', 'repo', 'UpdateAsync(user); SaveChangesAsync()')
            sd.call('repo', 'db', 'UPDATE Users')
            sd.ret('db', 'repo', 'ok')
            sd.ret('repo', 'svc', 'saved')
            sd.ret('svc', 'api', 'Ok(true, MSG46)')
    sd.ret('api', 'fe', '200 OK (MSG46) or 400 with the error code')
    sd.ret('fe', 'u', 'toast "Đổi mật khẩu thành công." or inline error')
    sd.render(out('fig_3_1_4_change_password_seq.png'))


if __name__ == '__main__':
    main()
