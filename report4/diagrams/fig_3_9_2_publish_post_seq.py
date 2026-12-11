"""Figure 3.9.2 - Publish a class feed post (UC-61), comment on it and remove a comment (UC-62).

Target design (user, 11/12/2026): the homeroom Teacher may remove any comment on a post of the class, not only their
own (UC-62 A1, BR-58); the removal is audit-logged and shows MSG298.
"""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Homeroom Teacher')
    sd.actor('p', 'Parent')
    page(sd, 'fe', 'TeacherContactBookPage', 'React page')
    ctl(sd, 'api', 'ContactBookController')
    svc(sd, 'svc', 'EContactBookService')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'write title and content, attach files or a link, choose pin and allow comments')
    sd.call('fe', 'api', 'POST /api/contact-book/upload-attachment (each file)')
    sd.call('fe', 'api', 'POST /api/contact-book/posts {classId, title, content, attachments, isPinned}')
    sd.self_call('api', '[Authorize(Roles = "Teacher")]')
    sd.call('api', 'svc', 'CreateClassPostAsync(teacherUserId, dto)')
    sd.call('svc', 'repo', 'class; homeroom teacher of the class?')
    sd.call('repo', 'db', 'SELECT Classes, StaffProfiles')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'class')
    with sd.alt('not the homeroom Teacher, or title / content / link / file invalid') as a:
        sd.ret('svc', 'api', 'Fail(MSG10 / MSG01)')
        sd.ret('api', 'fe', '403 / 400 with the reason')
        a.else_('valid')
        sd.call('svc', 'repo', 'INSERT ClassPosts, PostAttachments')
        sd.call('repo', 'db', 'INSERT ClassPosts, PostAttachments')
        sd.ret('db', 'repo', 'committed')
        sd.ret('svc', 'api', 'Ok(ClassPostDto)')
        sd.ret('api', 'fe', '200 OK')
        sd.ret('fe', 'u', 'post shown at the top of the class feed')
    sd.call('p', 'fe', 'EContactBookPage: read the feed, react, comment (1–1000 characters)')
    sd.call('fe', 'api', 'POST /api/contact-book/posts/{id}/comments · …/reactions')
    sd.call('api', 'svc', 'AddCommentAsync · ToggleReactionAsync (child of the class; comments not locked)')
    sd.call('u', 'fe', 'remove an inappropriate comment (UC-62 A1)')
    sd.call('fe', 'api', 'DELETE /api/contact-book/comments/{commentId}')
    sd.call('api', 'svc', 'DeleteCommentAsync(userId, commentId)')
    sd.call('svc', 'repo', 'comment with its post and class; homeroom teacher of the class?')
    sd.call('repo', 'db', 'SELECT PostComments, ClassPosts, Classes')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'svc', 'comment')
    with sd.alt('neither the author nor the homeroom Teacher of the class (BR-58)') as b:
        sd.ret('svc', 'api', 'Fail(MSG10)')
        b.else_('the author, or the homeroom Teacher')
        sd.call('svc', 'repo', 'delete the comment; audit the Teacher\'s removal')
        sd.call('repo', 'db', 'DELETE PostComments; INSERT AuditLogs')
        sd.ret('db', 'repo', 'ok')
        sd.ret('svc', 'api', 'Ok(MSG298)')
    sd.ret('api', 'fe', '200 OK / 403')
    sd.render(out('fig_3_9_2_publish_post_seq.png'))


if __name__ == '__main__':
    main()
