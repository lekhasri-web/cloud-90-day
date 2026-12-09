# Day 21: closed-book check, least-privilege S3 policy

## Task

Create a least-privilege IAM policy from memory (no tutorials) and test it from the CLI.

## Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GetObject",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::s3-linux-lab/*"
    },
    {
      "Sid": "ListBucket",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::s3-linux-lab"
    }
  ]
}
```

- `s3:ListBucket` acts on the **bucket**, so the resource is the bucket ARN (no `/*`).
- `s3:GetObject` acts on the **objects inside** the bucket, so the resource ends in `/*`.

## Predictions vs results (tested with a test profile that assumes a role)

| Command | Needs | Result |
|---|---|---|
| `aws s3 ls s3://s3-linux-lab` | `s3:ListBucket` on the bucket | works |
| `aws s3 cp s3://s3-linux-lab/test.txt .` | `s3:GetObject` on the objects | works |
| `aws s3 ls` (no bucket name) | `s3:ListAllMyBuckets` on `*` | AccessDenied |
| `aws s3 cp upload-test.txt s3://s3-linux-lab/` | `s3:PutObject` | AccessDenied |

All four matched the policy once I used the right identity.

## Mistakes (my first attempt)

- Predicted the `cp` read would work with only a bucket ARN. Wrong: `GetObject` is checked against the object ARN, `bucket/*`.
- Resource had a trailing space inside the quotes, so it matched nothing.
- Wrote `s3://...` (CLI format) instead of an ARN (`arn:aws:s3:::...`).
- Wrote `s3:ListObject` twice. The action is `s3:ListBucket`.
- Explained ListBucket backwards. It lists the object names inside a bucket, but the permission is attached to the bucket.
- Wrote `S3:Getobject`. IAM accepts it, but the standard form is `s3:GetObject`.

## Incident: AccessDenied that was not the policy's fault

- **Symptom:** `aws s3 ls s3://s3-linux-lab` returned AccessDenied (no identity-based policy allows `s3:ListBucket`), but I had just written that permission.
- **Timeline:** wrote policy, predicted success, ran the command, got AccessDenied, checked the policy in the console (it was correct), then noticed my command.
- **Root cause:** I forgot `--profile`, so the command ran as my default identity, which has no S3 permissions.
- **Fix:** re-ran with `--profile <test-profile>`. It listed `test.txt`.
- **Prevention:** run `aws sts get-caller-identity` with the same flags as the command, and check the ARN contains `assumed-role` before testing anything.

## Revision notes

- **Deny order:** explicit deny, then allow, then default (implicit) deny. Explicit deny has **precedence** over any allow.
- **assume-role** is the command. `assumed-role` is what appears in the ARN. While assumed, only the role's permissions apply.
- **Regions and AZs:** IAM is global. One instance lives in one AZ. Use at least one instance in each of two AZs for resilience. Switching the console region does not delete resources in another region.
- **Shared responsibility:** AWS secures the cloud (facilities, hardware). I secure what is in the cloud (data, permissions, the OS patches inside `linux-lab`).
- **Budgets:** an alert notifies, it does not stop anything. Data updates a few times a day, so set the alert below 100%.
- **Tags:** case-sensitive, `aws:` prefix is reserved. Activate them in the Billing console (Cost allocation tags) before they show in cost reports, up to 24 hours at two points.
- **Well-Architected pillars (6):** operational excellence, security, reliability, performance efficiency, cost optimization, sustainability.
- **ITSM:** incident = something broke unexpectedly, service request = standard request (nothing broken), change = planned modification. An SLA has response time and resolution time, by priority.
- **AccessDenied runbook:** read the error message first, confirm the identity, check action and resource, look for an explicit deny (do not just remove it, find out why it exists), apply the narrowest fix, test as the user's identity, record the root cause.

## Still to practise

- `s3:ListBucket` vs `ListObject`, and which ARN goes with which action
- `()` vs `[]` in Python, and quotes on dictionary keys
- naming all six Well-Architected pillars
