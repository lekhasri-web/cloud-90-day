# Day 15: AWS Foundations and Account Security

**Date:** 30 Nov 2026
**Topics:** Cloud concepts, Regions/AZs, Shared Responsibility, Root MFA, Admin identity, Budgets

---

## 1. Cloud concepts

**Idea:** Stop buying servers (CapEx). Rent capacity by usage (OpEx).

| Benefit | Meaning |
|---|---|
| On-demand | Launch in minutes, no procurement |
| Pay-as-you-go | Pay for usage, not peak capacity |
| Elasticity | Capacity grows and shrinks with demand |
| Global reach | Deploy near users quickly |
| Agility | Cheap experiments, so cheap failure |

**Service models** (how much you manage):

| Model | Example | You manage |
|---|---|---|
| IaaS | EC2 (`linux-lab`) | OS and up |
| PaaS | RDS, Elastic Beanstalk | App and data |
| SaaS | Gmail | Just use it |

**My example:** An online shop gets 10x traffic only on sale days. Renting servers for the sale and releasing them afterwards saves money. That is **elasticity** (scale up/down) plus **pay-as-you-go** (pay only for days used).

---

## 2. Regions and Availability Zones

- **Region** = a geographic area where AWS clusters data centers (e.g. Sydney `ap-southeast-2`, Mumbai `ap-south-1`).
- **AZ** = one or more isolated data centers with their own power, networking and connectivity inside a Region (e.g. `ap-southeast-2a`).
- AWS currently lists **39 Regions and 123 AZs** (AWS site, checked Nov 2026; numbers keep growing).
- Each Region has **at least 3 AZs**.
- Regions are isolated from each other. Data stays in the Region you choose unless you copy it.

**Failure domains:**

| Failure | Protection |
|---|---|
| One server dies | Another server in the same AZ |
| One AZ dies | Copy in a second AZ |
| Whole Region has a problem | Copy in another Region (costly, for critical systems) |

**Choosing a Region (in order):**
1. Legal / data rules
2. Latency (distance to users)
3. Service availability
4. Cost

**Extras:**
- AZ names (`2a`, `2b`) are shuffled per account. The fixed identifier is the **AZ ID** (e.g. `apse2-az1`).
- Edge locations are small sites used by CloudFront for caching. They are not Regions.

**My example:** A bank must survive losing a data center building, and data cannot leave India. Two AZs in one Region solve both. (More than one Region exists in India, so two Regions would also be legal if whole-Region failure had to be survived.)

**For `linux-lab`:** One instance in one AZ is fine for learning, but not production.

---

## 3. Shared Responsibility Model

> AWS secures the cloud. I secure what I put in it.

| AWS | Me |
|---|---|
| Data center security, hardware, hypervisor, global network | Data, IAM/access, passwords, MFA, firewall rules (security groups), OS patches (on EC2), my code |

**The line moves by service:**

| Service | AWS handles | I handle |
|---|---|---|
| EC2 | Hardware, hypervisor | OS updates, SSH keys, security group, apps, data |
| RDS | Hardware, OS and DB patching | Data, who can connect, network rules, encryption choices |
| S3 | Hardware, storage durability | Bucket permissions, encryption choices, uploaded data |

**Always mine:** data and access.

**My example:** A company's S3 bucket was public and a hacker downloaded files. The **company** is responsible, because S3 data and access settings are the customer's side.

**Shared controls (interview):** patching. AWS patches infrastructure, I patch my guest OS.

---

## 4. Securing the account

### Root user
- Created at sign-up (email + password). Has **complete access** including billing, and can close the account.
- Use it only for tasks that require it.
- **Never create access keys for root.**

**Why not use root daily (my reasoning):**
- It can delete the account and change billing.
- More frequent use means more chances for the password to be stolen or phished, and then root is gone.
- Extra: MFA protects the login, not the session. Root also cannot be restricted the way an admin identity can.

