# AWS Tagging Standard

**Version:** 1.0
**Date written:** 2026-12-06
**Applies to:** my personal AWS accounts (learning and lab use)
**Prefix:** `cloud90`

## Purpose

Tags let me find, group and report on my AWS resources. The main goal is cost visibility: when I open Cost Explorer, I should be able to see which project and which environment is costing money. This standard is a first version. I will start small and improve it as I learn.

## 1. Naming rules

1. **Prefix in the key, never in the value.** Every key starts with `cloud90:`. This separates my tags from AWS-generated tags (which start with `aws`, a prefix I cannot use) and from anyone else's tags.
2. **CamelCase keys.** The part after the prefix is CamelCase, for example `cloud90:Owner`.
3. **UK English spelling** in key names, for example `Colour` not `Color`. None of my current keys are affected, but the rule applies to new ones.
4. **Lowercase values with hyphens, no spaces**, for example `lab-practice`. The one exception is `cloud90:Owner`, which matches the IAM user name exactly as it appears in IAM.
5. **Keys and values are case sensitive.** `cloud90:Project` and `cloud90:project` are two different keys. I never create keys that differ only by case.

## 2. Required tags

Every taggable resource I create gets all four tags.

| Key | Question it answers | Example value |
|---|---|---|
| `cloud90:Owner` | Who is responsible for this resource? | my IAM user name |
| `cloud90:Project` | Which project does this belong to? | `linux-lab` |
| `cloud90:Environment` | Which stage is this in? | `development` |
| `cloud90:Purpose` | Why does this exist? | `lab-practice` |

## 3. Allowed values

| Key | Allowed values |
|---|---|
| `cloud90:Owner` | An IAM user name only. Never a real name or email address. |
| `cloud90:Project` | One short lowercase name per project, for example `linux-lab` or `aws-foundations`. A new project name is added to this list before it is used. |
| `cloud90:Environment` | `development`, `qa`, `production` |
| `cloud90:Purpose` | `lab-practice`, `demo` |

### Example: the `linux-lab` EC2 instance

| Key | Value |
|---|---|
| `cloud90:Owner` | (my IAM user name) |
| `cloud90:Project` | `aws-foundations` |
| `cloud90:Environment` | `development` |
| `cloud90:Purpose` | `lab-practice` |

## 4. Cost allocation tags

Applying a tag does not make it show up in Cost Explorer by itself. The tag key must also be **activated** in the Billing and Cost Management console under **Cost allocation tags**.

- After I apply a tag, it can take up to 24 hours to appear on the Cost allocation tags page.
- After I activate it, it can take up to another 24 hours to become active.
- Cost allocation tags are **not retroactive**. Costs from before activation are not broken down by tag.

**Activation priority:**

1. `cloud90:Project`: the main grouping in Cost Explorer ("what is costing me money?")
2. `cloud90:Environment`: the second grouping
3. `cloud90:Owner` and `cloud90:Purpose` are mainly for housekeeping, so they are activated later if needed.

## 5. What must never go in a tag

- No personally identifiable information (PII), such as real names, email addresses or phone numbers.
- No passwords, keys, tokens or other secrets.

**Why:** tags are not encrypted, and they are visible in many places (consoles, billing reports, API output).

## 6. Ownership and enforcement

- **Owner of this standard:** me. I am responsible for defining and updating it.
- **Finding problems:** Tag Editor can search for resources with missing or misspelled tags, and edit tags from the console.
- **Automatic checks:** AWS Config managed rules can flag resources that do not follow the tagging policy as non-compliant.
- **Review:** I check tags whenever I finish a lab, and update this standard when I add a new tag or value.

## 7. Best practices I am following

- Use an organisation or project prefix and apply the standard consistently.
- Start with a small set of tags and grow the schema as needs appear.
- Fixed lists of allowed values, so reports group cleanly.

## 8. Mistakes to avoid (for spaced recall)

- **Prefix inside the value:** the prefix belongs in the key. A value like `Learning:EC2:Lekha` breaks the "IAM user name only" rule.
- **Mixed case:** `Where` vs `where`, or `QA` vs `qa`, creates separate keys or values, so spend gets split in reports.
- **Ambiguous dates:** `12/6/2026` can mean 6 December or 12 June. A date tag also goes stale, and AWS already records launch time, so I do not use one.
- **Vague key names:** names like `when` and `where` do not say what they mean. `Environment` is clearer.
- **Applying a tag but forgetting to activate it:** the tag will not appear in Cost Explorer.
- **Expecting instant results:** two 24-hour waits apply, and costs from before activation are not tagged.
