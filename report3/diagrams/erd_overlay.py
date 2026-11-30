"""SRS overlay for the generated ERDs (Figures 1.4.5 and 1.4.6): what the SRS says on top of the app's schema.

The tables, columns, keys and foreign keys come from the app (../data/schema.json, extracted from the EF Core model
snapshot). The SRS is the requirements baseline, so this file adjusts that schema to it:

- EXCLUDE: code tables the SRS does not have (out of scope or no use case). They are left out of the figures.
- DROP_COLUMNS: code columns a decided SRS change removes but the app still has.
- ADD: entities of the SRS entity table (1.4.6) that the app does not have yet (planned). Their columns follow the
  SRS entity table.
- GROUPS: the feature group of every entity. It orders the layout (related tables end up near each other). A table
  that is in no group stops the build, so a new table in the code is always placed on purpose.
- CONCEPTUAL_LINKS: relationships without a foreign key (the app matches the rows by another column), shown in the
  conceptual ERD only.
- VERBS: the relationship name (conceptual ERD) of each foreign key, keyed by (table, column). A foreign key to User
  is drawn only when it is listed here; the others (who created, updated, recorded ... a row) stay as FK columns
  in their table and are marked with the table they point to, so User does not get a line from every table.

Every build prints the differences between the drawn entities and the SRS entity table; add them to
docs/final/report3_srs/TODO.md when they are new.
"""

# --- left out ---------------------------------------------------------------------------------------------------
EXCLUDE = {
    "LunchMonthlyQuota": "monthly quota and waitlist are out of scope (SSAWP-177)",
    "Dish": "menus and dishes: no use case in the SRS (gap M8; 1.1 excludes nutrition planning)",
    "LunchServiceDayDish": "menus and dishes: no use case in the SRS (gap M8)",
    "WeeklyMenuTemplate": "menus and dishes: no use case in the SRS (gap M8)",
    "WeeklyMenuTemplateItem": "menus and dishes: no use case in the SRS (gap M8)",
    "StudentMealProfile": "student meal profile: not in the SRS entity table",
}
DROP_COLUMNS = {
    "User": {"Username": "sign in by email, no username (OVR-09, BR-01)"},
}

# --- planned entities (in the SRS, not in the app yet) ----------------------------------------------------------
# columns: (name, type, nullable); fks: (column, referenced entity, required)
ADD = {
    "Permission": dict(
        columns=[("Id", "int", False), ("Code", "nvarchar(100)", False), ("Description", "nvarchar(250)", True)],
        pk=["Id"], fks=[]),
    "RolePermission": dict(
        columns=[("RoleId", "int", False), ("PermissionId", "int", False)],
        pk=["RoleId", "PermissionId"], fks=[("RoleId", "Role", True), ("PermissionId", "Permission", True)]),
    "HomeroomAssignment": dict(
        columns=[("Id", "int", False), ("ClassId", "int", False), ("StaffProfileId", "int", False),
                 ("EffectiveFrom", "date", False), ("EffectiveTo", "date", True)],
        pk=["Id"], fks=[("ClassId", "Class", True), ("StaffProfileId", "StaffProfile", True)]),
    "RequestStatusHistory": dict(
        columns=[("Id", "int", False), ("AdministrativeRequestId", "int", False), ("FromStatus", "int", True),
                 ("ToStatus", "int", False), ("ActorUserId", "int", False), ("Note", "nvarchar(1000)", True),
                 ("ChangedAt", "datetime2", False)],
        pk=["Id"], fks=[("AdministrativeRequestId", "AdministrativeRequest", True), ("ActorUserId", "User", True)]),
    "RequestAttachment": dict(
        columns=[("Id", "int", False), ("AdministrativeRequestId", "int", False), ("FileName", "nvarchar(255)", False),
                 ("StorageKey", "nvarchar(500)", False), ("ContentType", "nvarchar(100)", False),
                 ("FileSizeBytes", "bigint", False), ("UploadedByUserId", "int", False),
                 ("UploadedAt", "datetime2", False)],
        pk=["Id"], fks=[("AdministrativeRequestId", "AdministrativeRequest", True),
                        ("UploadedByUserId", "User", True)]),
    "IssuedDocument": dict(
        columns=[("Id", "int", False), ("DocumentRequestDetailId", "int", False),
                 ("RequestAttachmentId", "int", True), ("CertificateNumber", "nvarchar(100)", False),
                 ("DigitalSignatureInfo", "nvarchar(500)", True), ("IssuedDate", "datetime2", False),
                 ("IssuedByUserId", "int", False)],
        pk=["Id"], fks=[("DocumentRequestDetailId", "DocumentRequestDetail", True),
                        ("RequestAttachmentId", "RequestAttachment", False), ("IssuedByUserId", "User", True)]),
    "Announcement": dict(
        columns=[("Id", "int", False), ("CreatedByUserId", "int", False), ("Title", "nvarchar(200)", False),
                 ("Content", "nvarchar(4000)", False), ("AudienceRule", "nvarchar(200)", False),
                 ("RequiresAcknowledgement", "bit", False), ("PublishAt", "datetime2", True), ("Status", "int", False)],
        pk=["Id"], fks=[("CreatedByUserId", "User", True)]),
}

