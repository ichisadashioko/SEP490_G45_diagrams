"""SAWP data model for the ERD figures (1.4.5 conceptual, 1.4.6 logical).

Source: the EF Core model of the team code (code/SAWP.Backend, ApplicationDbContextModelSnapshot.cs, local
checkout of 25/11/2026) for every table that exists there - names, columns and SQL Server types as in the code -
plus the SRS changes treated as accepted:
  - class-setup proposal: SchoolYear.Status (Draft/Active/Archived) instead of IsActive; Class.ReviewStatus,
    ReviewedByUserId, ReviewedAt; User.IsEnabled (BR-73); User.Username dropped (sign in by email, BR-01);
    automatic placement removed, so PlacementPlan,
    PlacementPlanItem and Class.IsPlacementPublished are left out;
  - SSAWP-177 (monthly quota / waitlist out of scope): LunchMonthlyQuota and LunchRegistration.IsWaitlisted are
    left out.
Entities the SRS requires but the code does not have yet (kept, so the ERD matches the SRS entity table):
Permission, RolePermission (UC-54), HomeroomAssignment (UC-15 history), RequestStatusHistory (UC-43),
RequestAttachment, IssuedDocument (UC-42), Announcement (UC-47). Their columns follow the SRS entity table.

ENTITIES: name -> list of (key, column, type); key is "PK", "FK", "PK, FK" or "".
RELS: (child, parent, verb, parent_optional) - one parent row to many child rows.
"""

E = {}


def ent(name, *cols):
    E[name] = [tuple(c) if isinstance(c, tuple) else ("", *c.split(": ")) for c in cols]


PK = lambda c, t="int": ("PK", c, t)  # noqa: E731
FK = lambda c, t="int": ("FK", c, t)  # noqa: E731

# --- accounts and access -------------------------------------------------------------------------
ent("User", PK("Id"), "Email: nvarchar(256)", "EmailVerifiedAt: datetime2",
    "PasswordHash: nvarchar(max)", "FullName: nvarchar(150)", "PhoneNumber: nvarchar(20)", "Status: int",
    "IsEnabled: bit", "MustChangePassword: bit", "SessionVersion: int", "CreatedAt: datetime2",
    "UpdatedAt: datetime2")
ent("Role", PK("Id"), "Name: nvarchar(50)", "Description: nvarchar(250)")
ent("UserRole", ("PK, FK", "UserId", "int"), ("PK, FK", "RoleId", "int"), "AssignedAt: datetime2")
ent("Permission", PK("Id"), "Code: nvarchar(100)", "Description: nvarchar(250)")
ent("RolePermission", ("PK, FK", "RoleId", "int"), ("PK, FK", "PermissionId", "int"))
ent("VerificationToken", PK("Id"), FK("UserId"), "Purpose: int", "TokenHash: nvarchar(64)",
    "NewEmail: nvarchar(256)", "ExpiresAt: datetime2", "UsedAt: datetime2", "CreatedAt: datetime2")
ent("Notification", PK("Id"), FK("UserId"), "Type: nvarchar(50)", "Title: nvarchar(200)",
    "Content: nvarchar(1000)", "LinkUrl: nvarchar(500)", "ReferenceKey: nvarchar(100)", "IsRead: bit",
    "CreatedAt: datetime2")
ent("AuditLog", PK("Id"), FK("UserId"), "Action: nvarchar(100)", "EntityName: nvarchar(100)",
    "EntityId: nvarchar(50)", "OldValues: nvarchar(max)", "NewValues: nvarchar(max)", "IpAddress: nvarchar(50)",
    "Timestamp: datetime2")
ent("Announcement", PK("Id"), FK("CreatedByUserId"), "Title: nvarchar(200)", "Content: nvarchar(4000)",
    "AudienceRule: nvarchar(200)", "RequiresAcknowledgement: bit", "PublishAt: datetime2", "Status: int")
ent("StaffProfile", PK("Id"), FK("UserId"), "StaffCode: nvarchar(50)", "Department: nvarchar(100)",
    "Position: nvarchar(100)", "IsHomeroomTeacher: bit", "CreatedAt: datetime2")
ent("Guardian", PK("Id"), FK("UserId"), "FullName: nvarchar(150)", "IdentityCardNumber: nvarchar(50)",
    "PhoneNumber: nvarchar(20)", "Email: nvarchar(256)", "Address: nvarchar(250)", "Occupation: nvarchar(100)",
    "CreatedAt: datetime2")
ent("AccountRequest", PK("Id"), FK("RequestedByUserId"), FK("FollowsUpRequestId"), "Title: nvarchar(200)",
    "Reason: int", "Note: nvarchar(1000)", "Source: int", "SourceReference: nvarchar(260)", "Status: int",
    "SubmittedAt: datetime2", "CompletedAt: datetime2", "CreatedAt: datetime2")
ent("AccountRequestItem", PK("Id"), FK("AccountRequestId"), FK("GuardianId"), FK("CreatedUserId"),
    FK("DecidedByUserId"), "Email: nvarchar(256)", "CheckResult: int", "Status: int", "Reason: nvarchar(500)",
    "DecidedAt: datetime2")

