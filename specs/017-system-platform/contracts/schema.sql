-- 017 r1. Empty, isolated SQLite reference database. See data-model.md for Writer checks.
PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
BEGIN IMMEDIATE;
CREATE TABLE workspace(
  space_id TEXT PRIMARY KEY CHECK(length(space_id)>0),
  scope_epoch INTEGER NOT NULL DEFAULT 0 CHECK(scope_epoch>=0),
  release_epoch INTEGER NOT NULL DEFAULT 0 CHECK(release_epoch>=0)
) STRICT;
CREATE TABLE principal(
  space_id TEXT NOT NULL REFERENCES workspace, account_id TEXT NOT NULL,
  identity_generation INTEGER NOT NULL CHECK(identity_generation>0), person_id TEXT NOT NULL,
  PRIMARY KEY(space_id,account_id,identity_generation), UNIQUE(space_id,account_id,identity_generation,person_id)
) STRICT;
CREATE TABLE principal_current(
  space_id TEXT NOT NULL, account_id TEXT NOT NULL, identity_generation INTEGER NOT NULL,
  PRIMARY KEY(space_id,account_id), FOREIGN KEY(space_id,account_id,identity_generation) REFERENCES principal
) STRICT;
CREATE TRIGGER new_identity BEFORE UPDATE ON principal_current WHEN NEW.identity_generation<=OLD.identity_generation
BEGIN SELECT RAISE(ABORT,'identity rollback'); END;
CREATE INDEX aliases ON principal(space_id,person_id);
CREATE TABLE entity(
  space_id TEXT NOT NULL REFERENCES workspace, kind TEXT NOT NULL CHECK(length(kind)>0),
  id TEXT NOT NULL CHECK(length(id)>0), business_key TEXT NOT NULL CHECK(length(business_key)>0),
  owner_id TEXT NOT NULL, PRIMARY KEY(space_id,kind,id), UNIQUE(space_id,kind,business_key)
) STRICT;
-- blob_key addresses immutable sealed bytes. On disposal erase access and bytes, retain only permitted metadata.
CREATE TABLE body_store(
  space_id TEXT NOT NULL REFERENCES workspace, body_id TEXT NOT NULL, retention_domain TEXT NOT NULL,
  blob_key TEXT UNIQUE, size_bytes INTEGER NOT NULL CHECK(size_bytes>=0),
  digest TEXT NOT NULL CHECK(length(digest)=64 AND digest NOT GLOB '*[^a-f0-9]*'),
  erased_at TEXT, CHECK((blob_key IS NULL)=(erased_at IS NOT NULL)), PRIMARY KEY(space_id,body_id)
) STRICT;
CREATE TABLE revision(
  space_id TEXT NOT NULL, rid INTEGER PRIMARY KEY CHECK(rid>0), kind TEXT NOT NULL, id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision BETWEEN 1 AND 9007199254740991),
  previous_rid INTEGER, body_id TEXT NOT NULL, schema_version INTEGER NOT NULL CHECK(schema_version>0),
  UNIQUE(space_id,rid), UNIQUE(space_id,kind,id,revision), UNIQUE(space_id,previous_rid),
  CHECK((revision=1)=(previous_rid IS NULL)),
  FOREIGN KEY(space_id,kind,id) REFERENCES entity,
  FOREIGN KEY(space_id,previous_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,body_id) REFERENCES body_store
) STRICT;
CREATE TRIGGER predecessor BEFORE INSERT ON revision WHEN NEW.revision>1 AND NOT EXISTS(
  SELECT 1 FROM revision WHERE space_id=NEW.space_id AND rid=NEW.previous_rid AND kind=NEW.kind
    AND id=NEW.id AND revision=NEW.revision-1)
