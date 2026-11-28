"""Figure 2.1 - Physical ERD of SAWP_DB, generated from data/schema.json (EF Core model snapshot).

Tables, keys, column types and foreign keys come from the schema file; this
script only decides which non-key columns to show, where each table goes and
how connectors are routed. Foreign keys that only record which user performed
an action (RecordedBy, UpdatedBy, CancelledBy, Requester, Reviewer) are marked
with a dagger instead of a connector to keep the drawing readable.

Grid: six columns (x = 20, 310, 600, 890, 1180, 1470; width 250) separated by
40-unit routing channels; four rows.
"""
from common import out, load_schema
from sawpdraw.erd import ERD

C = [20, 310, 600, 890, 1180, 1470]
W = 250
# table -> (x, y, colour, extra non-key columns shown)
LAYOUT = {
    'Roles': (C[0], 40, 'blue', ['Name']),
    'Users': (C[1], 40, 'blue', ['Email', 'FullName', 'PhoneNumber', 'IsActive']),
    'StaffProfiles': (C[2], 40, 'blue', ['Position', 'IsHomeroomTeacher']),
    'ClassSchedules': (C[3], 40, 'green', ['DayOfWeek', 'Period', 'Subject', 'EffectiveFrom']),
    'SchoolYears': (C[4], 40, 'green', ['YearName', 'StartDate', 'EndDate', 'IsActive']),
    'SchoolCalendarDays': (C[5], 40, 'green', ['Date', 'IsSchoolDay']),
    'UserRoles': (C[0], 150, 'blue', ['AssignedAt']),
    'Guardians': (C[1], 250, 'yellow', ['IdentityCardNumber', 'Occupation']),
    'Classes': (C[3], 250, 'green', ['ClassName', 'Grade', 'Capacity', 'Status', 'IsPlacementPublished']),
    'ClassTransferDetails': (C[4], 250, 'purple', ['TransferReason']),
    'Notifications': (C[0], 470, 'gray', ['Title', 'Type', 'ReferenceKey', 'IsRead', 'CreatedAt']),
    'StudentGuardians': (C[1], 470, 'yellow', ['Relationship', 'IsPrimaryContact']),
    'Students': (C[2], 470, 'yellow', ['FullName', 'DateOfBirth', 'Gender', 'Status']),
    'ClassAssignments': (C[3], 470, 'green', ['AcademicYear', 'StartDate', 'IsActive']),
    'AdministrativeRequests': (C[4], 470, 'purple', ['RequestType', 'Status', 'SubmissionDate']),
    'DocumentRequestDetails': (C[5], 470, 'purple', ['DocumentType', 'NumberOfCopies']),
    'AuditLogs': (C[0], 710, 'gray', ['Action', 'EntityName', 'EntityId', 'Timestamp']),
    'LunchServiceDays': (C[1], 710, 'red', ['Date', 'IsServing', 'CutoffTime', 'IsLocked']),
    'LunchRegistrations': (C[2], 710, 'red', ['Date', 'MealType', 'IsActive', 'CancellationSource']),
    'AttendanceRecords': (C[3], 710, 'orange', ['Date', 'Session', 'Status']),
    'LeaveRequests': (C[4], 710, 'purple', ['StartDate', 'EndDate', 'Session', 'KeepLunchService']),
    'GuardianLinkDetails': (C[5], 710, 'purple', ['StudentCode', 'Relationship', 'AutoVerificationPassed']),
}
ACTOR_FKS = {('AttendanceRecords', 'RecordedByUserId'), ('AttendanceRecords', 'UpdatedByUserId'),
             ('LunchRegistrations', 'CancelledByUserId'), ('AdministrativeRequests', 'RequesterUserId'),
             ('AdministrativeRequests', 'ReviewerUserId')}