# --- students, years and classes -----------------------------------------------------------------
ent("Student", PK("Id"), "StudentCode: nvarchar(50)", "FullName: nvarchar(150)", "DateOfBirth: datetime2",
    "Gender: nvarchar(10)", "EnrollmentDate: datetime2", "ResidentialArea: nvarchar(200)",
    "IsSpecialNeeds: bit", "SpecialNeedsNotes: nvarchar(250)", "AvatarUrl: nvarchar(max)",
    "Status: nvarchar(50)", "CreatedAt: datetime2")
ent("StudentGuardian", ("PK, FK", "StudentId", "int"), ("PK, FK", "GuardianId", "int"), "Relationship: int",
    "IsPrimaryContact: bit")
ent("SchoolYear", PK("Id"), "YearName: nvarchar(50)", "StartDate: datetime2", "EndDate: datetime2",
    "Status: int")
ent("SchoolCalendarDay", PK("Id"), FK("SchoolYearId"), "Date: datetime2", "IsSchoolDay: bit",
    "Note: nvarchar(250)")
ent("Class", PK("Id"), FK("SchoolYearId"), "ClassName: nvarchar(50)", "Grade: int", "Capacity: int",
    "RoomNumber: nvarchar(50)", "Status: nvarchar(50)", "ReviewStatus: int", FK("ReviewedByUserId"),
    "ReviewedAt: datetime2")
ent("HomeroomAssignment", PK("Id"), FK("ClassId"), FK("StaffProfileId"), "EffectiveFrom: date",
    "EffectiveTo: date")
ent("ClassAssignment", PK("Id"), FK("StudentId"), FK("ClassId"), "AcademicYear: nvarchar(50)",
    "StartDate: datetime2", "EndDate: datetime2", "IsActive: bit")
ent("ClassSchedule", PK("Id"), FK("ClassId"), FK("SchoolYearId"), FK("TeacherStaffId"), "DayOfWeek: int",
    "Period: tinyint", "Subject: nvarchar(100)", "EffectiveFrom: date", "EffectiveTo: date", "IsActive: bit")

# --- attendance and lunch ------------------------------------------------------------------------
ent("AttendanceRecord", PK("Id"), FK("StudentId"), FK("ClassId"), "Date: date", "Session: int", "Status: int",
    FK("LeaveRequestId"), "Remarks: nvarchar(500)", "CorrectionReason: nvarchar(500)", FK("RecordedByUserId"),
    FK("UpdatedByUserId"), FK("AbsenceNoticeSentByUserId"), "AbsenceNoticeSentAt: datetime2",
    "CreatedAt: datetime2", "UpdatedAt: datetime2")
ent("LunchServiceDay", PK("Id"), "Date: datetime2", "IsServing: bit", "CutoffTime: time", "IsLocked: bit",
    "LockedAt: datetime2", "Remarks: nvarchar(250)")
ent("LunchRegistration", PK("Id"), FK("StudentId"), "Date: date", "MealType: int", "IsActive: bit",
    "CancellationSource: int", "CancellationReason: nvarchar(300)", FK("CancelledByUserId"),
    "CancelledAt: datetime2", "Remarks: nvarchar(250)", "CreatedAt: datetime2")
ent("BoardingIncident", PK("Id"), FK("StudentId"), FK("ClassId"), "Date: date", "IncidentType: nvarchar(50)",
    "Note: nvarchar(1000)", FK("RecordedByUserId"), "CreatedAt: datetime2")

# --- administrative requests ---------------------------------------------------------------------
ent("AdministrativeRequest", PK("Id"), "RequestNumber: nvarchar(50)", "RequestType: nvarchar(100)",
    FK("StudentId"), FK("RequesterUserId"), "Status: int", "SubmissionDate: datetime2", FK("ReviewerUserId"),
    "ReviewerNotes: nvarchar(1000)", "RequiresAmendment: bit", "AmendmentNotes: nvarchar(1000)",
    "SchoolBoardApprovedAt: datetime2", "SchoolBoardNotes: nvarchar(1000)", "ProcessedDate: datetime2")
ent("RequestStatusHistory", PK("Id"), FK("AdministrativeRequestId"), "FromStatus: int", "ToStatus: int",
    FK("ActorUserId"), "Note: nvarchar(1000)", "ChangedAt: datetime2")
ent("RequestAttachment", PK("Id"), FK("AdministrativeRequestId"), "FileName: nvarchar(255)",
    "StorageKey: nvarchar(500)", "ContentType: nvarchar(100)", "FileSizeBytes: bigint", FK("UploadedByUserId"),
    "UploadedAt: datetime2")
ent("LeaveRequest", PK("Id"), FK("AdministrativeRequestId"), "StartDate: datetime2", "EndDate: datetime2",
    "Session: int", "Reason: nvarchar(500)", "KeepLunchService: bit", "IsLunchCancelled: bit",
    "DoctorNoteAttachmentUrl: nvarchar(4000)")
