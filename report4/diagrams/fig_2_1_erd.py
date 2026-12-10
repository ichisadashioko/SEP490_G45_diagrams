"""Figures 2.1.1 - 2.1.6 - Physical ERD of SAWP_DB in six parts, generated from data/schema.json (EF Core model).

The model has 42 tables, too many for one readable drawing (09/12/2026), so the ERD is split by feature group:
2.1.1 accounts and people, 2.1.2 school years and classes, 2.1.3 attendance, 2.1.4 lunch and boarding,
2.1.5 requests and account creation, 2.1.6 class feed, evaluations, notifications and audit.
A table that belongs to another part but is referenced here is drawn again as a context table (grey outline text
"context"); every table has its own place in exactly one part. A foreign key to Users that only records who did
something (recorded by, reviewed by, ...) is marked FK† without a connector, as before.
Tables, keys, column types and foreign keys come from the schema file; this script decides which non-key columns
to show and where each table goes.
"""
from common import out, load_schema
from sawpdraw.erd import ERD

W = 250
COL_GAP = 90
ROW_GAP = 60
X0, Y0 = 20, 20

# Foreign keys to Users that are a real owner link (drawn); every other FK to Users is marked FK† (no line).
OWNER_LINKS = {('UserRoles', 'UserId'), ('VerificationTokens', 'UserId'), ('StaffProfiles', 'UserId'),
               ('Guardians', 'UserId'), ('Notifications', 'UserId'), ('AccountRequestItems', 'CreatedUserId'),
               ('EmailChangeRequests', 'TargetUserId'), ('AuditLogs', 'UserId')}

# Non-key columns shown per table (default: the first three).
EXTRAS = {
    'Users': ['Email', 'FullName', 'Status'],
    'Students': ['StudentCode', 'FullName', 'DateOfBirth'],
    'Guardians': ['FullName', 'Email', 'PhoneNumber'],
    'StudentGuardians': ['Relationship', 'IsPrimaryContact', 'ContactOrder', 'ManagesInApp'],
    'Classes': ['ClassName', 'Grade', 'Capacity', 'IsReviewed'],
    'SchoolYears': ['YearName', 'StartDate', 'EndDate', 'Status'],
    'AttendanceRecords': ['Date', 'Session', 'Status'],
    'LunchRegistrations': ['Date', 'IsActive', 'CancellationSource'],
    'AdministrativeRequests': ['RequestType', 'Status', 'SubmissionDate'],
    'StudentEvaluations': ['WeekNumber', 'Rating', 'IsFinalized'],
}

# part number, title, file, columns of tables (left to right); a table is a (name, colour) pair, colour "ctx" = context table.
# A foreign key is drawn only between neighbouring columns (parent on the left or on the right), so connectors stay
# short and never cross a table; any other foreign key is marked FK* in its column and has no connector.
PARTS = [
    ('2.1.1', 'Accounts and people', 'fig_2_1_1_erd_accounts.png', [
        [('Roles', 'blue'), ('Permissions', 'blue')],
        [('UserRoles', 'blue'), ('RolePermissions', 'blue'), ('Students', 'yellow')],
        [('Users', 'blue'), ('StudentGuardians', 'yellow')],
        [('VerificationTokens', 'blue'), ('StaffProfiles', 'blue'), ('Guardians', 'yellow')],
    ]),
    ('2.1.2', 'School years and classes', 'fig_2_1_2_erd_classes.png', [
        [('SchoolYears', 'green'), ('StaffProfiles', 'ctx')],
        [('SchoolCalendarDays', 'green'), ('Classes', 'green')],
        [('ClassAssignments', 'green'), ('ClassSchedules', 'green')],
        [('Students', 'ctx')],
    ]),
    ('2.1.3', 'Attendance', 'fig_2_1_3_erd_attendance.png', [
        [('Students', 'ctx'), ('Classes', 'ctx'), ('LeaveRequests', 'ctx')],
        [('AttendanceRecords', 'orange'), ('AttendanceReattendanceRequests', 'orange')],
        [('AbsenceContactNotes', 'orange')],
    ]),
    ('2.1.4', 'Lunch and boarding', 'fig_2_1_4_erd_lunch.png', [
        [('LunchServiceDays', 'red'), ('Dishes', 'red'), ('WeeklyMenuTemplates', 'red'),
         ('LunchMonthlyQuotas', 'red')],
        [('LunchServiceDayDishes', 'red'), ('WeeklyMenuTemplateItems', 'red')],
        [('Students', 'ctx'), ('Classes', 'ctx')],
        [('LunchRegistrations', 'red'), ('BoardingIncidents', 'red')],
    ]),
    ('2.1.5', 'Requests and account creation', 'fig_2_1_5_erd_requests.png', [
        [('Students', 'ctx'), ('Guardians', 'ctx'), ('Users', 'ctx')],
        [('AdministrativeRequests', 'purple'), ('AccountRequestItems', 'purple'),
         ('EmailChangeRequests', 'purple')],
        [('LeaveRequests', 'purple'), ('ClassTransferDetails', 'purple'), ('DocumentRequestDetails', 'purple'),
         ('AccountRequests', 'purple')],
    ]),
    ('2.1.6', 'Class feed, evaluations, notifications and audit', 'fig_2_1_6_erd_feed.png', [
        [('Classes', 'ctx'), ('Students', 'ctx'), ('Users', 'ctx')],
        [('ClassPosts', 'gray'), ('StudentEvaluations', 'gray'), ('Notifications', 'gray'),
         ('AuditLogs', 'gray')],
        [('PostAttachments', 'gray'), ('PostComments', 'gray'), ('PostReactions', 'gray'),
         ('NotificationTemplates', 'gray'), ('ReferenceItems', 'gray')],
    ]),
]