G = [c + W + 20 for c in C[:-1]]          # centres of the routing channels
# (table, fk column) -> routing hints for ERD.rel
ROUTES = {
    ('UserRoles', 'RoleId'): dict(child_side='l', parent_side='l', mid=10),
    ('UserRoles', 'UserId'): dict(child_side='r', parent_side='l', mid=G[0] - 10),
    ('Notifications', 'UserId'): dict(child_side='r', parent_side='l', mid=G[0] - 1),
    ('AuditLogs', 'UserId'): dict(child_side='r', parent_side='l', mid=G[0] + 8),
    ('Guardians', 'UserId'): dict(child_side='t', parent_side='b'),
    ('StaffProfiles', 'UserId'): dict(child_side='l', parent_side='r', mid=G[1]),
    ('StudentGuardians', 'GuardianId'): dict(child_side='t', parent_side='b'),
    ('StudentGuardians', 'StudentId'): dict(child_side='r', parent_side='l', mid=G[1]),
    ('Classes', 'HomeroomTeacherId'): dict(child_side='l', parent_side='r', mid=G[2] - 8),
    ('ClassSchedules', 'TeacherStaffId'): dict(child_side='l', parent_side='r', mid=G[2] + 6),
    ('ClassSchedules', 'SchoolYearId'): dict(child_side='r', parent_side='l', mid=G[3] - 8),
    ('ClassSchedules', 'ClassId'): dict(child_side='b', parent_side='t', child_t=0.4, parent_t=0.4),
    ('Classes', 'SchoolYearId'): dict(pts='classes_year'),
    ('SchoolCalendarDays', 'SchoolYearId'): dict(child_side='l', parent_side='r', mid=G[4]),
    ('ClassAssignments', 'ClassId'): dict(child_side='t', parent_side='b'),
    ('ClassAssignments', 'StudentId'): dict(child_side='l', parent_side='r', mid=G[2] + 14),
    ('ClassTransferDetails', 'FromClassId'): dict(child_side='l', parent_side='r', mid=G[3] + 6),
    ('ClassTransferDetails', 'ToClassId'): dict(child_side='l', parent_side='r', mid=G[3] - 6),
    ('ClassTransferDetails', 'AdministrativeRequestId'): dict(child_side='b', parent_side='t'),
    ('DocumentRequestDetails', 'AdministrativeRequestId'): dict(child_side='l', parent_side='r', mid=G[4] + 5),
    ('LeaveRequests', 'AdministrativeRequestId'): dict(child_side='t', parent_side='b'),
    ('GuardianLinkDetails', 'AdministrativeRequestId'): dict(child_side='l', parent_side='r', mid=G[4] - 5),
    ('AdministrativeRequests', 'StudentId'): dict(pts='admin_student'),
    ('AttendanceRecords', 'StudentId'): dict(child_side='l', parent_side='r', mid=G[2] - 8),
    ('AttendanceRecords', 'ClassId'): dict(child_side='r', parent_side='r', mid=G[3] - 14),
    ('AttendanceRecords', 'LeaveRequestId'): dict(child_side='r', parent_side='l', mid=G[3]),
    ('LunchRegistrations', 'StudentId'): dict(child_side='t', parent_side='b'),
}


def flags(table, col):
    f = []
    if col in table['pk']:
        f.append('PK')
    if any(fk['column'] == col for fk in table['fks']):
        f.append('FK')
    if any(ix['unique'] and ix['columns'] == [col] for ix in table['indexes']) and 'PK' not in f:
        f.append('UQ')
    return ','.join(f)


def main():
    schema = load_schema()
    tables = {t['table']: t for t in schema['tables']}
    assert set(tables) == set(LAYOUT), 'every table must have a place in LAYOUT'
    erd = ERD(size=12)
    for name, (x, y, color, extra) in LAYOUT.items():
        t = tables[name]
        order = [c['name'] for c in t['columns']]
        coltypes = {c['name']: c['type'] for c in t['columns']}
        keys = sorted((n for n in order if flags(t, n)),
                      key=lambda n: (0 if 'PK' in flags(t, n) else 1, order.index(n)))
        rows = []
        for n in keys + [e for e in extra if e not in keys]:
            fl = 'FK†' if (name, n) in ACTOR_FKS else flags(t, n)
            rows.append((fl, n, coltypes[n]))
        erd.table(name, rows, x, y, color, w=W)

    def classes_year():
        cl = erd.tables['Classes']
        x = cl['x'] + cl['w'] * 0.78
        y_year = erd.row_y('SchoolYears', 'Id')
        return [(x, cl['y']), (x, 232), (G[3] + 8, 232), (G[3] + 8, y_year), (C[4], y_year)]

    def admin_student():
        y0 = erd.row_y('AdministrativeRequests', 'StudentId')
        ys = erd.row_y('Students', 'Id')
        return [(C[4], y0), (G[3] + 12, y0), (G[3] + 12, 678), (G[2] + 7, 678), (G[2] + 7, ys), (C[2] + W, ys)]
    special = {'classes_year': classes_year, 'admin_student': admin_student}

    for t in schema['tables']:
        for fk in t['fks']:
            key = (t['table'], fk['column'])
            if key in ACTOR_FKS:
                continue
            hint = dict(ROUTES[key])
            child_end = 'zero_one' if fk['cardinality'] == 'one-to-one' else 'zero_many'
            parent_end = 'one' if fk['required'] else 'zero_one'
            if isinstance(hint.get('pts'), str):
                hint['pts'] = special[hint['pts']]()
            erd.rel(t['table'], fk['column'], fk['ref_table'], fk['ref_column'], child_end, parent_end, **hint)
    erd.note(C[2], 250, W, 140,
             'Legend\n'
             'PK primary key · FK foreign key\n'
             'UQ unique index\n'
             'FK† = FK to Users(Id), line omitted\n'
             '|| one · o| zero or one · o< zero or many')
    erd.render(out('fig_2_1_erd.png'))


if __name__ == '__main__':
    main()
