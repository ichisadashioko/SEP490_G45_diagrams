"""Figure 3.6.4 - Apply Approved Class Transfer sequence (UC-39). Planned."""
from common import out
from seq_common import new, page, ctl, svc, repo, db


def main():
    sd = new()
    sd.actor('u', 'Office Staff')
    page(sd, 'fe', 'Processed applications', 'React page')
    ctl(sd, 'api', 'RequestsController')
    svc(sd, 'eng', 'RequestWorkflowEngine')
    repo(sd, 'repo')
    db(sd)
    sd.call('u', 'fe', 'apply an approved transfer, choose the effective date')
    sd.call('fe', 'api', 'POST /api/requests/{id}/apply-transfer {effectiveDate}')
    sd.call('api', 'eng', 'ApplyClassTransferAsync(id, effectiveDate, actor)')
    sd.call('eng', 'repo', 'request + ClassTransferDetail; target class with active assignments')
    sd.call('repo', 'db', 'SELECT …')
    sd.ret('db', 'repo', 'rows')
    sd.ret('repo', 'eng', 'data')
    with sd.alt('request not Approved (BR-38)') as a:
        sd.ret('eng', 'api', 'Fail(MSG09)')
        a.else_('target class full or not in the active year (BR-37)')
        sd.ret('eng', 'api', 'Fail(MSG15)')
        a.else_('valid')
        sd.call('eng', 'repo', 'BeginTransaction')
        sd.call('eng', 'repo', 'close current ClassAssignment (EndDate = effectiveDate − 1, IsActive = false)')
        sd.call('eng', 'repo', 'add ClassAssignment for ToClassId (StartDate = effectiveDate) (BR-18)')
        sd.call('eng', 'repo', 'Status = Completed; history; notify parent (MSG35); audit; Commit')
        sd.call('repo', 'db', 'UPDATE/INSERT ClassAssignments, AdministrativeRequests, …')
        sd.ret('db', 'repo', 'committed')
        sd.ret('repo', 'eng', 'ok')
        sd.ret('eng', 'api', 'Ok(MSG35)')
    sd.ret('api', 'fe', '200 OK / 409')
    sd.ret('fe', 'u', 'toast "Đã cập nhật chuyển lớp cho học sinh."')
    sd.render(out('fig_3_6_4_apply_transfer_seq.png'))


if __name__ == '__main__':
    main()
