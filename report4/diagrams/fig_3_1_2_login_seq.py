"""Figure 3.1.2 - Login sequence (UC-01)."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'User')
    page(sd, 'fe', 'LoginPage')
    ctl(sd, 'api', 'AuthController')
    svc(sd, 'svc', 'AuthService')
    repo(sd, 'repo', 'UserRepository', 'IUnitOfWork.Users')
    db(sd)
    sd.call('u', 'fe', 'enter username and password, press Đăng nhập', activate=True)
    sd.call('fe', 'api', 'POST /api/auth/login {username, password}')
    sd.call('api', 'svc', 'LoginAsync(LoginRequestDto)')
    with sd.alt('username or password empty') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        sd.ret('api', 'fe', '400 Bad Request (MSG01)')
        a.else_('both given')
        sd.call('svc', 'repo', 'GetByUsernameOrEmailWithRolesAsync(username)')
        sd.call('repo', 'db', 'SELECT user + roles, staff profile, guardian')
        sd.ret('db', 'repo', 'row')
        sd.ret('repo', 'svc', 'User?')
        sd.self_call('svc', 'BCrypt.Verify(password, PasswordHash); check IsActive')
        with sd.alt('not found or wrong password') as b:
            sd.ret('svc', 'api', 'Fail(MSG02)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG02)')
            b.else_('account inactive (BR-48)')
            sd.ret('svc', 'api', 'Fail(MSG03)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG03)')
            b.else_('valid and active')
            sd.self_call('svc', 'GenerateJwtToken(user, roles, now + Jwt:ExpiresHours) – HS256')
            sd.ret('svc', 'api', 'Ok(LoginResponseDto, MSG05)')
            sd.ret('api', 'fe', '200 OK {token, fullName, roles, expiresAt}')
            sd.self_call('fe', 'save token + user in localStorage; go to /dashboard')
    sd.ret('fe', 'u', 'toast with the SRS message (e.g. MSG05 "Đăng nhập thành công.")')
    sd.render(out('fig_3_1_2_login_seq.png'))


if __name__ == '__main__':
    main()
