"""Figure 3.9.3 - Record, finalise and acknowledge a weekly student evaluation (UC-63, UC-64)."""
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
    sd.call('u', 'fe', 'choose the study week')
    sd.call('fe', 'api', 'GET /api/contact-book/classes/{id}/evaluations/roster?week=n')
    sd.call('api', 'svc', 'GetClassEvaluationsRosterAsync(teacherUserId, classId, week)')
    sd.call('svc', 'repo', 'roster and the evaluations of the week')
    sd.call('repo', 'db', 'SELECT ClassAssignments, StudentEvaluations')
    sd.ret('db', 'repo', 'rows')
    sd.ret('svc', 'api', 'roster items')
    sd.ret('api', 'fe', 'students with the status of their evaluation')
    sd.call('u', 'fe', 'write conduct rating, badges and remarks for a student')
    sd.call('fe', 'api', 'POST /api/contact-book/evaluations')
    sd.call('api', 'svc', 'CreateOrUpdateEvaluationAsync (refused when finalised and read)')
    sd.call('svc', 'repo', 'INSERT or UPDATE StudentEvaluations (draft)')
    sd.call('repo', 'db', 'INSERT / UPDATE StudentEvaluations')
    sd.call('u', 'fe', 'finalise one evaluation or the whole week')
    sd.call('fe', 'api', 'POST …/evaluations/{id}/finalize · …/finalize-week')
    sd.call('api', 'svc', 'FinalizeEvaluationAsync · FinalizeWeekEvaluationsAsync → IsFinalized, notify Parent')
    sd.call('p', 'fe', 'EContactBookPage: open the evaluation, write feedback')
    sd.call('fe', 'api', 'POST /api/contact-book/evaluations/{id}/acknowledge {feedback}')
    sd.call('api', 'svc', 'AcknowledgeEvaluationAsync(guardianUserId, id, dto)')
    sd.call('svc', 'repo', 'IsAcknowledged, AcknowledgedAt, AcknowledgedByGuardianId; notify the Teacher')
    sd.render(out('fig_3_9_3_evaluation_seq.png'))


if __name__ == '__main__':
    main()