BEGIN SELECT RAISE(ABORT,'wrong predecessor'); END;
CREATE TRIGGER fixed_revision BEFORE UPDATE ON revision BEGIN SELECT RAISE(ABORT,'fixed revision'); END;
CREATE TRIGGER keep_revision BEFORE DELETE ON revision BEGIN SELECT RAISE(ABORT,'fixed revision'); END;
CREATE TABLE edge(
  space_id TEXT NOT NULL, consumer_rid INTEGER NOT NULL, path TEXT NOT NULL,
  relation TEXT NOT NULL, input_rid INTEGER NOT NULL, PRIMARY KEY(space_id,consumer_rid,path,relation),
  FOREIGN KEY(space_id,consumer_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,input_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE INDEX impact ON edge(space_id,input_rid,relation,consumer_rid);
CREATE TABLE scan(
  space_id TEXT NOT NULL, read_rid INTEGER NOT NULL, consumer_rid INTEGER NOT NULL,
  scope_rid INTEGER NOT NULL, partition_key TEXT NOT NULL, selector_key TEXT NOT NULL,
  watermark TEXT NOT NULL CHECK(length(watermark)>0), complete INTEGER NOT NULL CHECK(complete IN(0,1)),
  hits INTEGER, result_hash TEXT, PRIMARY KEY(space_id,read_rid),
  CHECK((complete=0 AND hits IS NULL AND result_hash IS NULL) OR
        (complete=1 AND hits IS NOT NULL AND hits>=0 AND result_hash IS NOT NULL
         AND length(result_hash)=64 AND result_hash NOT GLOB '*[^a-f0-9]*')),
  FOREIGN KEY(space_id,read_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,consumer_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,scope_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE INDEX scan_impact ON scan(space_id,scope_rid,partition_key,selector_key,consumer_rid);
CREATE INDEX scan_inputs ON scan(space_id,consumer_rid);
CREATE TABLE segment(
  space_id TEXT NOT NULL, manifest_rid INTEGER NOT NULL, partition_key TEXT NOT NULL,
  shard INTEGER NOT NULL CHECK(shard>=0), body_id TEXT NOT NULL, row_count INTEGER NOT NULL CHECK(row_count>=0),
  watermark TEXT NOT NULL CHECK(length(watermark)>0), PRIMARY KEY(space_id,manifest_rid,partition_key,shard),
  FOREIGN KEY(space_id,manifest_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,body_id) REFERENCES body_store
) STRICT;
CREATE TABLE object_map(
  space_id TEXT NOT NULL, match_id TEXT NOT NULL, object_no TEXT NOT NULL CHECK(length(object_no)>0),
  generation INTEGER NOT NULL CHECK(generation>0), first_rid INTEGER NOT NULL,
  PRIMARY KEY(space_id,match_id,object_no,generation), UNIQUE(space_id,first_rid),
  FOREIGN KEY(space_id,first_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TRIGGER object_identity BEFORE INSERT ON object_map WHEN
  NOT EXISTS(SELECT 1 FROM revision WHERE space_id=NEW.space_id AND kind='18' AND rid=NEW.first_rid AND revision=1)
  OR NOT EXISTS(SELECT 1 FROM entity WHERE space_id=NEW.space_id AND kind='14' AND id=NEW.match_id)
BEGIN SELECT RAISE(ABORT,'object or match mismatch'); END;
CREATE TABLE fact_scope(
  space_id TEXT NOT NULL, fact_rid INTEGER NOT NULL, match_rid INTEGER NOT NULL, manifest_rid INTEGER NOT NULL,
  PRIMARY KEY(space_id,fact_rid), UNIQUE(space_id,match_rid,fact_rid),
  FOREIGN KEY(space_id,fact_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,match_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,manifest_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TABLE tactic_scope(
  space_id TEXT NOT NULL, tactic_rid INTEGER NOT NULL, fact_rid INTEGER NOT NULL,
  PRIMARY KEY(space_id,tactic_rid), UNIQUE(space_id,tactic_rid,fact_rid),
  FOREIGN KEY(space_id,tactic_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,fact_rid) REFERENCES fact_scope
) STRICT;
CREATE TABLE point_map(
  space_id TEXT NOT NULL, match_rid INTEGER NOT NULL, fact_rid INTEGER NOT NULL, tactic_rid INTEGER,
  layer TEXT NOT NULL CHECK(substr(layer,1,1) IN ('M','L')), local_id TEXT NOT NULL, output_version TEXT NOT NULL,
  point_rid INTEGER NOT NULL, CHECK((substr(layer,1,1)='L')=(tactic_rid IS NOT NULL)),
  PRIMARY KEY(space_id,point_rid),
  FOREIGN KEY(space_id,match_rid,fact_rid) REFERENCES fact_scope(space_id,match_rid,fact_rid),
  FOREIGN KEY(space_id,tactic_rid,fact_rid) REFERENCES tactic_scope(space_id,tactic_rid,fact_rid),
  FOREIGN KEY(space_id,point_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE UNIQUE INDEX point_identity ON point_map(space_id,match_rid,fact_rid,ifnull(tactic_rid,0),layer,local_id,output_version);

-- Governance, acceptance and ordinary event delivery.
CREATE TABLE access_grant(
  space_id TEXT NOT NULL, grant_rid INTEGER NOT NULL, generation INTEGER NOT NULL CHECK(generation>0),
  grantee_id TEXT NOT NULL, identity_generation INTEGER NOT NULL, target_rid INTEGER NOT NULL, purpose_key TEXT NOT NULL, scope_key TEXT NOT NULL,
  valid_from TEXT NOT NULL, valid_until TEXT, CHECK(valid_until IS NULL OR valid_from<valid_until),
  PRIMARY KEY(space_id,grant_rid), UNIQUE(space_id,grant_rid,generation),
  UNIQUE(space_id,grantee_id,scope_key,generation),
  FOREIGN KEY(space_id,grantee_id,identity_generation) REFERENCES principal,
  FOREIGN KEY(space_id,grant_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,target_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE INDEX grant_find ON access_grant(space_id,target_rid,grantee_id,purpose_key);
CREATE TABLE grant_parent(
  space_id TEXT NOT NULL, grant_rid INTEGER NOT NULL, generation INTEGER NOT NULL,
  parent_rid INTEGER NOT NULL, parent_generation INTEGER NOT NULL, CHECK(grant_rid<>parent_rid),
  PRIMARY KEY(space_id,grant_rid,parent_rid),
  FOREIGN KEY(space_id,grant_rid,generation) REFERENCES access_grant(space_id,grant_rid,generation),
  FOREIGN KEY(space_id,parent_rid,parent_generation) REFERENCES access_grant(space_id,grant_rid,generation)
) STRICT;
CREATE INDEX descendants ON grant_parent(space_id,parent_rid,parent_generation);
CREATE TABLE audit_event(
  space_id TEXT NOT NULL, event_id TEXT NOT NULL, actor_id TEXT NOT NULL, action TEXT NOT NULL,
  occurred_at TEXT NOT NULL, detail_id TEXT NOT NULL, PRIMARY KEY(space_id,event_id),
  FOREIGN KEY(space_id,detail_id) REFERENCES body_store
) STRICT;
CREATE TRIGGER fixed_audit BEFORE UPDATE ON audit_event BEGIN SELECT RAISE(ABORT,'fixed audit'); END;
CREATE TRIGGER keep_audit BEFORE DELETE ON audit_event BEGIN SELECT RAISE(ABORT,'fixed audit'); END;
CREATE TABLE prohibition(
  space_id TEXT NOT NULL, block_id TEXT NOT NULL, target_rid INTEGER NOT NULL, generation INTEGER,
  event_id TEXT NOT NULL, disposition_rid INTEGER NOT NULL, PRIMARY KEY(space_id,block_id),
  FOREIGN KEY(space_id,target_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,target_rid,generation) REFERENCES access_grant(space_id,grant_rid,generation),
  FOREIGN KEY(space_id,event_id) REFERENCES audit_event,
  FOREIGN KEY(space_id,disposition_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE UNIQUE INDEX block_target ON prohibition(space_id,target_rid,ifnull(generation,0));
CREATE TRIGGER block_kind BEFORE INSERT ON prohibition WHEN
  (NEW.generation IS NOT NULL)<>(SELECT kind='N37' FROM revision WHERE space_id=NEW.space_id AND rid=NEW.target_rid)
BEGIN SELECT RAISE(ABORT,'missing or wrong grant pin'); END;
CREATE TRIGGER block_epoch AFTER INSERT ON prohibition BEGIN
  UPDATE workspace SET scope_epoch=scope_epoch+1 WHERE space_id=NEW.space_id;
END;
CREATE TRIGGER fixed_block BEFORE UPDATE ON prohibition BEGIN SELECT RAISE(ABORT,'fixed block'); END;
CREATE TRIGGER keep_block BEFORE DELETE ON prohibition BEGIN SELECT RAISE(ABORT,'fixed block'); END;
CREATE TABLE outbox(
  space_id TEXT NOT NULL, event_id TEXT NOT NULL, recipient TEXT NOT NULL, action TEXT NOT NULL,
  confirmed_at TEXT, PRIMARY KEY(space_id,event_id,recipient,action),
  FOREIGN KEY(space_id,event_id) REFERENCES audit_event
) STRICT;
CREATE INDEX unconfirmed ON outbox(space_id,recipient,event_id) WHERE confirmed_at IS NULL;
CREATE TABLE command_intent(
  space_id TEXT NOT NULL, intent_id TEXT NOT NULL, account_id TEXT NOT NULL, identity_generation INTEGER NOT NULL, person_id TEXT NOT NULL,
  action TEXT NOT NULL, operation_key TEXT NOT NULL, purpose TEXT NOT NULL, authority_id TEXT NOT NULL,
  payload_hash TEXT NOT NULL CHECK(length(payload_hash)=64 AND payload_hash NOT GLOB '*[^a-f0-9]*'),
  body_id TEXT, PRIMARY KEY(space_id,intent_id), UNIQUE(space_id,account_id,action,operation_key),
  FOREIGN KEY(space_id,account_id,identity_generation,person_id) REFERENCES principal(space_id,account_id,identity_generation,person_id),
  FOREIGN KEY(space_id,authority_id) REFERENCES body_store,
  FOREIGN KEY(space_id,body_id) REFERENCES body_store
) STRICT;
CREATE TRIGGER live_identity BEFORE INSERT ON command_intent WHEN NOT EXISTS(
  SELECT 1 FROM principal_current WHERE space_id=NEW.space_id AND account_id=NEW.account_id
    AND identity_generation=NEW.identity_generation)
BEGIN SELECT RAISE(ABORT,'old identity'); END;
CREATE TABLE dispatch_fence(
  space_id TEXT NOT NULL, intent_id TEXT NOT NULL, closed_generation INTEGER NOT NULL CHECK(closed_generation>0),
  proof_id TEXT NOT NULL, PRIMARY KEY(space_id,intent_id,closed_generation),
  FOREIGN KEY(space_id,intent_id) REFERENCES command_intent,
  FOREIGN KEY(space_id,proof_id) REFERENCES audit_event
) STRICT;
CREATE TABLE receipt(
  space_id TEXT NOT NULL, receipt_id TEXT NOT NULL, intent_id TEXT NOT NULL, dispatch_generation INTEGER NOT NULL,
  state TEXT NOT NULL, ref_rid INTEGER, event_id TEXT NOT NULL, PRIMARY KEY(space_id,receipt_id),
  UNIQUE(space_id,intent_id), FOREIGN KEY(space_id,intent_id) REFERENCES command_intent,
  FOREIGN KEY(space_id,ref_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,event_id) REFERENCES audit_event
) STRICT;
CREATE VIEW dispatch_next AS
  SELECT c.space_id,c.intent_id,c.body_id,coalesce(max(f.closed_generation),0)+1 AS generation
  FROM command_intent c LEFT JOIN dispatch_fence f USING(space_id,intent_id)
  WHERE NOT EXISTS(SELECT 1 FROM receipt r WHERE r.space_id=c.space_id AND r.intent_id=c.intent_id)
  GROUP BY c.space_id,c.intent_id,c.body_id;
CREATE TRIGGER close_once BEFORE INSERT ON dispatch_fence WHEN NOT EXISTS(
  SELECT 1 FROM dispatch_next WHERE space_id=NEW.space_id AND intent_id=NEW.intent_id AND generation=NEW.closed_generation)
BEGIN SELECT RAISE(ABORT,'not open'); END;
CREATE TRIGGER accept_once BEFORE INSERT ON receipt WHEN NOT EXISTS(
  SELECT 1 FROM dispatch_next WHERE space_id=NEW.space_id AND intent_id=NEW.intent_id
    AND generation=NEW.dispatch_generation AND body_id IS NOT NULL)
BEGIN SELECT RAISE(ABORT,'not open or unbound'); END;

-- Work. The request domain encodes space and issuer. run_rid pins the start of 67.
CREATE TABLE task(
  space_id TEXT NOT NULL, task_rid INTEGER NOT NULL, request_domain TEXT NOT NULL, request_key TEXT NOT NULL,
  batch_rid INTEGER, item_key TEXT, item_generation INTEGER,
  PRIMARY KEY(space_id,task_rid), UNIQUE(request_domain,request_key), UNIQUE(space_id,batch_rid,item_key,item_generation),
  CHECK((batch_rid IS NULL AND item_key IS NULL AND item_generation IS NULL) OR
    (batch_rid IS NOT NULL AND item_key IS NOT NULL AND item_generation IS NOT NULL AND item_generation>0)),
  FOREIGN KEY(space_id,task_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,batch_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TRIGGER batch_anchor BEFORE INSERT ON task WHEN NEW.batch_rid IS NOT NULL AND NOT EXISTS(
  SELECT 1 FROM revision WHERE space_id=NEW.space_id AND rid=NEW.batch_rid AND kind='ER03' AND revision=1)
BEGIN SELECT RAISE(ABORT,'batch must use first revision'); END;
CREATE TABLE task_plan(
  space_id TEXT NOT NULL, task_rid INTEGER NOT NULL, plan_rid INTEGER NOT NULL,
  runnable INTEGER NOT NULL CHECK(runnable IN (0,1)), PRIMARY KEY(space_id,task_rid,plan_rid),
  FOREIGN KEY(space_id,task_rid) REFERENCES task, FOREIGN KEY(space_id,plan_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TABLE job_run(
  space_id TEXT NOT NULL, run_rid INTEGER NOT NULL, task_rid INTEGER NOT NULL, run_no INTEGER NOT NULL CHECK(run_no>0),
  run_key TEXT NOT NULL, plan_rid INTEGER NOT NULL, ended_at TEXT, PRIMARY KEY(space_id,run_rid), UNIQUE(space_id,task_rid,run_no),
  UNIQUE(space_id,task_rid,run_rid), UNIQUE(space_id,run_rid,run_key),
  FOREIGN KEY(space_id,task_rid,plan_rid) REFERENCES task_plan,
  FOREIGN KEY(space_id,run_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TRIGGER frozen_plan BEFORE INSERT ON job_run WHEN NOT EXISTS(
  SELECT 1 FROM task_plan WHERE space_id=NEW.space_id AND task_rid=NEW.task_rid
    AND plan_rid=NEW.plan_rid AND runnable=1)
BEGIN SELECT RAISE(ABORT,'no runnable plan'); END;
CREATE UNIQUE INDEX one_run ON job_run(space_id,task_rid,plan_rid) WHERE ended_at IS NULL;
CREATE TABLE work(
  space_id TEXT NOT NULL, run_rid INTEGER NOT NULL, shard TEXT NOT NULL, step TEXT NOT NULL,
  lease_generation INTEGER NOT NULL CHECK(lease_generation>=0), state TEXT NOT NULL,
  PRIMARY KEY(space_id,run_rid,shard,step), FOREIGN KEY(space_id,run_rid) REFERENCES job_run
) STRICT;
CREATE TABLE attempt(
  space_id TEXT NOT NULL, attempt_rid INTEGER NOT NULL, task_rid INTEGER NOT NULL, run_rid INTEGER NOT NULL,
  shard TEXT NOT NULL, step TEXT NOT NULL, attempt_no INTEGER NOT NULL CHECK(attempt_no>0),
  lease_generation INTEGER NOT NULL CHECK(lease_generation>0), executor_id TEXT NOT NULL,
  lease_until TEXT NOT NULL, mode TEXT NOT NULL CHECK(mode IN('真实','模拟','复用')), ended_at TEXT,
  PRIMARY KEY(space_id,attempt_rid), UNIQUE(space_id,task_rid,attempt_rid),
  UNIQUE(space_id,run_rid,shard,step,attempt_no), UNIQUE(space_id,run_rid,shard,step,lease_generation),
  FOREIGN KEY(space_id,attempt_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,task_rid,run_rid) REFERENCES job_run(space_id,task_rid,run_rid),
  FOREIGN KEY(space_id,run_rid,shard,step) REFERENCES work
) STRICT;
CREATE UNIQUE INDEX one_holder ON attempt(space_id,run_rid,shard,step) WHERE ended_at IS NULL;
CREATE INDEX expiry ON attempt(lease_until,space_id) WHERE ended_at IS NULL;
CREATE VIEW holder AS
  SELECT a.* FROM attempt a JOIN work w USING(space_id,run_rid,shard,step,lease_generation)
  JOIN job_run j ON j.space_id=a.space_id AND j.run_rid=a.run_rid
  WHERE a.ended_at IS NULL AND w.state='running' AND j.ended_at IS NULL;
CREATE TABLE selected_output(
  space_id TEXT NOT NULL, run_rid INTEGER NOT NULL, shard TEXT NOT NULL, step TEXT NOT NULL,
  item TEXT NOT NULL, port TEXT NOT NULL, attempt_rid INTEGER NOT NULL, output_rid INTEGER NOT NULL, selected_at TEXT NOT NULL,
  PRIMARY KEY(space_id,run_rid,shard,step,item,port),
  FOREIGN KEY(space_id,run_rid,shard,step) REFERENCES work,
  FOREIGN KEY(space_id,attempt_rid) REFERENCES attempt,
  FOREIGN KEY(space_id,output_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TRIGGER current_holder BEFORE INSERT ON selected_output WHEN NOT EXISTS(
  SELECT 1 FROM holder WHERE space_id=NEW.space_id AND run_rid=NEW.run_rid AND shard=NEW.shard
    AND step=NEW.step AND attempt_rid=NEW.attempt_rid AND lease_until>NEW.selected_at)
BEGIN SELECT RAISE(ABORT,'stale attempt'); END;
CREATE TABLE dimension_result(
  space_id TEXT NOT NULL, result_rid INTEGER NOT NULL, run_rid INTEGER NOT NULL,
  subject_rid INTEGER NOT NULL, dimension_rid INTEGER NOT NULL, branch TEXT NOT NULL,
  PRIMARY KEY(space_id,result_rid), UNIQUE(space_id,run_rid,subject_rid,dimension_rid,branch),
  UNIQUE(space_id,result_rid,run_rid), FOREIGN KEY(space_id,result_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,run_rid) REFERENCES job_run, FOREIGN KEY(space_id,subject_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,dimension_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TABLE published_result(
  space_id TEXT NOT NULL, authorized_domain TEXT NOT NULL, run_key TEXT NOT NULL,
  question_branch TEXT NOT NULL, delivery_scope TEXT NOT NULL, result_rid INTEGER NOT NULL, run_rid INTEGER NOT NULL,
  PRIMARY KEY(authorized_domain,run_key,question_branch,delivery_scope),
  FOREIGN KEY(space_id,result_rid,run_rid) REFERENCES dimension_result(space_id,result_rid,run_rid),
  FOREIGN KEY(space_id,run_rid,run_key) REFERENCES job_run(space_id,run_rid,run_key)
) STRICT;

-- Paid sends and accounting. provider + account_key expand core.provider_account.
CREATE TABLE send_intent(
  space_id TEXT NOT NULL, send_intent_id TEXT NOT NULL, task_rid INTEGER NOT NULL, attempt_rid INTEGER NOT NULL,
  provider TEXT NOT NULL, send_key TEXT NOT NULL, account_key TEXT NOT NULL,
  billing_domain TEXT NOT NULL, currency TEXT NOT NULL, state TEXT NOT NULL,
  PRIMARY KEY(space_id,send_intent_id), UNIQUE(provider,send_key),
  UNIQUE(space_id,send_intent_id,provider,account_key,billing_domain),
  UNIQUE(space_id,send_intent_id,billing_domain),
  UNIQUE(space_id,send_intent_id,task_rid,attempt_rid,billing_domain,currency),
  FOREIGN KEY(space_id,task_rid,attempt_rid) REFERENCES attempt(space_id,task_rid,attempt_rid)
) STRICT;
CREATE TRIGGER actual_attempt BEFORE INSERT ON send_intent WHEN NOT EXISTS(
  SELECT 1 FROM holder WHERE space_id=NEW.space_id AND attempt_rid=NEW.attempt_rid AND mode='真实')
BEGIN SELECT RAISE(ABORT,'no active real attempt'); END;
CREATE TABLE pending_item(
  billing_domain TEXT NOT NULL, intent_scope TEXT NOT NULL, item TEXT NOT NULL, port TEXT NOT NULL,
  space_id TEXT NOT NULL, send_intent_id TEXT NOT NULL, PRIMARY KEY(billing_domain,intent_scope,item,port),
  FOREIGN KEY(space_id,send_intent_id,billing_domain) REFERENCES send_intent(space_id,send_intent_id,billing_domain)
) STRICT;
CREATE TABLE model_call(
  space_id TEXT NOT NULL, call_rid INTEGER NOT NULL, send_intent_id TEXT NOT NULL,
  provider TEXT NOT NULL, account_key TEXT NOT NULL, billing_domain TEXT NOT NULL, remote_id TEXT, sent_at TEXT NOT NULL,
  PRIMARY KEY(space_id,call_rid), UNIQUE(space_id,send_intent_id), UNIQUE(provider,account_key,remote_id),
  UNIQUE(space_id,call_rid,send_intent_id), UNIQUE(space_id,call_rid,provider,account_key),
  UNIQUE(space_id,call_rid,billing_domain,provider,account_key,remote_id),
  FOREIGN KEY(space_id,call_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,send_intent_id,provider,account_key,billing_domain)
    REFERENCES send_intent(space_id,send_intent_id,provider,account_key,billing_domain)
) STRICT;
CREATE TABLE provider_receipt(
  provider TEXT NOT NULL, account_key TEXT NOT NULL, source TEXT NOT NULL, event_id TEXT NOT NULL,
  space_id TEXT NOT NULL, call_rid INTEGER NOT NULL, body_id TEXT NOT NULL,
  PRIMARY KEY(provider,account_key,source,event_id),
  FOREIGN KEY(space_id,call_rid,provider,account_key) REFERENCES model_call(space_id,call_rid,provider,account_key),
  FOREIGN KEY(space_id,body_id) REFERENCES body_store
) STRICT;
CREATE TABLE billable_fact(
  space_id TEXT NOT NULL, fact_id TEXT NOT NULL, call_rid INTEGER NOT NULL, billing_domain TEXT NOT NULL,
  provider TEXT NOT NULL, account_key TEXT NOT NULL, remote_id TEXT NOT NULL, charge_item TEXT NOT NULL,
  period TEXT NOT NULL, original_line TEXT NOT NULL, PRIMARY KEY(space_id,fact_id),
  UNIQUE(billing_domain,provider,account_key,remote_id,charge_item,period), UNIQUE(space_id,fact_id,call_rid),
  FOREIGN KEY(space_id,call_rid,billing_domain,provider,account_key,remote_id)
    REFERENCES model_call(space_id,call_rid,billing_domain,provider,account_key,remote_id)
) STRICT;
CREATE TABLE budget(
  space_id TEXT NOT NULL REFERENCES workspace, billing_domain TEXT NOT NULL, currency TEXT NOT NULL,
  level_key TEXT NOT NULL, cap TEXT NOT NULL, held TEXT NOT NULL, spent TEXT NOT NULL,
  version INTEGER NOT NULL CHECK(version>0), PRIMARY KEY(space_id,billing_domain,currency,level_key)
) STRICT;
CREATE TABLE cost_entry(
  space_id TEXT NOT NULL, entry_rid INTEGER NOT NULL, billing_domain TEXT NOT NULL, source TEXT NOT NULL, entry_no TEXT NOT NULL,
  task_rid INTEGER NOT NULL, attempt_rid INTEGER, send_intent_id TEXT, call_rid INTEGER, fact_id TEXT,
  correction_id TEXT, event TEXT NOT NULL CHECK(event IN ('estimate','reserve','settle','release','reverse')),
  amount TEXT NOT NULL CHECK(length(amount)>=10 AND amount NOT GLOB '*[^0-9.]*' AND instr(amount,'.')=length(amount)-8
    AND substr(amount,-8) NOT GLOB '*[^0-9]*'), currency TEXT NOT NULL, linked INTEGER, posted_at TEXT NOT NULL,
  PRIMARY KEY(space_id,entry_rid), UNIQUE(billing_domain,source,entry_no),
  CHECK(send_intent_id IS NULL OR attempt_rid IS NOT NULL),
  CHECK(call_rid IS NULL OR send_intent_id IS NOT NULL),
  CHECK(fact_id IS NULL OR call_rid IS NOT NULL),
  CHECK(event NOT IN ('settle','reverse') OR send_intent_id IS NULL OR fact_id IS NOT NULL),
  CHECK(event NOT IN ('settle','reverse','release') OR linked IS NOT NULL),
  CHECK(event<>'estimate' OR linked IS NULL),
  FOREIGN KEY(space_id,entry_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,task_rid) REFERENCES task,
  FOREIGN KEY(space_id,task_rid,attempt_rid) REFERENCES attempt(space_id,task_rid,attempt_rid),
  FOREIGN KEY(space_id,send_intent_id,task_rid,attempt_rid,billing_domain,currency)
    REFERENCES send_intent(space_id,send_intent_id,task_rid,attempt_rid,billing_domain,currency),
  FOREIGN KEY(space_id,call_rid,send_intent_id) REFERENCES model_call(space_id,call_rid,send_intent_id),
  FOREIGN KEY(space_id,fact_id,call_rid) REFERENCES billable_fact(space_id,fact_id,call_rid),
  FOREIGN KEY(space_id,linked) REFERENCES cost_entry
) STRICT;
-- A money share attributes part of a task-level hold. It never debits a second budget.
CREATE TABLE route_hold(
  space_id TEXT NOT NULL, run_rid INTEGER NOT NULL, branch TEXT NOT NULL, admission_no INTEGER NOT NULL CHECK(admission_no>0),
  unit TEXT NOT NULL, task_rid INTEGER NOT NULL, reserve_rid INTEGER NOT NULL,
  PRIMARY KEY(space_id,run_rid,branch,admission_no,unit), UNIQUE(space_id,reserve_rid),
  FOREIGN KEY(space_id,task_rid,run_rid) REFERENCES job_run(space_id,task_rid,run_rid),
  FOREIGN KEY(space_id,reserve_rid) REFERENCES cost_entry
) STRICT;
CREATE TRIGGER money_route BEFORE INSERT ON route_hold WHEN NOT EXISTS(
  SELECT 1 FROM cost_entry WHERE space_id=NEW.space_id AND entry_rid=NEW.reserve_rid AND event='reserve'
    AND linked IS NULL AND currency=NEW.unit AND task_rid=NEW.task_rid AND attempt_rid IS NULL)
BEGIN SELECT RAISE(ABORT,'invalid route hold'); END;
CREATE TABLE hold_share(
  space_id TEXT NOT NULL, send_intent_id TEXT NOT NULL, reserve_rid INTEGER NOT NULL, amount TEXT NOT NULL,
  PRIMARY KEY(space_id,send_intent_id), FOREIGN KEY(space_id,send_intent_id) REFERENCES send_intent,
  FOREIGN KEY(space_id,reserve_rid) REFERENCES route_hold(space_id,reserve_rid)
) STRICT;
CREATE INDEX by_route ON hold_share(space_id,reserve_rid);
CREATE TRIGGER allocate BEFORE INSERT ON hold_share WHEN NOT EXISTS(
  SELECT 1 FROM route_hold h JOIN cost_entry p ON p.space_id=h.space_id AND p.entry_rid=h.reserve_rid
  JOIN send_intent s ON s.space_id=p.space_id AND s.task_rid=p.task_rid
    AND s.currency=p.currency AND s.billing_domain=p.billing_domain
  JOIN attempt a ON a.space_id=s.space_id AND a.attempt_rid=s.attempt_rid AND a.run_rid=h.run_rid
  WHERE h.space_id=NEW.space_id AND h.reserve_rid=NEW.reserve_rid AND s.send_intent_id=NEW.send_intent_id)
BEGIN SELECT RAISE(ABORT,'wrong route'); END;
CREATE TRIGGER cost_owner BEFORE INSERT ON cost_entry WHEN NEW.linked IS NOT NULL AND NOT EXISTS(
  SELECT 1 FROM cost_entry p WHERE p.space_id=NEW.space_id AND p.entry_rid=NEW.linked
    AND p.task_rid=NEW.task_rid
    AND ((p.attempt_rid IS NEW.attempt_rid AND p.send_intent_id IS NEW.send_intent_id)
      OR (p.attempt_rid IS NULL AND p.event='reserve' AND EXISTS(
        SELECT 1 FROM hold_share h WHERE h.space_id=NEW.space_id
          AND h.reserve_rid=p.entry_rid AND h.send_intent_id=NEW.send_intent_id)))
    AND p.billing_domain=NEW.billing_domain AND p.currency=NEW.currency
    AND ((NEW.event IN ('settle','release') AND p.event='reserve') OR
         (NEW.event='reverse' AND p.event='settle' AND p.call_rid IS NEW.call_rid AND p.fact_id IS NEW.fact_id) OR
         (NEW.event='reserve' AND p.event IN ('settle','reserve'))))
BEGIN SELECT RAISE(ABORT,'wrong cost lineage'); END;
CREATE TRIGGER fixed_cost BEFORE UPDATE ON cost_entry BEGIN SELECT RAISE(ABORT,'fixed entry'); END;
CREATE TRIGGER keep_cost BEFORE DELETE ON cost_entry BEGIN SELECT RAISE(ABORT,'fixed entry'); END;
CREATE UNIQUE INDEX initial_hold ON cost_entry(space_id,send_intent_id)
  WHERE event='reserve' AND linked IS NULL AND send_intent_id IS NOT NULL;
CREATE UNIQUE INDEX first_settlement ON cost_entry(space_id,fact_id)
  WHERE event='settle' AND correction_id IS NULL AND fact_id IS NOT NULL;
CREATE UNIQUE INDEX correction ON cost_entry(space_id,fact_id,correction_id)
  WHERE correction_id IS NOT NULL AND event IN ('settle','reverse');
CREATE INDEX adjustments ON cost_entry(space_id,linked);
CREATE INDEX cost_period ON cost_entry(space_id,billing_domain,currency,posted_at,event);

-- W10. Reserve slots in transaction 1. Commit all events, the marker and deliveries in transaction 2.
CREATE TABLE release_domain(
  space_id TEXT NOT NULL, domain_id TEXT NOT NULL, channel TEXT NOT NULL, build_rid INTEGER NOT NULL,
  use TEXT NOT NULL, partition_key TEXT NOT NULL, PRIMARY KEY(space_id,domain_id),
  UNIQUE(space_id,channel,build_rid,use,partition_key),
  FOREIGN KEY(space_id,build_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TABLE release_group(
  space_id TEXT NOT NULL REFERENCES workspace, group_id TEXT NOT NULL, expected INTEGER NOT NULL CHECK(expected>0),
  failed_at TEXT, PRIMARY KEY(space_id,group_id)
) STRICT;
CREATE TABLE release_slot(
  space_id TEXT NOT NULL, group_id TEXT NOT NULL, domain_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0),
  prior INTEGER NOT NULL CHECK(prior>=0 AND prior<seq), target_rid INTEGER, PRIMARY KEY(space_id,domain_id,seq),
  UNIQUE(space_id,group_id,domain_id), UNIQUE(space_id,group_id,domain_id,seq),
  FOREIGN KEY(space_id,group_id) REFERENCES release_group,
  FOREIGN KEY(space_id,domain_id) REFERENCES release_domain,
  FOREIGN KEY(space_id,target_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TRIGGER reserve_slot BEFORE INSERT ON release_slot WHEN NEW.seq<>(
  SELECT coalesce(max(seq),0)+1 FROM release_slot WHERE space_id=NEW.space_id AND domain_id=NEW.domain_id)
  OR EXISTS(SELECT 1 FROM release_commit WHERE space_id=NEW.space_id AND group_id=NEW.group_id)
  OR EXISTS(SELECT 1 FROM release_group WHERE space_id=NEW.space_id AND group_id=NEW.group_id AND failed_at IS NOT NULL)
BEGIN SELECT RAISE(ABORT,'invalid slot'); END;
CREATE TABLE release_event(
  space_id TEXT NOT NULL, group_id TEXT NOT NULL, domain_id TEXT NOT NULL, seq INTEGER NOT NULL,
  event_rid INTEGER NOT NULL, index_rid INTEGER, PRIMARY KEY(space_id,domain_id,seq),
  UNIQUE(space_id,group_id,domain_id,seq), UNIQUE(space_id,event_rid),
  FOREIGN KEY(space_id,group_id,domain_id,seq) REFERENCES release_slot(space_id,group_id,domain_id,seq),
  FOREIGN KEY(space_id,group_id) REFERENCES release_commit DEFERRABLE INITIALLY DEFERRED,
  FOREIGN KEY(space_id,event_rid) REFERENCES revision(space_id,rid),
  FOREIGN KEY(space_id,index_rid) REFERENCES revision(space_id,rid)
) STRICT;
CREATE TABLE release_commit(
  space_id TEXT NOT NULL, group_id TEXT NOT NULL, committed_at TEXT NOT NULL, PRIMARY KEY(space_id,group_id),
  FOREIGN KEY(space_id,group_id) REFERENCES release_group
) STRICT;
CREATE VIEW release_head AS
  SELECT e.space_id,e.domain_id,max(e.seq) AS seq FROM release_event e JOIN release_commit c USING(space_id,group_id)
    GROUP BY e.space_id,e.domain_id;
CREATE TRIGGER all_slots BEFORE INSERT ON release_commit WHEN
  NOT EXISTS(SELECT 1 FROM release_group g WHERE g.space_id=NEW.space_id AND g.group_id=NEW.group_id
    AND g.failed_at IS NULL AND g.expected=(SELECT count(*) FROM release_slot s
      WHERE s.space_id=g.space_id AND s.group_id=g.group_id))
  OR EXISTS(SELECT 1 FROM release_slot s LEFT JOIN release_event e USING(space_id,group_id,domain_id,seq)
    LEFT JOIN release_head h ON h.space_id=s.space_id AND h.domain_id=s.domain_id
    WHERE s.space_id=NEW.space_id AND s.group_id=NEW.group_id
      AND (e.event_rid IS NULL OR (s.target_rid IS NOT NULL AND e.index_rid IS NULL)
        OR s.prior<>coalesce(h.seq,0)))
BEGIN SELECT RAISE(ABORT,'incomplete group or stale head'); END;
CREATE TRIGGER release_epoch AFTER INSERT ON release_commit BEGIN
  UPDATE workspace SET release_epoch=release_epoch+1 WHERE space_id=NEW.space_id;
END;
CREATE TABLE delivery(
  space_id TEXT NOT NULL, group_id TEXT NOT NULL, domain_id TEXT NOT NULL, seq INTEGER NOT NULL,
  action TEXT NOT NULL, recipient TEXT NOT NULL, confirmed_at TEXT,
  PRIMARY KEY(space_id,group_id,domain_id,seq,action,recipient),
  FOREIGN KEY(space_id,group_id,domain_id,seq) REFERENCES release_event(space_id,group_id,domain_id,seq)
) STRICT;
CREATE TABLE consumer_read(
  space_id TEXT NOT NULL, read_id TEXT NOT NULL, recipient TEXT NOT NULL, domain_id TEXT NOT NULL, seq INTEGER NOT NULL,
  read_at TEXT NOT NULL, PRIMARY KEY(space_id,read_id,recipient,domain_id),
  FOREIGN KEY(space_id,domain_id,seq) REFERENCES release_event
) STRICT;
CREATE TABLE consumer_usage(
  space_id TEXT NOT NULL, read_id TEXT NOT NULL, recipient TEXT NOT NULL, domain_id TEXT NOT NULL,
  path TEXT NOT NULL, consumer_rid INTEGER NOT NULL, PRIMARY KEY(space_id,read_id,recipient,domain_id,path,consumer_rid),
  FOREIGN KEY(space_id,read_id,recipient,domain_id) REFERENCES consumer_read,
  FOREIGN KEY(space_id,consumer_rid) REFERENCES revision(space_id,rid)
) STRICT;
PRAGMA user_version=1;
COMMIT;
