# Runbook: IAM "Access Denied"

**Applies to:** AWS CLI / SDK / console requests that fail with `AccessDenied` or `UnauthorizedOperation`
**Last tested:** <date, after you run the commands>

## 1. Symptom
A request fails with an error like:

```
upload failed: .\test.txt to **********/test.txt An error occurred (AccessDenied) when calling the PutObject operation: User: arn:aws:iam::*******:user/Lekha is not authorized to perform: s3:PutObject on resource: "***********/test.txt" because no identity-based policy allows the s3:PutObject action
```

The ending of the message (`<context>`) is the first clue:
- "no identity-based policy allows the action" → **implicit deny** (nothing grants it)
- "with an explicit deny in a ... policy" → **explicit deny** (something blocks it)

## 2. Triage (2 minutes)
1. Copy the full error message. Note the **action**, the **resource**, and the **context** phrase.
2. Check whether it's really AccessDenied. Other errors point elsewhere:
   - `InvalidAccessKeyId` or `SignatureDoesNotMatch` → bad or stale keys (go to step 3.1)
   - `ExpiredToken` → expired temporary credentials (go to step 3.3)

## 3. Diagnosis (in this order)

### 3.1 Which identity am I actually using?
```
aws sts get-caller-identity --profile <PROFILE>
aws configure list --profile <PROFILE>
env | grep AWS_
```
- Does the returned ARN match who you expected?
- Environment variables (`AWS_ACCESS_KEY_ID` etc.) can override your profile. If they're set, unset them and retry.

### 3.2 Does the identity have a policy that allows the action?
```
aws iam list-attached-user-policies --user-name <USER>
aws iam list-user-policies --user-name <USER>
aws iam list-groups-for-user --user-name <USER>
```
For a role, use the `list-attached-role-policies` and `list-role-policies` equivalents.
Read the policy JSON. Check `Action`, `Resource` (bucket vs `bucket/*`) and any `Condition`.

### 3.3 Are the credentials temporary, and have they expired?
If you assumed a role or use session credentials, re-run the assume-role step and retry.

### 3.4 Is something else blocking it?
- **Permissions boundary:** `aws iam get-user --user-name <USER>` (look for `PermissionsBoundary`)
- **Resource policy** (e.g. S3): `aws s3api get-bucket-policy --bucket <BUCKET>`
- **Session policy** on an assumed role
- **Explicit Deny** in any policy above (a Deny always wins)

### 3.5 Confirm with the simulator (optional)
```
aws iam simulate-principal-policy \
  --policy-source-arn <PRINCIPAL_ARN> \
  --action-names <service:Action> \
  --resource-arns <RESOURCE_ARN>
```
The result says `allowed`, `implicitDeny` or `explicitDeny`, and which statement matched.

## 4. Fix
Change the **smallest** thing that solves it:
- Missing permission → add the specific action and resource to the policy (not `*`)
- Wrong identity → switch profile / unset env vars
- Explicit deny → edit or remove the Deny statement, only if it was a mistake
- Expired credentials → refresh them

## 5. Verify
Re-run the **exact command** that failed. Also run `aws sts get-caller-identity` to confirm the identity.

## 6. Escalate if
- The error names a policy type you don't own (e.g. an SCP)
- The Deny is intentional
- You still see the error after steps 3.1 to 3.5

Include in the escalation: the full error (with account ID masked), the identity ARN, and the steps you've tried.

## 7. Prevent
- Test new policies with the policy simulator before using them
- Use least-privilege policies scoped to specific resources
- Don't keep stale access keys; rotate or delete them
- Log each occurrence in the Incident Log with root cause and fix

**Reference:** AWS docs, "Troubleshoot access denied error messages" (docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
