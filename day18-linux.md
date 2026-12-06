# Billing, Cost Explorer, Tagging: Notes

**Date:** 2026-12-06
**Topic:** Billing and Cost Management, Cost Explorer, tagging, Well-Architected overview

## What I learned

### Billing and Cost Explorer
- Billing and Cost Management is the console area for bills, budgets, Free Tier usage and Cost Explorer.
- Cost Explorer lets me group my spend by Service, Region and Usage type, and see a forecast for the month.
- New usage and tags don't show up instantly. Data can lag by up to 24 hours.
- The Savings Opportunities tab shows cost-saving recommendations.

### Tagging
- A tag is a key and a value attached to a resource. It is metadata, not part of the resource's behaviour.
- Tag keys and values are **case sensitive**. `Development` and `development` are different values, so Cost Explorer would split my spend into two groups.
- Put the prefix in the **key** (`cloud90:Project`), not in the value.
- Tags are not encrypted, so no PII or secrets in tags.
- Tag Editor finds resources with missing or misspelled tags. AWS Config managed rules flag non-compliant resources.

### Cost allocation tags
1. Apply the tag to the resource.
2. Wait up to 24 hours for the key to appear on the Cost allocation tags page.
3. Activate the key.
4. Wait up to another 24 hours for it to become active.
5. It is not retroactive: costs from before activation aren't broken down by tag.

### Well-Architected (overview)
- Six pillars: operational excellence, security, reliability, performance efficiency, cost optimization, sustainability.
- The review is a way of asking structured questions about a workload, not an audit.
- The cost optimization pillar connects to today's work. Tags let me attribute spend to a project, which is the kind of cost accountability that pillar is about. I also covered managed dashboards, custom dashboards and viewing cost trends.

## Lab: tagging standard

Wrote a tagging standard (`tagging-standard.md`) with four required tags: `cloud90:Owner`, `cloud90:Project`, `cloud90:Environment`, `cloud90:Purpose`. Applied them to my new `linux-lab` instance (the original is in a different account) and checked the Owner value against my IAM user name.

I chose `cloud90:Project` as the first tag to activate because it answers "which project is costing me money?", which is the main grouping I'll use in Cost Explorer. `cloud90:Environment` is second.

## Mistakes and mix-ups (for recall)

| Mix-up | Correct version |
|---|---|
| Prefix inside the value (`Learning:EC2:Lekha`) | Prefix goes in the key; the value holds only the data |
| Mixed case (`Where` vs `where`) | Keys are case sensitive, so pick one style and never differ only by case |
| Ambiguous date (`12/6/2026`) | Unclear between 6 December and 12 June; avoid date tags, AWS already records launch time |
| Applied a tag and expected it in Cost Explorer | The key must also be activated, with up to 24 hours of delay at each step |
| Didn't know which account my lab was in | Owner and Project tags answer "where is that resource?" across multiple accounts |

## Next steps
- Activate `cloud90:Project` and `cloud90:Environment` in each account where tags were applied, once the keys appear (about 24 hours after tagging).
- Review usage in Cost Explorer (group by Service and Region, check Free Tier and Budgets) and log it.