ent("ClassTransferDetail", PK("Id"), FK("AdministrativeRequestId"), FK("FromClassId"), FK("ToClassId"),
    "TransferReason: nvarchar(1000)", "StaffRecommendation: nvarchar(1000)", "TargetClassCapacitySnapshot: int",
    "EffectiveDate: datetime2", "IsExecuted: bit", "ExecutedAt: datetime2")
ent("DocumentRequestDetail", PK("Id"), FK("AdministrativeRequestId"), "DocumentType: nvarchar(150)",
    "Purpose: nvarchar(1000)", "NumberOfCopies: int", "IsPaperCopyRequested: bit",
    "StaffEndorsement: nvarchar(1000)", "DocumentContentDraft: nvarchar(max)")
ent("IssuedDocument", PK("Id"), FK("DocumentRequestDetailId"), FK("RequestAttachmentId"),
    "CertificateNumber: nvarchar(100)", "DigitalSignatureInfo: nvarchar(500)", "IssuedDate: datetime2",
    FK("IssuedByUserId"))

# --- class feed and evaluations ------------------------------------------------------------------
ent("ClassPost", PK("Id"), FK("ClassId"), FK("AuthorUserId"), "Title: nvarchar(250)", "Content: nvarchar(4000)",
    "Category: nvarchar(50)", "IsPinned: bit", "AllowComments: bit", "CreatedAt: datetime2",
    "UpdatedAt: datetime2")
ent("PostAttachment", PK("Id"), FK("PostId"), "FileName: nvarchar(255)", "FileType: nvarchar(50)",
    "FileUrl: nvarchar(500)", "FileSizeBytes: bigint", "CreatedAt: datetime2")
ent("PostComment", PK("Id"), FK("PostId"), FK("UserId"), "Content: nvarchar(500)", "CreatedAt: datetime2")
ent("PostReaction", PK("Id"), FK("PostId"), FK("UserId"), "ReactionType: nvarchar(50)", "CreatedAt: datetime2")
ent("StudentEvaluation", PK("Id"), FK("StudentId"), FK("ClassId"), FK("TeacherUserId"), "WeekNumber: int",
    "EvaluationDate: datetime2", "Rating: nvarchar(50)", "BadgesJson: nvarchar(1000)",
    "TeacherNote: nvarchar(1500)", "PrivateRemind: nvarchar(500)", "IsAcknowledged: bit",
    FK("AcknowledgedByGuardianId"), "AcknowledgedAt: datetime2", "ParentFeedback: nvarchar(500)",
    "UpdatedAt: datetime2")

ENTITIES = E

# (child, parent, verb, parent optional)
RELS = [
    ("RolePermission", "Permission", "grants", False),
    ("RolePermission", "Role", "has", False),
    ("UserRole", "Role", "assigns", False),
    ("UserRole", "User", "has", False),
    ("VerificationToken", "User", "verifies", False),
    ("Notification", "User", "receives", False),
    ("AuditLog", "User", "records", True),
    ("Announcement", "User", "publishes", False),
    ("StaffProfile", "User", "is", True),
    ("Guardian", "User", "is", True),
    ("AccountRequest", "User", "sends", False),
    ("AccountRequestItem", "AccountRequest", "contains", False),
    ("AccountRequestItem", "Guardian", "asks for", False),
    ("StudentGuardian", "Guardian", "links", False),
    ("StudentGuardian", "Student", "links", False),
    ("SchoolCalendarDay", "SchoolYear", "contains", False),
    ("Class", "SchoolYear", "contains", False),
    ("HomeroomAssignment", "Class", "has", False),
    ("HomeroomAssignment", "StaffProfile", "serves in", False),
    ("ClassAssignment", "Class", "holds", False),
    ("ClassAssignment", "Student", "has", False),
    ("ClassSchedule", "Class", "follows", False),
    ("AttendanceRecord", "Class", "groups", False),
    ("AttendanceRecord", "Student", "has", False),
    ("LunchRegistration", "Student", "registers", False),
    ("LunchRegistration", "LunchServiceDay", "serves", False),
    ("BoardingIncident", "Student", "concerns", False),
    ("AdministrativeRequest", "Student", "is about", False),
    ("AdministrativeRequest", "User", "submits", False),
    ("RequestStatusHistory", "AdministrativeRequest", "records", False),
    ("RequestAttachment", "AdministrativeRequest", "carries", False),
    ("LeaveRequest", "AdministrativeRequest", "details", False),
    ("ClassTransferDetail", "AdministrativeRequest", "details", False),
    ("DocumentRequestDetail", "AdministrativeRequest", "details", False),
    ("IssuedDocument", "DocumentRequestDetail", "results in", False),
    ("ClassPost", "Class", "has", False),
    ("PostAttachment", "ClassPost", "carries", False),
    ("PostComment", "ClassPost", "receives", False),
    ("PostReaction", "ClassPost", "receives", False),
    ("StudentEvaluation", "Student", "evaluates", False),
]
