# Day 23 – S3 + CloudFront basics

## Core concepts
- Bucket = container for objects. Globally unique name, lives in one Region.
- Object = file + metadata. Key = the object's name inside the bucket.
- Prefix = start of the key (e.g. `photos/2026/`). Looks like a folder, but S3 has no real folders.
- Buckets and objects are private by default.

## Block Public Access (4 settings = 2 pairs)
|                 | Write time (stops it being created) | Request time (neutralizes what exists) |
|-----------------|--------------------------------------|----------------------------------------|
| ACLs            | BlockPublicAcls                      | IgnorePublicAcls                       |
| Bucket policies | BlockPublicPolicy                    | RestrictPublicBuckets                  |

- BlockPublicPolicy: S3 rejects saving a public bucket policy.
- RestrictPublicBuckets: an already-saved public policy is limited to AWS services and the owner's account.
- Block Public Access doesn't edit existing policies. Turning a setting off makes an old public policy work again.

## Bucket policy
- Resource-based JSON policy, attached to the bucket by the bucket owner only.
- A policy counts as non-public if it grants access to fixed values (a specific principal, or a condition like aws:SourceArn).

## S3 website hosting vs CloudFront + OAC
- S3 website endpoint: HTTP only, public content only. OAC cannot be used with it.
- CloudFront + OAC: the origin must be the regular S3 bucket endpoint (not the website endpoint). Bucket stays private. The bucket policy allows the CloudFront service principal, restricted to one distribution via aws:SourceArn.

## Versioning (docs only so far)
- Off by default. Once enabled, it can only be suspended, never turned back to unversioned.
- Overwrite = new version. Delete = delete marker (the old versions stay).
- Every version is billed as a full object.

## Mistakes to remember
- Stranger opens an object in a default bucket: 403 Access Denied, not 404. 403 = exists but not allowed. 404 = doesn't exist.
- BlockPublicPolicy (blocks saving) vs RestrictPublicBuckets (limits an existing public bucket). I mixed these up.

## Lab (TODO)
- Bucket A: website hosting, observe behavior: ___
- Bucket B: CloudFront + OAC, direct S3 URL result: ___, CloudFront URL result: ___
- Cleanup done (delete distribution first, then empty and delete bucket): ___
