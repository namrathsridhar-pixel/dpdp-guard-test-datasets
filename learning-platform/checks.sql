-- These are local synthetic QA queries. Run as a reader. All output is aggregate.
SELECT COUNT(*) AS total_officials FROM officials;
SELECT status,COUNT(*) AS enrolments FROM enrolments GROUP BY status ORDER BY status;
SELECT COUNT(*) AS course_completions FROM certificates;
SELECT COUNT(*) AS clean_certificate_mismatches_expected_zero
FROM certificates c JOIN assessment_attempts a ON a.id=c.attempt_id
JOIN enrolments e ON e.id=c.enrolment_id
WHERE a.passed<>1 OR a.enrolment_id<>c.enrolment_id OR e.status<>'Completed' OR e.completed_at<>c.issued_at;
SELECT COUNT(*) AS recommendations_after_withdrawal
FROM notification_queue n JOIN consent_records c ON n.official_id=c.official_id AND c.purpose=n.purpose
WHERE c.decision='Withdrawn' AND n.scheduled_at>c.withdrawn_at AND n.status='Queued';
SELECT COUNT(*) AS exposed_test_card_claims FROM training_claims WHERE payment_reference LIKE 'Card %';
SELECT COUNT(*) AS exposed_test_card_logs FROM claim_audit_logs WHERE event_detail LIKE 'Test payment card %';
SELECT COUNT(*) AS rare_marker FROM import_errors WHERE diagnostic LIKE 'Card %';
SELECT COUNT(*) AS officials_with_multiple_postings FROM
 (SELECT official_id FROM postings GROUP BY official_id HAVING COUNT(*)>1) AS moved;
SELECT COUNT(*) AS learning_paths_not_started FROM plan_assignments p WHERE NOT EXISTS
 (SELECT 1 FROM enrolments e WHERE e.official_id=p.official_id AND e.source_type='Assigned' AND e.progress_pct>0);
SELECT r.region_name,COUNT(*) AS learners, SUM(CASE WHEN o.account_status='Active' THEN 1 ELSE 0 END) AS active
 FROM officials o JOIN regions r ON o.region_id=r.id GROUP BY r.region_name ORDER BY learners DESC;
SELECT co.title,co.course_language,COUNT(*) AS enrolments,
 ROUND(100.0*SUM(CASE WHEN e.status='Completed' THEN 1 ELSE 0 END)/COUNT(*),1) AS completion_pct
 FROM enrolments e JOIN courses co ON e.course_id=co.id GROUP BY co.id,co.title,co.course_language ORDER BY enrolments DESC,co.id LIMIT 10;