def flags(table, col):
    f = []
    if col in table['pk']:
        f.append('PK')
    if any(fk['column'] == col for fk in table['fks']):
        f.append('FK')
    if any(ix['unique'] and ix['columns'] == [col] for ix in table['indexes']) and 'PK' not in f:
        f.append('UQ')
    return ','.join(f)


def build_rows(table, actor_fks, far_fks):
    """Rows (flag, name, type) of one table: key columns first, then a few other columns."""
    order = [c['name'] for c in table['columns']]
    types = {c['name']: c['type'] for c in table['columns']}
    keys = [n for n in order if flags(table, n) and n not in actor_fks]
    keys.sort(key=lambda n: (0 if 'PK' in flags(table, n) else 1, order.index(n)))
    plain = [n for n in order if not flags(table, n)]
    extra = EXTRAS.get(table['table'], plain[:3])
    names = keys + [n for n in extra if n not in keys]
    rows = []
    for n in names:
        fl = flags(table, n)
        if n in actor_fks:
            fl = 'FK†'
        elif n in far_fks:
            fl = fl.replace('FK', 'FK*')
        rows.append((fl, n, types[n]))
    return rows


def main():
    schema = load_schema()
    tables = {t['table']: t for t in schema['tables']}
    placed = set()
    for number, title, filename, columns in PARTS:
        # column index of every table of this part
        column_of = {}
        for index, column in enumerate(columns):
            for name, colour in column:
                column_of[name] = index
        # which foreign keys are drawn, and which are far (neighbouring columns only)
        drawn, far = [], {}
        for t in schema['tables']:
            if t['table'] not in column_of:
                continue
            for fk in t['fks']:
                if fk['ref_table'] == 'Users' and (t['table'], fk['column']) not in OWNER_LINKS:
                    continue
                if fk['ref_table'] not in column_of:
                    far.setdefault(t['table'], set()).add(fk['column'])
                    continue
                gap = abs(column_of[t['table']] - column_of[fk['ref_table']])
                if gap == 1:
                    drawn.append((t, fk))
                else:
                    far.setdefault(t['table'], set()).add(fk['column'])
        erd = ERD(size=12)
        for index, column in enumerate(columns):
            y = Y0
            for name, colour in column:
                t = tables[name]
                actor_fks = {fk['column'] for fk in t['fks']
                             if fk['ref_table'] == 'Users' and (name, fk['column']) not in OWNER_LINKS}
                is_context = colour == 'ctx'
                if not is_context:
                    placed.add(name)
                label = name + ('  (context)' if is_context else '')
                erd.table(name, build_rows(t, actor_fks, far.get(name, set())), X0 + index * (W + COL_GAP), y,
                          'gray' if is_context else colour, title=label, w=W)
                y += erd.tables[name]['h'] + ROW_GAP
        # connectors: one vertical channel position per connector inside its gap
        per_gap = {}
        for t, fk in drawn:
            gap_index = min(column_of[t['table']], column_of[fk['ref_table']])
            per_gap.setdefault(gap_index, []).append((t, fk))
        for gap_index, items in per_gap.items():
            gap_left = X0 + gap_index * (W + COL_GAP) + W
            for k, (t, fk) in enumerate(items):
                mid = gap_left + COL_GAP * (k + 1) / (len(items) + 1)
                child_end = 'zero_one' if fk['cardinality'] == 'one-to-one' else 'zero_many'
                parent_end = 'one' if fk['required'] else 'zero_one'
                erd.rel(t['table'], fk['column'], fk['ref_table'], fk['ref_column'], child_end, parent_end,
                        mid=mid)
        erd.render(out(filename))
        print('rendered', filename, 'far FKs:', {k: sorted(v) for k, v in far.items()})
    assert placed == set(tables), sorted(set(tables) - placed)


if __name__ == '__main__':
    main()