### MFA
- Factor 1: something I know (password). Factor 2: something I have (phone or key).
- **Required** for the root user on all account types.
- Types: passkey/FIDO key (strongest), authenticator app, hardware TOTP token.
- Up to **8 MFA devices** can be registered on root. Register a **second device** as backup.
- Do not leave the MFA QR code screenshot lying around.
- Test: sign out, sign in again, confirm it asks for the MFA code.

### Admin identity (IAM Identity Center)

| | Identity Center user | IAM user |
|---|---|---|
| Credentials | Temporary (sessions) | Long-term (password, access keys) |
| AWS recommendation | Preferred | Fine for learning, not the modern default |

- Attach the **AdministratorAccess** permission set. Fine for my own lab. In a company use least privilege.
- Needs its **own MFA**, separate from root.
- Sign in via the **AWS access portal URL**, not the root login page.
- Identity Center is tied to one Region. Choose it deliberately.
- Terminology: Identity Center users are not IAM users.

**My reasoning:** Credentials that expire do less damage if stolen or phished.

### Order that matters
1. MFA on root
2. Create admin identity
3. Stop using root
4. Create budget and alerts

---

## 5. Budgets and alerts

- Created two budgets from templates:
  - **Zero-Spend Budget** ($1.00): alerts when spending exceeds Free Tier limits.
  - **Monthly Cost Budget** ($50.00): alerts when spend is (or is forecast to be) over the amount.
- Budgets without actions are free. Each budget supports up to 5 alerts, each emailing up to 10 subscribers or publishing to SNS.
- Budget data can take **up to 24 hours** to populate. Alerts are **not real-time**.
- A budget is an **alarm, not a brake**. It does not stop spending.

**Stop vs terminate (EC2):**

| Action | Compute charge | Disk (EBS) | Data |
|---|---|---|---|
| Stop | No | **Still billed** | Kept |
| Terminate | No | Deleted by default | **Gone** |

An Elastic IP also bills if it is attached or left allocated. So a stopped instance does not mean a zero bill.

**Idea to revisit:** $50 on a $100 credit balance may warn too late for a learning account. Consider a lower amount.

**Verify yourself:** whether the budget's cost settings include or exclude credits. A community write-up (AWS Builder Center) says credits can hide spend from a zero-spend budget by default, but I have not confirmed this in the official docs.

---

## 6. Free plan facts (as per AWS docs, checked Nov 2026)

- New customers get **$100 on sign-up** and can earn **up to $100 more** by completing activities.
- Free plan ends after **6 months or when credits run out**, whichever is first.
- Credits expire **12 months** after account creation.
- Free plan is only for **new customers**. A payment method is required.
- Can upgrade to a paid plan any time.
- **To verify in my own account:** the plan and expiry date shown in Billing (I noted "March 2027"; docs imply about 6 months from creation, so I should check the exact wording on the Billing/Credits page).

---

## 7. Lab checklist

- [x] MFA enabled on root
- [x] Admin identity created in IAM Identity Center
- [x] Zero-Spend Budget created
- [x] Monthly Cost Budget created
- [ ] Sign in only as admin identity from now on (screenshot showed root session)
- [ ] Confirm which account (`linux-lab` account vs new account) each setup is on
- [ ] Verify free plan / credit expiry wording

---

## 8. Recall questions (cover the notes and answer)

1. Which two cloud benefits does a one-day sale spike show?
2. Region vs AZ in one sentence each?
3. Bank example: two AZs or two Regions, and why?
4. Who is responsible for a public S3 bucket?
5. Why not use root daily, even with MFA?
6. Why are temporary credentials safer than long-term ones?
7. Does a budget stop spending? What does a stopped EC2 instance still cost?

---

## 9. Incident Log candidates

- Two AWS accounts (one with `linux-lab`, one new): risk of working in the wrong account. Fix: label accounts and check the account ID before changes.
- Root session left open after admin identity worked: fix by signing out and using the access portal.
- Unclear credit expiry date: fix by reading the exact wording on the Billing page.