# --- feature groups (layout order) ------------------------------------------------------------------------------
GROUPS = [
    ("Accounts and access", ["User", "Role", "UserRole", "Permission", "RolePermission", "VerificationToken",
                             "StaffProfile", "AccountRequest", "AccountRequestItem", "Notification", "AuditLog"]),
    ("Students and guardians", ["Guardian", "Student", "StudentGuardian"]),
    ("School years and classes", ["SchoolYear", "SchoolCalendarDay", "Class", "HomeroomAssignment",
                                  "ClassAssignment", "ClassSchedule"]),
    ("Attendance", ["AttendanceRecord", "AbsenceContactNote"]),
    ("Lunch and boarding", ["LunchServiceDay", "LunchRegistration", "BoardingIncident"]),
    ("Requests", ["AdministrativeRequest", "RequestStatusHistory", "RequestAttachment", "LeaveRequest",
                  "ClassTransferDetail", "DocumentRequestDetail", "IssuedDocument"]),
    ("Communication", ["Announcement", "ClassPost", "PostAttachment", "PostComment", "PostReaction",
                       "StudentEvaluation"]),
]

# --- relationship names: (table, FK column) -> verb, read "<parent> <verb> <table>" ------------------------------
VERBS = {
    ("UserRole", "UserId"): "has",
    ("UserRole", "RoleId"): "assigns",
    ("RolePermission", "RoleId"): "has",
    ("RolePermission", "PermissionId"): "grants",
    ("VerificationToken", "UserId"): "verifies",
    ("Notification", "UserId"): "receives",
    ("AuditLog", "UserId"): "records",
    ("Announcement", "CreatedByUserId"): "publishes",
    ("StaffProfile", "UserId"): "is",
    ("Guardian", "UserId"): "is",
    ("AccountRequest", "RequestedByUserId"): "sends",
    ("AccountRequest", "FollowsUpRequestId"): "resubmit",      # a follow-up request resubmits rejected rows (UC-67 A2)
    ("AccountRequestItem", "AccountRequestId"): "contains",
    ("AccountRequestItem", "GuardianId"): "asks for",
    ("StudentGuardian", "GuardianId"): "links",
    ("StudentGuardian", "StudentId"): "links",
    ("SchoolCalendarDay", "SchoolYearId"): "contains",
    ("Class", "SchoolYearId"): "contains",
    ("HomeroomAssignment", "ClassId"): "has",
    ("HomeroomAssignment", "StaffProfileId"): "serves in",
    ("ClassAssignment", "ClassId"): "holds",
    ("ClassAssignment", "StudentId"): "has",
    ("ClassSchedule", "ClassId"): "follows",
    ("AttendanceRecord", "ClassId"): "groups",
    ("AttendanceRecord", "StudentId"): "has",
    ("AttendanceRecord", "LeaveRequestId"): "excuses",
    ("AbsenceContactNote", "AttendanceRecordId"): "follows up",
    ("LunchRegistration", "StudentId"): "registers",
    ("BoardingIncident", "StudentId"): "concerns",
    ("AdministrativeRequest", "StudentId"): "is about",
    ("AdministrativeRequest", "RequesterUserId"): "submits",
    ("RequestStatusHistory", "AdministrativeRequestId"): "records",
    ("RequestAttachment", "AdministrativeRequestId"): "carries",
    ("LeaveRequest", "AdministrativeRequestId"): "details",
    ("ClassTransferDetail", "AdministrativeRequestId"): "details",
    ("DocumentRequestDetail", "AdministrativeRequestId"): "details",
    ("IssuedDocument", "DocumentRequestDetailId"): "results in",
    ("ClassPost", "ClassId"): "has",
    ("PostAttachment", "PostId"): "carries",
    ("PostComment", "PostId"): "receives",
    ("PostReaction", "PostId"): "receives",
    ("StudentEvaluation", "StudentId"): "evaluates",
    ("StudentEvaluation", "ClassId"): "collects",
    ("StudentEvaluation", "AcknowledgedByGuardianId"): "acknowledges",
    ("BoardingIncident", "ClassId"): "logs",
    ("Class", "HomeroomTeacherId"): "leads",
    ("ClassSchedule", "SchoolYearId"): "dates",
    ("ClassSchedule", "TeacherStaffId"): "teaches",
    ("ClassTransferDetail", "FromClassId"): "leaves",
    ("ClassTransferDetail", "ToClassId"): "receives",
    ("IssuedDocument", "RequestAttachmentId"): "stores",
}
DEFAULT_VERB = "has"

# --- conceptual links without a foreign key ------------------------------------------------------------------------
# Relationships the conceptual ERD (1.4.5) shows although the app has no foreign key for them, because it matches the
# rows another way. The logical ERD (1.4.6) does not draw them: it shows the tables as they are.
# (table, matching column, referenced entity, verb, every row has one)
CONCEPTUAL_LINKS = [
    # a lunch registration is a meal on one service day; the app matches them by date (LunchRegistration.Date)
    ("LunchRegistration", "Date", "LunchServiceDay", "serves", True),
]
