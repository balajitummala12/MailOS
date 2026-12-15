> Historical 3.3 checklist. See CHANGELOG.md and STATUS.md for 3.4.

# MailOS 3 · implementation checklist

208 implemented, 14 partial, 20 outstanding across 242 implementation checks. The implemented share is 86.0%. This is an engineering estimate, not a pass rate. The checklist groups related requests and counts each listed check once. It includes some aspirational items from earlier discussions. It excludes superseded designs such as scheduled sending, cross-account chat and external notifications. Complexity and user value are not weighted.

Implemented means that the source contains an operational path, including integration code that may require external configuration. Partial items receive zero credit. No percentage here establishes production readiness or guarantees provider eligibility, availability or cost. See STATUS.md for evidence.

| Area | Check | Implementation |
|---|---|---|
| Accounts | Username with password | Implemented |
| Accounts | Role auto-detection | Implemented |
| Accounts | Private registration by admin | Implemented |
| Accounts | 5 to 10 member expansion | Implemented |
| Accounts | 10 admin or 5 member mailboxes | Implemented |
| Accounts | Suspend reactivate and delete | Implemented |
| Accounts | Member reset and local owner recovery | Implemented |
| Accounts | Mandatory first-login reset | Outstanding |
| Accounts | Rename member | Outstanding |
| Authentication | Remember browser | Implemented |
| Authentication | Session expiry | Implemented |
| Authentication | Session revocation | Implemented |
| Authentication | Keyword changes | Implemented |
| Authentication | Unusual sign-in challenge | Implemented |
| Authentication | Login limits | Implemented |
| Authentication | Login event list | Implemented |
| Authentication | Advanced anomaly detection | Partial |
| Authentication | Trusted device identification | Partial |
| Interface | Desktop layout | Implemented |
| Interface | Mobile layout | Implemented |
| Interface | Animated welcome | Implemented |
| Interface | Five persistent themes | Implemented |
| Interface | Dashboard order and density | Implemented |
| Interface | Account aliases and colors | Implemented |
| Interface | Time zone | Implemented |
| Interface | Role-specific searchable Help | Implemented |
| Interface | Arbitrary dashboard rearrangement | Outstanding |
| Gmail | OAuth connection | Implemented |
| Gmail | Reconnect | Implemented |
| Gmail | Disconnect | Implemented |
| Gmail | Mailbox selection | Implemented |
| Gmail | Incremental history | Implemented |
| Gmail | Historical pagination | Implemented |
| Gmail | 20-minute stop and resume | Implemented |
| Gmail | Connection status | Implemented |
| Gmail | Live Gmail search | Implemented |
| Gmail | Continuous uptime on Android | Partial |
| Gmail | Byte-level progress | Outstanding |
| Inbox | Combined recent view | Implemented |
| Inbox | Read and unread | Implemented |
| Inbox | Star and unstar | Implemented |
| Inbox | Archive and restore | Implemented |
| Inbox | Trash confirmation | Implemented |
| Inbox | MailOS pin | Implemented |
| Inbox | Label assignment and creation | Implemented |
| Inbox | Bulk selection | Implemented |
| Inbox | Thread list | Implemented |
| Inbox | Message links | Implemented |
| Inbox | Full Gmail label lifecycle | Partial |
| Inbox | Unified cross-account advanced filters | Partial |
| Organization | Keyword categories | Implemented |
| Organization | Custom categories | Implemented |
| Organization | Priority levels | Implemented |
| Organization | Priority senders | Implemented |
| Organization | Priority keywords | Implemented |
| Organization | Manual overrides | Implemented |
| Organization | Rule-driven stars | Implemented |
| Organization | Contextual AI priority | Outstanding |
| Organization | Deadline weighting | Outstanding |
| Conversation | Admin Devourer | Implemented |
| Conversation | Member chatbot | Implemented |
| Conversation | One-account context | Implemented |
| Conversation | Case-insensitive switch | Implemented |
| Conversation | Expiry picker | Implemented |
| Conversation | Commands without AI | Implemented |
| Conversation | Follow-ups | Implemented |
| Conversation | Source buttons | Implemented |
| Conversation | Chat actions | Implemented |
| Conversation | Instructions and style | Implemented |
| Conversation | Save resume rename delete | Implemented |
| Conversation | Copy and export | Implemented |
| Conversation | Regeneration | Implemented |
| Conversation | 30-day pruning | Implemented |
| Conversation | Free-form action parsing | Partial |
| Conversation | Historical question relevance | Partial |
| History | Search entire metadata index | Implemented |
| History | Direct Gmail query | Implemented |
| History | Resumable rolling reports | Implemented |
| History | Progress counter | Implemented |
| History | Pause resume delete | Implemented |
| History | Thread summary batches | Implemented |
| History | Exhaustive body-level analysis | Partial |
| Drafts | Per-account opt-in | Implemented |
| Drafts | New reply candidate filter | Implemented |
| Drafts | No automatic send | Implemented |
| Drafts | Save reply | Implemented |
| Drafts | Reply all | Implemented |
| Drafts | Forward quoted text | Implemented |
| Drafts | Compose | Implemented |
| Drafts | AI writing | Implemented |
| Drafts | Tone and signature | Implemented |
| Drafts | Grammar and rewriting | Implemented |
| Drafts | Translation | Implemented |
| Drafts | Multiple reply options | Implemented |
| Drafts | MailOS history | Implemented |
| Drafts | Forward attachments | Outstanding |
| Drafts | Original Gmail draft editing | Outstanding |
| AI controls | 5 admin slots | Implemented |
| AI controls | 1 member slot | Implemented |
| AI controls | Connection test | Implemented |
| AI controls | Failure explanations | Implemented |
| AI controls | Ordered fallback | Implemented |
| AI controls | Private keys per profile | Implemented |
| AI controls | Daily request quota | Implemented |
| AI controls | Monthly request quota | Implemented |
| AI controls | Token threshold | Implemented |
| AI controls | Summary cache | Implemented |
| AI controls | Usage history | Implemented |
| AI controls | Exact third-party billing | Partial |
| AI controls | Hard currency caps | Outstanding |
| AI controls | Five preverified free endpoints | Outstanding |
| Rules | Simple match | Implemented |
| Rules | AND and OR | Implemented |
| Rules | Multiple actions | Implemented |
| Rules | Reorder | Implemented |
| Rules | Toggle | Implemented |
| Rules | Simulate | Implemented |
| Rules | Manual batch | Implemented |
| Rules | Repeat prevention | Implemented |
| Rules | Rule history | Implemented |
| Rules | Scheduled-only mode | Implemented |
| Rules | Reusable templates | Implemented |
| Rules | Undo completed mailbox changes | Outstanding |
| Scheduling | One-off daily weekly | Implemented |
| Scheduling | Per-profile local time | Implemented |
| Scheduling | Due work waits for active scan | Implemented |
| Scheduling | Persistent queue | Implemented |
| Scheduling | Cancellation | Implemented |
| Scheduling | Retry and backoff | Implemented |
| Scheduling | Maintenance window | Implemented |
| Scheduling | Power pause | Implemented |
| Scheduling | Immediate interruption of in-flight requests | Partial |
| Tasks | Manual tasks | Implemented |
| Tasks | Edit task | Implemented |
| Tasks | Completion | Implemented |
| Tasks | Calendar | Implemented |
| Tasks | Due and overdue ranges | Implemented |
| Tasks | Linked messages | Implemented |
| Tasks | Date extraction | Implemented |
| Tasks | Body batch extraction | Implemented |
| Tasks | Pending conversation review | Implemented |
| Tasks | Complex language and time zones | Partial |
| Tasks | 30-day completed-task history | Implemented |
| Files | Central file list | Implemented |
| Files | Filename and type filters | Implemented |
| Files | Sender and date filters | Implemented |
| Files | Size display | Implemented |
| Files | ZIP download | Implemented |
| Files | Duplicate candidates | Implemented |
| Files | Text preview | Implemented |
| Files | PDF preview | Implemented |
| Files | Office text extraction | Implemented |
| Files | Image OCR | Implemented |
| Files | Document AI summaries | Implemented |
| Files | Full spreadsheet rendering | Outstanding |
| Search | Subject sender recipient | Implemented |
| Search | Date range | Implemented |
| Search | Label filter | Implemented |
| Search | Category filter | Implemented |
| Search | Priority filter | Implemented |
| Search | Size filter | Implemented |
| Search | Sort order | Implemented |
| Search | Saved filters | Implemented |
| Search | Direct Gmail query | Implemented |
| Search | Automatic query history | Implemented |
| Cleanup | Promotional mail | Implemented |
| Cleanup | Duplicate candidates | Implemented |
| Cleanup | Large message flag | Implemented |
| Cleanup | Low-engagement newsletters | Implemented |
| Cleanup | Review before actions | Implemented |
| Cleanup | Bulk archive and trash | Implemented |
| Cleanup | Dedicated cleanup history | Implemented |
| Analytics | Category counts | Implemented |
| Analytics | Monthly activity | Implemented |
| Analytics | Daily counts | Implemented |
| Analytics | Yearly counts | Implemented |
| Analytics | Top senders | Implemented |
| Analytics | Recipients | Implemented |
| Analytics | Unread counts | Implemented |
| Analytics | Estimated response delay | Implemented |
| Analytics | Activity heatmap | Implemented |
| Analytics | Estimated time saved | Implemented |
| Analytics | Usage counters | Implemented |
| Analytics | Exact Gmail storage quota | Outstanding |
| Admin | Individual mailbox limits | Implemented |
| Admin | Individual AI quotas | Implemented |
| Admin | Global feature controls | Implemented |
| Admin | Individual feature controls | Implemented |
| Admin | Index storage cap | Implemented |
| Admin | Pause all scans | Implemented |
| Admin | Retry active scan | Implemented |
| Admin | Cancel scan | Implemented |
| Admin | Audit entries | Implemented |
| Admin | Job history | Implemented |
| Admin | Maintenance scheduling | Implemented |
| Admin | System assistant | Implemented |
| Admin | All-service maintenance | Partial |
| Admin | Per-user disk allocation | Partial |
| Monitoring | CPU and RAM readings | Implemented |
| Monitoring | Process memory | Implemented |
| Monitoring | Network counters | Implemented |
| Monitoring | Storage | Implemented |
| Monitoring | Uptime | Implemented |
| Monitoring | Active sessions | Implemented |
| Monitoring | Scan counts | Implemented |
| Monitoring | Memory history | Implemented |
| Monitoring | Battery and thermal controls | Implemented |
| Monitoring | Eco and performance modes | Implemented |
| Monitoring | Sensor availability and accuracy | Partial |
| Monitoring | Latency charts | Outstanding |
| Monitoring | Verified Redmi endurance | Outstanding |
| Recovery | Weekly settings snapshots | Implemented |
| Recovery | Three-copy rotation | Implemented |
| Recovery | Encrypted export | Implemented |
| Recovery | Settings restore | Implemented |
| Recovery | Full offline export | Implemented |
| Recovery | Full offline restore | Implemented |
| Recovery | Revoked sessions on full restore | Implemented |
| Recovery | Cache and log expiry | Implemented |
| Future bridge | Disabled default | Implemented |
| Future bridge | Admin-only enablement | Implemented |
| Future bridge | Scoped mailbox | Implemented |
| Future bridge | Status | Implemented |
| Future bridge | Optional chat | Implemented |
| Future bridge | Optional permitted drafts | Implemented |
| Future bridge | Revocation | Implemented |
| Future bridge | Independent WhatsApp identity checks | Outstanding |
| Engineering | Windows installer and launcher | Implemented |
| Engineering | Termux scripts | Implemented |
| Engineering | SQLite | Implemented |
| Engineering | Docker | Implemented |
| Engineering | CI workflow | Implemented |
| Engineering | Automated tests | Implemented |
| Engineering | Operator guide | Implemented |
| Engineering | Learning exercises | Implemented |
| Engineering | Git-ready structure | Implemented |
| Engineering | Health endpoint | Implemented |
| Engineering | HTTPS proxy template | Implemented |
| Engineering | Public deployment | Outstanding |
| Engineering | Real hardware acceptance | Outstanding |
| Engineering | PostgreSQL backend | Outstanding |
| Engineering | Automatic production release | Outstanding |
