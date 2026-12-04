# Day 16: IAM (users, groups, roles, policy JSON)

**Goal:** write a read-only S3 policy and test it with the CLI and the IAM Policy Simulator.
**Result:** done. Limited user could list and download from one bucket, upload was denied, simulator matched.



---

## What I built

- Test S3 bucket with 2 small files (private, Block Public Access on)
- Group `s3-readers` with a customer-managed policy `s3-readonly-mybucket`
- User `s3-readonly-test` (CLI only, no console access), added to the group
- Named CLI profile `s3ro` for that user
- Everything deleted at the end (keys, user, group, policy, bucket, local profile)

## The policy (two statements, one per ARN type)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListTheBucket",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::YOUR-BUCKET"
    },
    {
      "Sid": "ReadTheObjects",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::YOUR-BUCKET/*"
    }
  ]
}
```

**Why two ARNs:** ListBucket works on the bucket, GetObject allows you to work on files inside your bucket like downloading. but you won't be able to upload a file that requires PutObject permission.

## Command to IAM action mapping

| Command | IAM action | Result as `s3ro` |
|---|---|---|
| `aws s3 ls s3://bucket` | `s3:ListBucket` | worked |
| `aws s3 cp s3://bucket/file .` | `s3:GetObject` | worked |
| `aws s3 cp file s3://bucket/` | `s3:PutObject` | denied (implicit) |
| `aws s3 ls` (no bucket) | `s3:ListAllMyBuckets` | denied (implicit) |

I did not grant `ListAllMyBuckets` on purpose: it only works with `Resource: "*"` and would show every bucket name in the account.

## Policy Simulator results

| Action | Result |
|---|---|
| GetObject | Allowed (explicit allow) |
| ListBucket | Allowed (explicit allow) |
| PutObject | Denied (implicit deny, no statement matching) |
| DeleteObject | Denied (implicit deny, no statement matching) |

Note: the simulator takes one resource ARN per test, and `ListBucket` tested against the `/*` ARN shows a misleading implicit deny. That is a test setup mistake, not a policy bug.

## Key concepts

- **Evaluation order:** everything starts as implicit deny, an Allow overrides it, an explicit Deny beats every Allow. Adding another Allow never fixes an explicit Deny.
- **Permissions add up:** attaching `AmazonS3FullAccess` directly to the user would turn it from read-only into read-write. Attach to groups only.
- **Credentials vs permissions:** permissions say what you may do, credentials prove who you are. A user needs both.
- **`--profile`:** picks which keys sign the command. Without it the CLI uses `default`. Check with `aws sts get-caller-identity`.
- **Local vs AWS errors:**  For Local errors, CLI complains before sending anything to AWS, mostly about syntax or setup like paramvalidation,invalid choice. For AWS Errors, It will name the AWS error code and often an action or identity like Access denied,Signaturedoesnotmatch.

## Mistakes page (for spaced recall)

1. Mixed up upload and download: upload is `PutObject`, not a "get" call. [YOUR WORDS: why it matters]
2. `aws s3 ls` with no bucket needs `ListAllMyBuckets`, not `ListBucket`.
3. Typed `ws s3 ls` (missing the `a`), got a `ParamValidation` error. That is a local error and never reached AWS.

## Incident: InvalidAccessKeyId / security token invalid


Facts to build from:
- Symptom: `sts get-caller-identity` returned "security token included in the request is invalid"
- Checked: credentials file had a healthy `[default]` with two lines, no stray session token, key showed Active in console
- Fix: lost secret cannot be recovered, so create a new key, run `aws configure`, delete the old key
- Prevention: download the CSV before leaving the create-key page, keep it off shared folders and the repo, delete after use

## Cleanup checklist

- [x] Access key deleted in AWS first, then local `[s3ro]` profile removed
- [x] User removed from group, group deleted, policy deleted, user deleted
- [x] Bucket emptied then deleted

