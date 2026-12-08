# Day 19: ITSM basics, Jira, IAM access denied runbook

**Date:** Dec 8, 2026
**Plan:** ITSM basics (incident vs request vs change, SLAs), Jira free, create a Jira project, log a ticket per lab, write the runbook for IAM access denied.

---

## 1. ITSM basics

| Type | Meaning | Example from my labs |
|---|---|---|
| **Incident** | Something is broken, unplanned | `/etc/hosts` override made a domain resolve to 127.0.0.1 |
| **Service request** | Someone asks for something to be provided | Read-only S3 access for a user |
| **Change** | A planned alteration that could affect a service | Adding a private subnet and S3 endpoint |

**SLA** = measurable time targets attached to tickets.
- **Time to first response:** how fast someone replies.
- **Time to resolution:** how fast it is fixed.
- Targets are set per priority (the higher the priority, the shorter the target).

---

## 2. Jira Service Management setup (free plan)

- Created a space **Cloud Lab Ops (key `CLO`)** from the **IT service management** template.
- A new space had **no SLAs by default**, so I created two myself: *Time to first response* and *Time to resolution*.
- SLA goal JQL: `project = CLO`. The priority rows below it (Highest, High, Medium, Low, Lowest) each carry the time target.
- Goals are checked top to bottom and the first match applies.
- Tested with a ticket (CLO-1): the first-response timer showed the Medium target.

**Mistake and fix:**
- Symptom: the resolution timer didn't show on the ticket.
- Cause: some priority rows had no time target, so tickets at those priorities weren't tracked.
- Fix: added a target to every priority row.
- Lesson: a missing target silently turns tracking off. No error appears.

**Tickets logged:** 10 incident tickets backfilled from my Incident Log. Each ticket has the original date on the first line of the description, since Jira stamps today's date as Created and it can't be edited.

---

## 3. IAM access denied runbook

Written and tested: `runbook-iam-access-denied.md`.

**Reading the error:** `User: <ARN> is not authorized to perform: <action> on resource: <resource> because <context>`
- "no identity-based policy allows the action" → **implicit deny** (nothing grants it)
- "with an explicit deny in a ... policy" → **explicit deny** (something blocks it)

**What I tested:**
1. Reproduced: `s3:PutObject` denied for user `Lekha` (implicit deny).
2. Read the policy JSON: its only policy was `AmazonS3FilesReadOnlyAccess`, which has `s3files:*` and EC2 describe actions, and **no `s3:` actions**.
3. Checked for other blockers: no permissions boundary, no bucket policy.
4. Policy simulator (`--policy-source-arn` = Lekha, run with the admin profile): `implicitDeny`.
5. Fix: a temporary inline policy allowing `s3:PutObject` on one object, attached with the admin profile.
6. Verify: upload succeeded, simulator said `allowed`.
7. Cleanup: removed the policy, upload failed again with the same message.

**Proof:** deny, then allow, then deny. Only the policy changed, so the missing Allow was the cause.

---

## 4. What went wrong today (for the Incident Log)

- **Symptom:** lab users and profiles seemed missing or broken. The `s3ro` profile failed with a bad key, and `iam:AttachUserPolicy` was denied for `Lekha`.
- **Diagnosis:** CloudTrail Event history, region **us-east-1**, filtered by `DeleteUser`. It showed two deletions: the original `Lekha` (by root, Nov 30) and `s3-readonly-test` (by Lekha, Dec 3).
- **Root cause:** old users were deleted and recreated, and profiles still held keys from the previous users. `s3ro` was only a profile name pointing at Lekha's key, not a separate user.
- **Fix:** created `lekha-admin` and checked identities with `get-caller-identity`.
- **Lesson:** don't trust profile names, check the ARN. When something is "missing," check CloudTrail before assuming.

---

## 5. Look-alike mix-ups to remember

| Mix-up | Difference |
|---|---|
| `AmazonS3FilesReadOnlyAccess` vs `AmazonS3ReadOnlyAccess` | First is for the S3 Files feature, second covers normal buckets. Read the **Action list**, not the name. |
| Profile name vs real identity | The profile name is a label. The ARN from `get-caller-identity` is the truth. |
| Simulator profile vs simulator ARN | The profile runs the command. The ARN passed in `--policy-source-arn` decides whose permissions are tested. |
| `EvalDecision` vs `EvalResourceDecision` | Overall result vs result per resource. |
| Access key "expired" vs deleted | IAM user keys don't expire on their own. `ExpiredToken` is for temporary credentials. A dead key usually means deleted or deactivated. |
| IAM events region | IAM is global, so its events appear in **us-east-1**, not my console region. |
| Denied user vs admin | A denied user can't grant itself permissions. Use an admin identity. |

---

## 6. Recall check (answer without notes)

1. What is the difference between an incident, a request and a change?
2. What do first response and resolution SLAs measure?
3. What does "because no identity-based policy allows the action" mean?
4. What would an explicit deny look like in the message?
5. Why did the simulator say `implicitDeny` for Lekha but would say `allowed` for the admin?
6. Where do I look to see who deleted a user?

---

## 7. Next

**Day 20:** IAM audit script with boto3 (list users without MFA), push to GitHub. Check `aws sts get-caller-identity --profile lekha-admin` works first.
