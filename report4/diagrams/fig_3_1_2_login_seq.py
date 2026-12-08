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
    sd.call('u', 'fe', 'enter email and password, press Đăng nhập', activate=True)
    sd.call('fe', 'api', 'POST /api/auth/login {email, password}')
    sd.call('api', 'svc', 'LoginAsync(LoginRequestDto)')
    with sd.alt('email or password empty') as a:
        sd.ret('svc', 'api', 'Fail(MSG01)')
        sd.ret('api', 'fe', '400 Bad Request (MSG01)')
        a.else_('both given')
        sd.call('svc', 'repo', 'GetByEmailWithRolesAsync(email)')
        sd.call('repo', 'db', 'SELECT user + roles, staff profile, guardian')
        sd.ret('db', 'repo', 'row')
        sd.ret('repo', 'svc', 'User?')
        sd.self_call('svc', 'BCrypt.Verify(password, PasswordHash or placeholder hash)')
        with sd.alt('no account, no password yet or wrong password') as b:
            sd.self_call('svc', 'audit USER_LOGIN_FAILED with the reason; SaveChanges')
            sd.ret('svc', 'api', 'Fail(MSG02)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG02)')
            b.else_('correct password, account not Active')
            sd.self_call('svc', 'audit USER_LOGIN_FAILED; SaveChanges')
            sd.ret('svc', 'api', 'Fail(MSG03)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG03)')
            b.else_('correct password, account Active')
            sd.self_call('svc', 'GenerateJwtToken(user, roles, now + Jwt:ExpiresHours) – HS256')
            sd.self_call('svc', 'audit USER_LOGIN; SaveChanges')
            sd.ret('svc', 'api', 'Ok(LoginResponseDto, MSG05)')
            sd.ret('api', 'fe', '200 OK {token, email, fullName, roles, expiresAt}')
            sd.self_call('fe', 'save token + user in localStorage; go to /dashboard')
    sd.ret('fe', 'u', 'toast with the SRS message (e.g. MSG05 "Đăng nhập thành công.")')
    sd.render(out('fig_3_1_2_login_seq.png'))


if __name__ == '__main__':
    main()
