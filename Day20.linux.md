# Day 20: IAM MFA audit script (boto3)

## Session vs client

- **Session:** tells boto3 who I am (which profile/credentials) and which region. It is just remembered and only used when I actually call AWS.
- **Client:** says "I am going to use this service." I get access to all the API calls under that service. Example: `iam.list_users()`

## ClientError shape

When AWS returns an error, the structure is:

```
error                      <- the ClientError object
 └── .response             <- a dictionary
      └── ["Error"]        <- a dictionary
           ├── ["Code"]
           └── ["Message"]
```

```python
error.response["Error"]["Code"]
error.response["Error"]["Message"]
```

## Pagination

- With 500 IAM users, AWS sends up to about 100 per response by default, and it can return fewer even when more exist.
- My script would silently process only the first page, because AWS did not raise a `ClientError`. I would lose the other 400 users without knowing, which is more dangerous than an error.
- `get_paginator` only builds the paginator object. `.paginate()` is what fetches the pages one at a time, using the marker.
- `try/except` catches only a `ClientError`. A typo like `paginte` raises an `AttributeError`, which is not a `ClientError`, so my handler never sees it.

## Finding

I ran the script with two users, `lekha` and `lekha-admin`, and neither had MFA. It printed both usernames. I verified this with `aws iam list-mfa-devices --user-name <user-name>`, which returned an empty `MFADevices` list for both. Then I added MFA for `lekha-admin` and ran it again. This time it printed only `lekha`.

## Mistakes

- `response(["Users"])`: a dictionary is read with square brackets, not parentheses. `()` calls a function, `[]` reads a key.
- `response[Users]`: dictionary keys are strings, so they need double quotes.
- `list_mfa_devices(user["UserName"])`: boto3 needs the keyword, `UserName=user["UserName"]`.
- `Profile_name` instead of `profile_name`: boto3 is case-sensitive.
- `paginte` instead of `paginate`.
