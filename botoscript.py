import boto3
from botocore.exceptions import ClientError

session = boto3.Session(profile_name="Lekha-admin")
iam = session.client("iam")

try: 
    paginator = iam.get_paginator("list_users")
    for page in paginator.paginate():
        users = page["Users"]
        for user in users:
            mfa_device = iam.list_mfa_devices(UserName=user["UserName"])
            if not mfa_device["MFADevices"]:
                print(user["UserName"])
except ClientError as error:
    print(error.response["Error"]["Code"])
    print(error.response["Error"]["Message"])
