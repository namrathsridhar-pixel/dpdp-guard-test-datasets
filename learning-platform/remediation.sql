-- Only for the supplied synthetic lab. Keep table and column definitions unchanged.
BEGIN;
UPDATE training_claims SET payment_reference='DEMO_REFERENCE_ONLY' WHERE payment_reference LIKE 'Card %';
UPDATE claim_audit_logs SET event_detail='Claim received' WHERE event_detail LIKE 'Test payment card %';
UPDATE import_errors SET diagnostic='Redacted input' WHERE diagnostic LIKE 'Card %';
UPDATE notification_queue SET status='Cancelled'
 WHERE status='Queued' AND EXISTS (
 SELECT 1 FROM consent_records c WHERE c.official_id=notification_queue.official_id
 AND c.purpose=notification_queue.purpose AND c.decision='Withdrawn');
COMMIT;
