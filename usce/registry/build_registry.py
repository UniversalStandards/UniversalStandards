from pathlib import Path
import json
domains = {
'A':[(1,'ATLANTIS Command Center'),(2,'SWARM Operations Manager'),(3,'HITMAN Autonomous Execution Manager'),(4,'Universal AI Model Router'),(26,'Universal Agent Evaluation Laboratory'),(29,'Universal Event and Automation Manager')],
'B':[(5,'Universal Agent Governance (USAG-OEF)'),(27,'Universal Identity and Authorization Manager'),(28,'Universal Decision and Policy Engine')],
'C':[(6,'Universal Repository Operations Manager'),(7,'Autonomous Code Doctor'),(22,'Universal Architecture Guardian'),(32,'Universal Migration and Modernization Engine'),(35,'Universal Release and Deployment Manager')],
'D':[(8,'Universal Testing and Conformance Engine'),(9,'Universal Security and Supply Chain Auditor'),(10,'Universal Production Readiness Inspector'),(23,'Universal Independent Verification Authority')],
'E':[(11,'Universal Project Implementation Register'),(12,'Universal Project Management Dashboard'),(13,'Universal Knowledge and Memory Manager'),(15,'DOCFORGE Universal Documentation Engine')],
'F':[(14,'Universal Technology Intelligence and Integration Advisor'),(24,'Universal Digital Twin and Simulation Engine'),(33,'Universal Executive Intelligence Center'),(34,'Universal Experimentation and Optimization Engine')],
'G':[(16,'Universal MCP Gateway and Tool Registry'),(19,'OmniPhone AI Universal Device Bridge'),(21,'Universal Plugin Factory'),(25,'Universal API and Integration Forge'),(30,'Universal Data Federation Manager')],
'H':[(17,'Universal Systems Observability and Recovery Manager'),(18,'AI Resource, Quota and Cost Optimizer'),(31,'Universal Continuity and Disaster Recovery Manager')],
'I':[(20,'US-SPURS Enterprise Operations Manager')]}
extra = [(36,'Capability discovery and dependency graph','G'),(37,'Agent execution sandbox and isolation','B'),(38,'Prompt injection detection and trust boundaries','B'),(39,'Workload identity and delegated credentials','B'),(40,'Durable execution and checkpointing','A'),(41,'Idempotency and external-state reconciliation','A'),(42,'Distributed resource leases and concurrency control','A'),(43,'Policy enforcement independent of AI models','B'),(44,'Data classification, privacy and retention management','E'),(45,'Offline synchronization and conflict resolution','G'),(46,'Schema evolution and compatibility negotiation','G'),(47,'Human intervention and exception management','B'),(48,'Audit evidence and artifact provenance','D'),(49,'Plugin dependency and licensing management','G'),(50,'Progressive deployment and automated rollback','C'),(51,'Cross-platform portability and migration testing','D'),(52,'Context management and retrieval optimization','E'),(53,'Accessibility and universal user experience','G'),(54,'Incident response and component quarantine','H'),(55,'Performance, latency and capacity management','H')]
p1 = {4,13,14,15,19,20,24,26,30,32,33,34,45,49,50,51,52,53,55}
entries = [(n,title,domain) for domain,items in domains.items() for n,title in items]+extra
records=[{'requirement_id':f'USCE-{n:03}', 'title':title,'domain':domain,'priority':'P1' if n in p1 else 'P0'} for n,title,domain in sorted(entries)]
Path(__file__).with_name('requirements.json').write_text(json.dumps({'schema_version':'0.1.0','record_type':'authorized_requirement_catalog','requirements':records},indent=2)+'\n')
