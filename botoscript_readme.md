# IAM MFA Audit (boto3)

Prints every IAM user in an AWS account who has no MFA device.

Built on Day 20 of my 90-day cloud engineering plan as my first boto3 script.

## How to run

```powershell
pip install boto3
python iam_mfa_audit.py
```

- Prints one username per line for each user with no MFA device.
- Prints nothing if every user has MFA (or the account has no IAM users).
- On an AWS error, prints the error code and message instead of crashing.

## What it needs

- Python 3 and `boto3`
- An AWS CLI profile (the script uses `Lekha-admin`; change `profile_name` in the script to use your own). Check it works first: `aws sts get-caller-identity --profile <name>`
- IAM permissions for the profile:
  - `iam:ListUsers`
  - `iam:ListMFADevices`

## How it works

1. Create a boto3 **session** (which profile/credentials to use) and an **IAM client** (access to the IAM service's API calls).
2. Get a **paginator** for `list_users`. AWS does not return all users in one response when there are many (about 100 per page by default). Each response carries `IsTruncated` and a `Marker` telling AWS where the next page starts. The paginator handles the marker for me and fetches pages one at a time as the loop asks for them.
3. Loop over each page. Each `page` is a dictionary shaped like a normal `list_users()` response, with a `"Users"` list inside.
4. Loop over each user in that list and call `list_mfa_devices(UserName=...)`.
5. `MFADevices` is a list of device dictionaries. If the list is empty, the user has no MFA, so print the username.
6. If AWS returns an error, `except ClientError` prints the error code and message from `error.response["Error"]`.

## Known limitations

- **Pagination matters.** Without the paginator, an account with more than ~100 users would be cut off silently. The call still succeeds (HTTP 200), so `try/except` would never catch it.
- **IAM users only.** The root account is not returned by `list_users()`, so root MFA is not checked here.
- **Hardcoded profile name.** Anyone cloning this repo must edit `profile_name`.
- **Reports, does not fix.** The script only lists users; enabling MFA is done manually.
