# Runbook: IAM "Access Denied"

**Applies to:** AWS CLI / SDK / console requests that fail with `AccessDenied` or `UnauthorizedOperation`
**Last tested:** Dec 8, 2026
**Environment:** Windows PowerShell, AWS CLI v2

**Test status key:** (tested) = run on Dec 8, 2026 · (untested) = written from AWS docs, not yet run

---

## 1. Symptom (tested)

A request fails with an error like:

```
upload failed: .\test.txt to s3://<BUCKET>/test.txt
An error occurred (AccessDenied) when calling the PutObject operation:
User: arn:aws:iam::<ACCOUNT_ID>:user/<USER> is not authorized to perform: s3:PutObject
on resource: "arn:aws:s3:::<BUCKET>/test.txt"
because no identity-based policy allows the s3:PutObject action
```

The ending of the message ("because ...") is the first clue:

- "no identity-based policy allows the action" → **implicit deny** (nothing grants it)
- "with an explicit deny in a ... policy" → **explicit deny** (something blocks it)

**In this case:** the user's only policy was `AmazonS3FilesReadOnlyAccess`, which has no `s3:` actions, so nothing allowed `s3:PutObject`.

---

## 2. Triage (2 minutes) (tested)

1. Copy the full error message. Note the **action**, the **resource**, and the **context** phrase.
2. Check whether it's really AccessDenied. Other errors point elsewhere:
   - `InvalidAccessKeyId`, `InvalidClientTokenId` or `SignatureDoesNotMatch` → bad, deleted or stale keys (go to step 3.1)
   - `ExpiredToken` → expired temporary credentials (go to step 3.3)
3. Normal IAM user access keys don't expire on their own. If a key stops working, check whether it was deleted, deactivated, or belongs to a user that was deleted and recreated.

---

## 3. Diagnosis (in this order)

### 3.1 Which identity am I actually using? (tested)

```powershell
aws sts get-caller-identity --profile <PROFILE>
aws configure list --profile <PROFILE>
Get-ChildItem Env: | Where-Object Name -like "AWS*"
```

- Does the returned ARN match who you expected?
- Don't trust the profile name. A profile called `s3ro` can point at a different user's key, so check the ARN that `get-caller-identity` returns.
- Environment variables (`AWS_ACCESS_KEY_ID`, `AWS_PROFILE` etc.) can override your profile. If they're set, remove them and retry.

### 3.2 Does the identity have a policy that allows the action? (tested)

Use an **admin profile** for these commands. The denied user often can't read its own policies.

```powershell
aws iam list-attached-user-policies --user-name <USER> --profile <ADMIN_PROFILE>
aws iam list-user-policies --user-name <USER> --profile <ADMIN_PROFILE>
aws iam list-groups-for-user --user-name <USER> --profile <ADMIN_PROFILE>
```

For a role, use the `list-attached-role-policies` and `list-role-policies` equivalents.

To read a managed policy's JSON:

```powershell
aws iam get-policy --policy-arn <POLICY_ARN> --profile <ADMIN_PROFILE>
aws iam get-policy-version --policy-arn <POLICY_ARN> --version-id <DEFAULT_VERSION_ID> --profile <ADMIN_PROFILE>
```

Check `Action`, `Resource` (bucket vs `bucket/*`) and any `Condition`.

**Read the policy's actual `Action` list, not just its name.** `AmazonS3FilesReadOnlyAccess` covers S3 Files, not regular buckets.

### 3.3 Are the credentials temporary, and have they expired? (untested)

If you assumed a role or use session credentials, re-run the assume-role step and retry.

### 3.4 Is something else blocking it? (tested, except session policy)

- **Permissions boundary:** `aws iam get-user --user-name <USER> --profile <ADMIN_PROFILE>` (look for `PermissionsBoundary`). *Result in this case: none.*
- **Resource policy** (e.g. S3): `aws s3api get-bucket-policy --bucket <BUCKET> --profile <ADMIN_PROFILE>`. *Result in this case: no bucket policy.*
- **Session policy** on an assumed role (untested)
- **Explicit Deny** in any policy above (a Deny always wins)

