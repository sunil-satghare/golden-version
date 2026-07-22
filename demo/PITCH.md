# Pitch: Golden Version

## One-liner
**Shift vulnerability resolution left** by continuously curating *golden* package versions, publishing them to Artifactory, and having every business app *subscribe* so they stay patched by default.

## The problem
- CVEs are found late (prod scanners, incidents).
- Every app team patches the same library independently.
- MTTR is measured in **weeks**.

## The idea
| Today | Golden Version |
|---|---|
| Each team owns dependency risk | Platform owns a golden catalog |
| Patch after detection | Patch once, distribute to all |
| Maven Central / npmjs ad-hoc | Artifactory `*-golden-local` only |
| Manual upgrades | Subscription + auto-sync |

## How it works
1. **Discover** new upstream releases  
2. **Scan** with OSV / NVD / SCA  
3. **Gate** — no critical/high into golden  
4. **Promote & sign** → publish to Artifactory  
5. **Subscribers auto-sync** manifests from the golden catalog  

## Why judges should care
- **Shift-left**: vulns never reach app CI/CD  
- **Force multiplier**: one promote → N apps updated  
- **Measurable**: MTTR 21 days → ~6.5 hours in the demo model  
- **Fits enterprise**: Artifactory already exists in most banks / large orgs  

## Live demo path (90 seconds)
1. Open dashboard → show before/after MTTR  
2. Click **Run live demo** (inject CVE → promote → sync)  
3. Show Artifactory golden repos + subscriber drift clearing  
4. Point at `consumer-apps/` — real manifests pointed at golden registries  

## Ask
Pilot Golden Version on the top 20 shared libraries; onboard 5 critical apps as subscribers.
