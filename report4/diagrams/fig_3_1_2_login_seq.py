"""Figure 3.1.2 - Login sequence (UC-01), with the failed sign-in limit of BR-82 (OVR-33).

The counts are kept in the memory of the API process behind ISignInAttemptStore (user, 11/12/2026): entries expire
after the window and the cache has a size limit; a database table can replace the store later without changing
AuthService.
"""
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
        a.else_('the address has 5 failures in 15 minutes (BR-82)')
        sd.self_call('svc', 'ISignInAttemptStore.IsBlocked(email): yes; audit USER_LOGIN_FAILED')
        sd.ret('svc', 'api', 'Fail(MSG332)')
        sd.ret('api', 'fe', '429 Too Many Requests (MSG332)')
        a.else_('both given, address not blocked')
        sd.call('svc', 'repo', 'GetByEmailWithRolesAsync(email)')
        sd.call('repo', 'db', 'SELECT user + roles, staff profile, guardian')
        sd.ret('db', 'repo', 'row')
        sd.ret('repo', 'svc', 'User?')
        sd.self_call('svc', 'BCrypt.Verify(password, PasswordHash or placeholder hash)')
        with sd.alt('no account, no password yet or wrong password') as b:
            sd.self_call('svc', 'ISignInAttemptStore.AddFailure(email); audit USER_LOGIN_FAILED with the reason')
            sd.ret('svc', 'api', 'Fail(MSG02)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG02)')
            b.else_('correct password, account disabled or not Active')
            sd.self_call('svc', 'audit USER_LOGIN_FAILED; SaveChanges')
            sd.ret('svc', 'api', 'Fail(MSG03)')
            sd.ret('api', 'fe', '401 Unauthorized (MSG03)')
            b.else_('correct password, account enabled and Active')
            sd.self_call('svc', 'GenerateJwtToken(user, roles, now + Jwt:ExpiresHours) – HS256')
            sd.self_call('svc', 'ISignInAttemptStore.Clear(email); audit USER_LOGIN; SaveChanges')
            sd.ret('svc', 'api', 'Ok(LoginResponseDto, MSG05)')
            sd.ret('api', 'fe', '200 OK {token, email, fullName, roles, expiresAt}')
            sd.self_call('fe', 'save token + user in localStorage; go to /dashboard')
    sd.ret('fe', 'u', 'toast with the SRS message (e.g. MSG05 "Đăng nhập thành công.")')
    sd.render(out('fig_3_1_2_login_seq.png'))


if __name__ == '__main__':
    main()
