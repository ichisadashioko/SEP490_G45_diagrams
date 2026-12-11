"""Figure 3.1.1 - Authentication & Authorization class diagram."""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('ctl', 'AuthController', 20, 20, 'controller', color='orange',
           attrs=['- _authService: IAuthService'],
           ops=['+ Login(LoginRequestDto): IActionResult', '+ ChangePassword(ChangePasswordRequestDto)',
                '+ GetCurrentUser(): IActionResult'])
    cd.cls('ext', 'ClaimsPrincipalExtensions', 20, 230, 'static', color='gray',
           ops=['+ GetUserId(): int?', '+ GetRequiredUserId(): int', '+ GetRoles(): IReadOnlyList<UserRoles>',
                '+ HasRole(UserRoles): bool'])
    cd.cls('iauth', 'IAuthService', 440, 20, 'interface', color='green',
           ops=['+ LoginAsync(LoginRequestDto)', '    : ApiResponse<LoginResponseDto>',
                '+ ChangePasswordAsync(userId, ChangePasswordRequestDto)', '    : ApiResponse<bool>'])
    cd.cls('auth', 'AuthService', 440, 230, 'service', color='green',
           attrs=['- _unitOfWork: IUnitOfWork', '- _configuration: IConfiguration'],
           ops=['+ LoginAsync(LoginRequestDto)', '+ ChangePasswordAsync(userId, dto)',
                '- GenerateJwtToken(User, roles, expiresAt): string', '- ValidatePasswordPolicy(string): bool'])
    cd.cls('uow', 'IUnitOfWork', 880, 20, 'interface', color='yellow',
           attrs=['+ Users: IUserRepository'], ops=['+ SaveChangesAsync(): Task<int>'])
    cd.cls('urepo', 'IUserRepository', 880, 170, 'interface', color='yellow',
           ops=['+ GetByEmailWithRolesAsync(email)', '    : User?', '+ GetByIdWithRolesAsync(id): User?'])
    cd.cls('user', 'User', 880, 350, 'entity', color='blue',
           attrs=['+ Id: int', '+ Email: string (sign-in name)', '+ PasswordHash: string (BCrypt)',
                  '+ FullName: string', '+ PhoneNumber: string?', '+ Status: AccountStatus',
                  '+ IsEnabled: bool (set by the System Administrator)'])
    cd.cls('ur', 'UserRole', 880, 640, 'entity', color='blue', attrs=['+ UserId: int', '+ RoleId: int',
                                                                         '+ AssignedAt: DateTime'])
    cd.cls('role', 'Role', 1130, 640, 'entity', color='blue', attrs=['+ Id: int', '+ Name: string',
                                                                     '+ Description: string?'], min_w=170)
    cd.cls('enum', 'UserRoles', 20, 470, 'enumeration', color='gray',
           attrs=['Admin = 1', 'SchoolBoard = 2', 'OfficeStaff = 3', 'Teacher = 4', 'ServiceStaff = 5',
                  'Parent = 6'], min_w=170)
    cd.cls('dto', 'LoginResponseDto', 440, 520, 'DTO', color='gray',
           attrs=['+ Token: string (JWT, HS256)', '+ Email, FullName: string', '+ Roles: List<string>',
                  '+ ExpiresAt: DateTime (now + Jwt:ExpiresHours)'])
    cd.cls('req', 'LoginRequestDto', 440, 720, 'DTO', color='gray', attrs=['+ Email: string',
                                                                          '+ Password: string'], min_w=170)


    # layout: column A = controller side, B = service side, C = persistence side; every relation joins boxes
    # that face each other so the line is straight
    G = 90
    cd.stack(['req', 'ctl', 'ext', 'enum'], 20, 20)
    xb = cd.right('ctl') + G
    cd.move('iauth', xb, cd.box('ctl')['y'])
    cd.move('auth', xb, cd.bottom('iauth') + 60)
    cd.move('dto', xb, cd.bottom('auth') + 60)
    xc = max(cd.right('iauth'), cd.right('auth'), cd.right('dto')) + G
    cd.move('uow', xc, cd.box('auth')['y'])
    cd.stack(['uow', 'urepo', 'user', 'ur'], xc, cd.box('auth')['y'], gap=60)
    # a longer line between User and UserRole, so its two multiplicities ("1", "0..*") do not overlap
    MULTIPLICITY_GAP = 110
    cd.move('ur', xc, cd.bottom('user') + MULTIPLICITY_GAP)
    cd.move('role', cd.right('ur') + G, cd.box('ur')['y'])

    cd.rel('ctl', 'iauth', 'dep', '«use»')
    cd.rel('auth', 'iauth', 'realize', None, 't', 'b')
    cd.rel('ctl', 'ext', 'dep', '«use»', 'b', 't')
    cd.rel('ctl', 'req', 'dep', None, 't', 'b')
    cd.rel('auth', 'uow', 'dep', '«use»', 'r', 'l')
    cd.rel('uow', 'urepo', 'assoc', 'Users', 'b', 't')
    cd.rel('urepo', 'user', 'dep', 'returns', 'b', 't')
    cd.rel('ur', 'user', 'assoc', None, 't', 'b', ma='0..*', mb='1')
    cd.rel('ur', 'role', 'assoc', None, 'r', 'l', ma='0..*', mb='1')
    cd.rel('auth', 'dto', 'dep', '«create»', 'b', 't')
    cd.rel('ext', 'enum', 'dep', None, 'b', 't')
    cd.render(out('fig_3_1_1_auth_classes.png'))


if __name__ == '__main__':
    main()
