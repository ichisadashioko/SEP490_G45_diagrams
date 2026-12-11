"""Figure 3.9.1 - E-Contact Book class diagram (UC-61 to UC-64).

The controller shows who may call what: the homeroom Teacher writes; Parents read their child's class and comment;
Office Staff and the School Board read the contact book of any class and change nothing (UC-62 A3, UC-63, BR-57).
"""
from common import out
from sawpdraw.classdiag import ClassDiagram


def main():
    cd = ClassDiagram()
    cd.cls('cc', 'ContactBookController', 20, 20, 'controller', color='orange',
           attrs=['read: Teacher, Parent, OfficeStaff, SchoolBoard', 'write: homeroom Teacher; comment: Parent',
                  'OfficeStaff, SchoolBoard: any class, read only'],
           ops=['+ GetPosts(classId) · UploadAttachment(file)', '+ CreatePost · UpdatePost · DeletePost',
                '+ TogglePin(id) · ToggleCommentsLock(id)', '+ AddComment · DeleteComment · ToggleReaction',
                '+ GetEvaluationRoster(classId, week)', '+ SaveEvaluation · Finalize · Unlock · FinalizeWeek',
                '+ GetStudentEvaluations(studentId)', '+ Acknowledge(id, dto)'])
    cd.cls('cs', 'EContactBookService', 450, 20, 'service · IEContactBookService', color='green',
           ops=['+ GetClassPostsAsync(user, classId)', '+ CreateClassPostAsync(teacher, dto)',
                '+ AddCommentAsync(user, postId, dto)', '+ DeleteCommentAsync(user, commentId)',
                '+ ToggleReactionAsync(user, postId, type)',
                '+ GetClassEvaluationsRosterAsync(teacher, classId, week)',
                '+ CreateOrUpdateEvaluationAsync(teacher, dto)', '+ FinalizeEvaluationAsync(teacher, id)',
                '+ AcknowledgeEvaluationAsync(guardian, id, dto)', '+ CanAccessAttachmentAsync(user, path)'])
    cd.cls('fs', 'IFileStorageService', 880, 20, 'interface · infrastructure', color='purple',
           ops=['+ SaveFileAsync(stream, name, folder)', '+ GetFileAsync(path)'])
    cd.cls('n', 'Notification', 880, 190, 'entity', color='blue', attrs=['+ UserId, Title, Content', '+ Type, LinkUrl'])
    cd.cls('post', 'ClassPost', 20, 560, 'entity', color='blue',
           attrs=['+ ClassId · AuthorUserId', '+ Title · Content · Category', '+ IsPinned · AllowComments'])
    cd.cls('att', 'PostAttachment', 20, 760, 'entity', color='blue',
           attrs=['+ PostId · FileUrl · FileName', '+ FileType · FileSizeBytes'])
    cd.cls('com', 'PostComment', 330, 760, 'entity', color='blue', attrs=['+ PostId · UserId', '+ Content'])
    cd.cls('rea', 'PostReaction', 600, 760, 'entity', color='blue', attrs=['+ PostId · UserId', '+ ReactionType'])
    cd.cls('ev', 'StudentEvaluation', 450, 560, 'entity', color='blue',
           attrs=['+ StudentId · ClassId · SchoolYearId', '+ TeacherUserId · WeekNumber', '+ Rating · BadgesJson · TeacherNote',
                  '+ IsFinalized · FinalizedAt?', '+ IsAcknowledged · ParentFeedback?'])

    G = 90
    cd.move('cc', 20, 20)
    cd.move('cs', cd.right('cc') + G, 20)
    cd.move('fs', cd.right('cs') + G, 20)
    cd.move('n', cd.right('cs') + G, cd.bottom('fs') + 30)
    y1 = max(cd.bottom('cs'), cd.bottom('cc'), cd.bottom('n')) + 70
    cd.move('post', 20, y1)
    y2 = cd.bottom('post') + 60
    cd.move('att', 20, y2)
    cd.move('com', cd.right('att') + 50, y2)
    cd.move('rea', cd.right('com') + 50, y2)
    cd.move('ev', cd.right('rea') + 80, y1)
    cd.move('post', cd.box('com')['x'] + (cd.box('com')['w'] - cd.box('post')['w']) / 2, y1)

    cd.rel('cc', 'cs', 'dep', '«use»', at=70)
    cd.rel('cs', 'fs', 'dep', None, 'r', 'l', at=60)
    cd.rel('cs', 'n', 'dep', '«create»', 'r', 'l')
    cd.rel('cs', 'post', 'dep', None, 'b', 't')
    cd.rel('cs', 'ev', 'dep', None, 'b', 't')
    cd.rel('post', 'att', 'comp', None, 'b', 't')
    cd.rel('post', 'com', 'comp', None, 'b', 't')
    cd.rel('post', 'rea', 'comp', None, 'b', 't')
    cd.render(out('fig_3_9_1_contact_book_classes.png'))


if __name__ == '__main__':
    main()