### 3.5 Confirm with the simulator (tested)

```powershell
aws iam simulate-principal-policy `
  --policy-source-arn <PRINCIPAL_ARN> `
  --action-names <service:Action> `
  --resource-arns <RESOURCE_ARN> `
  --profile <ADMIN_PROFILE>
```

- The `--profile` runs the command, but the **ARN you pass in `--policy-source-arn` decides whose permissions are tested.** Pass the denied user's ARN, not the admin's.
- The profile running the simulator needs `iam:SimulatePrincipalPolicy`.
- `EvalDecision` is the overall result for the action. `EvalResourceDecision` is the result per resource.
- Results are `allowed`, `implicitDeny` or `explicitDeny`. An `implicitDeny` with empty `MatchedStatements` means no policy allows the action. An `explicitDeny` lists the statement that blocked it.

---

## 4. Fix (tested)

Change the **smallest** thing that solves it:

- Missing permission → add the specific action and resource to a policy (not `*`)
- Wrong identity → switch profile / remove overriding environment variables
- Explicit deny → edit or remove the Deny statement, only if it was a mistake
- Expired credentials → refresh them

A denied user can't grant itself permissions. Use an admin identity to attach or change the policy.

---

## 5. Verify (tested)

1. Re-run the **exact command** that failed.
2. Confirm the old error message is gone, and not just replaced by a different one.
3. Run `aws sts get-caller-identity` to confirm the identity.
4. If you added a temporary policy for testing, remove it and confirm the denial returns.

---

## 6. Worked example (tested, Dec 8, 2026)

| Step | What happened |
|---|---|
| **Symptom** | `s3:PutObject` denied: "no identity-based policy allows the action" (implicit deny) |
| **Cause** | The user's only policy had no `s3:` actions (checked in 3.2). The simulator agreed: `implicitDeny`. |
| **Fix** | A temporary inline policy allowing one action on one object (below), attached by an admin profile |
| **Proof** | Before fix: denied. With fix: upload succeeded, simulator `allowed`. After removing the policy: denied again with the same message. |

Policy used (`put-test.json`):

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "s3:PutObject",
    "Resource": "arn:aws:s3:::<BUCKET>/test.txt"
  }]
}
```

Commands:

```powershell
aws iam put-user-policy --user-name <USER> --policy-name put-test --policy-document file://put-test.json --profile <ADMIN_PROFILE>
aws s3 cp test.txt s3://<BUCKET>/ --profile <USER_PROFILE>
aws iam delete-user-policy --user-name <USER> --policy-name put-test --profile <ADMIN_PROFILE>
```

Only the policy changed between the three states, so the missing Allow was the cause.

---

## 7. Who changed this? (tested)

Use CloudTrail to see who created, deleted or changed users, keys and policies.

- Go to **CloudTrail → Event history**.
- **Switch the console region to us-east-1.** IAM is a global service and its events are recorded there.
- Search **one event name at a time**, for example `DeleteUser`, `DeleteAccessKey`, `CreateUser` or `AttachUserPolicy`.
- Open an event to see **Resource name** (what was changed), **User name** (who did it) and the source IP.
- Event history covers management events from the last 90 days.

---

## 8. Escalate if

- The error names a policy type you don't own (e.g. an SCP)
- The Deny is intentional
- CloudTrail shows a change you didn't make (treat as a security concern)
- You still see the error after steps 3.1 to 3.5

Include in the escalation: the full error (with account ID masked), the identity ARN, and the steps you've tried.

---

## 9. Prevent

- Test new policies with the policy simulator before using them
- Use least-privilege policies scoped to specific resources
- Don't keep stale access keys; rotate or delete them
- Name profiles after the user they point to
- Log each occurrence in the Incident Log with root cause and fix

---

**Reference:** AWS docs, "Troubleshoot access denied error messages" (docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
