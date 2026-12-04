# Lab: AWS CLI, Profiles, STS Assume-Role, boto3

**Date:** 2026-12-04
**Environment:** personal laptop, PowerShell, AWS CLI 2.43.2, Python with boto3 in a virtual environment

## Goal

Configure the AWS CLI, assume an IAM role through a profile, list resources, then script the same thing in Python with boto3 and try/except error handling.

## What I did

1. Checked the CLI version with `aws --version` (2.43.2).
2. Looked at `~/.aws`: two files, `config` and `credentials`.
3. Worked with named profiles and `aws configure list` to see where each value comes from.
4. Tested credential precedence with environment variables (profile, then fake keys).
5. Used `aws sts get-caller-identity` with the `default` profile and with `practice-role`.
6. Set `role_session_name` on `practice-role` and checked the session name in the ARN.
7. Studied `--query` (JMESPath) and wrote expressions against sample `describe-instances` JSON.
8. Wrote boto3 scripts: EC2 `describe_instances`, IAM `list_roles`, and `get_role` with try/except.

## Config files

| File | Holds | Header style |
|---|---|---|
| `~/.aws/credentials` | access key ID, secret access key | `[lab-user]` |
| `~/.aws/config` | region, output format, role settings | `[profile lab-user]` |

`practice-role` is a role profile in `config` with `role_arn` and `source_profile = default`. The `default` profile is written as `[default]` in both files.

## Commands used

| Command | Purpose |
|---|---|
| `aws --version` | Check the CLI is v2 |
| `aws configure --profile <name>` | Create a named profile |
| `aws configure list` | Show which values are in use and where they came from |
| `aws configure list-profiles` | List profile names only |
| `aws configure get region --profile <name>` | Read one setting from a profile |
| `aws sts get-caller-identity` | Show which identity the CLI is using |
| `aws ec2 describe-instances help` | Read a command's built-in help |
| `Get-ChildItem Env:AWS*` / `Remove-Item Env:NAME` | List and remove AWS environment variables in PowerShell |

## What I observed

- With `AWS_PROFILE=lab-user` set, `aws configure list` showed Type `env` for the profile row.
- Adding `--profile default` on top showed Type `manual` and Location `--profile`. The command-line flag beat the environment variable.
- With fake `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` set, `configure list` showed Type `env` for both keys, and `get-caller-identity` failed with `InvalidClientTokenId`. AWS rejected the request, and the CLI had ignored my profile.
- After removing the fake variables, the Type went back to `shared-credentials-file`.
- `get-caller-identity` with `default` showed a `user/` ARN. With `practice-role` it showed an `assumed-role/` ARN.
- Without `role_session_name`, the session name was auto-generated (it looked like `botocore-session-...`). After setting `role_session_name = lekha-lab`, the ARN ended in `lekha-lab`.
- The boto3 `describe_instances` script returned an empty list because I had no running instances. It ran without errors.
- The boto3 `list_roles` script printed role names with the `default` profile and with `practice-role`.
- `get_role` with a role name that does not exist raised a `ClientError` with the code `NoSuchEntity`.
- With a profile name that does not exist, a script catching only `ClientError` crashed with `ProfileNotFound`. After adding `except BotoCoreError`, it printed "Setup problem before reaching AWS".

## Key concepts

**Roles and policies**
- A role has a trust policy (who can assume it) and a permission policy (what the session can do after).
- Assuming a role needs both sides to allow it: the caller must be allowed `sts:AssumeRole` on the role, and the role's trust policy must name the caller.
- While in a role session, only the role's permissions apply. The original user's permissions are not added.

**STS and temporary credentials**
- STS returns four fields: `AccessKeyId`, `SecretAccessKey`, `SessionToken`, `Expiration`.
- The `SessionToken` is the piece that long-term user keys do not have. Without it, the other two are rejected.
- Manual method: export `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, then clear them afterwards.
- Profile method: the CLI and boto3 call STS for me and refresh the credentials when they expire.

**Precedence (strongest first)**
1. Command-line options (`--profile`, `--region`)
2. Environment variables
3. Files (`credentials`, `config`)

**ARNs and regions**
- `arn:aws:iam::<account-id>:role/<name>` has an empty region slot because IAM is global.
- After assuming, the ARN looks like `arn:aws:sts::<account-id>:assumed-role/<role>/<session-name>`.
- Regional services such as EC2 need a region. IAM does not.

**Access key leaks**
- Deleting a file does not undo a leak, because git keeps history.
- Order: deactivate the key, create a new one, check for misuse, delete the old key.

**boto3 error handling**
- `ClientError`: AWS received the request and said no. The code is at `error.response["Error"]["Code"]`.
- `BotoCoreError` (parent of `ProfileNotFound`, `NoCredentialsError`, and others): a setup problem on my side, before reaching AWS.
- The `Session(...)` line must be inside the `try`, or a bad profile still crashes.

## Mistakes and corrections

- Removing an environment variable in PowerShell needs the `Env:` prefix: `Remove-Item Env:AWS_ACCESS_KEY_ID`. Without it, PowerShell looks for a file.
- The `config` file uses `[profile name]`. The `credentials` file uses `[name]`.
- The action is spelled `sts:AssumeRole`.
- `SessionToken` is what marks credentials as temporary. `Expiration` only says when they end.
- The IAM error code is `NoSuchEntity`.
- `--query` fixes: start from `Reservations`, use `Instances[]` to flatten, write `State.Name` for nested fields, and use single-quoted string literals inside a double-quoted PowerShell string.

## Revisit later

- Deeper `--query` filtering: filter expressions, `sort_by`, `length`, and quoting in PowerShell.
