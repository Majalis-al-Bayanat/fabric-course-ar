# Zero-downtime semantic model deployment with Query Scale-Out

![Query Scale-Out: the read-write replica refreshes while users stay on v1](cover.jpg)

A Postman collection for deploying and refreshing a Power BI semantic model while report users keep querying the previous version. You turn off automatic replica sync, work on the read-write replica, check it, then sync the read-only replicas yourself.

Companion to the article: [إزاي تحدّث الـ Semantic Model في الـ Production والمستخدمين مش حاسّين بحاجة](https://www.linkedin.com/pulse/zero-downtime-power-bi-semantic-model-deployment-query-muhammad-samy-itlkf) (Arabic, LinkedIn).

<div dir="rtl">

الـ Collection دي فيها كل الـ API calls اللي في المقالة، بالترتيب، ومعاها توثيق لكل خطوة جوه Postman. تقدر تشغّلها كـ Service principal أو بحسابك الشخصي.

</div>

## What's inside

| File | What it is |
|---|---|
| [`power-bi-query-scale-out.postman_collection.json`](power-bi-query-scale-out.postman_collection.json) | Postman collection (v2.1), 18 requests in 4 folders, documented at collection, folder and request level |
| `cover.jpg` | Article cover |

| Folder | Requests |
|---|---|
| 0. Sign in as a user (device code) | Start device sign-in · Finish sign-in |
| 1. Find IDs | Workspace by name · Semantic models in workspace |
| 2. One-time setup | Check QSO settings · Enable QSO · Disable QSO |
| 3. Zero-downtime deployment | Pause schedule → auto sync off → refresh (basic or enhanced) → sync → poll status → auto sync on → restore schedule |

## Quick start

1. In Postman: **File → Import** → choose the `.json` file.
2. Open the collection → **Variables**. Set `auth_mode`, `tenant_id`, `client_id` (and `client_secret` for a service principal, in **Current value** only).
3. Set `workspace_name` and `dataset_name`, then run **1. Find IDs**.
4. Run **2. One-time setup → Get semantic model** to check the prerequisites.
5. Run **3. Zero-downtime deployment** top to bottom. Deploy your model changes between steps 2 and 4, and check them on the read-write replica between steps 4 and 6.

## Sign-in options (`auth_mode`)

| `auth_mode` | Identity | You set | How the token is handled |
|---|---|---|---|
| `spn` | Service principal | `tenant_id`, `client_id`, `client_secret` | Client credentials flow, fetched and cached before each request |
| `user` | You | `tenant_id`, `client_id` | Device code flow (folder 0, once), then silent refresh |
| `token` | Whoever issued it | `access_token` | Pasted manually, e.g. from `az account get-access-token --resource https://analysis.windows.net/powerbi/api` |

**Service principal setup**

- Tenant setting **Service principals can call Fabric public APIs** (Developer settings) enabled, scoped to a security group that contains the SPN. Older tenants call it *Allow service principals to use Power BI APIs*. Without it every call returns 401; with it, any SPN in the group can call the APIs on whatever it can access, so keep the group small.
- The SPN added to the workspace as **Member** or **Admin**.
- No Power BI API permissions are needed on the app registration.

**User setup**

- App registration → Authentication → *Allow public client flows* = **Yes**.
- Delegated Power BI Service permissions: `Dataset.ReadWrite.All`, `Workspace.Read.All`.
- If Conditional Access blocks device code sign-in in your tenant, use `auth_mode` = `token`.

## Prerequisites for Query Scale-Out

- Workspace on a Fabric F SKU, Premium P SKU, PPU or A SKU capacity.
- *Large semantic model storage format* enabled on the model.
- Tenant setting **Scale out queries for large semantic models** enabled (the default).

## Pitfalls

- Scheduled refresh and *Refresh now* in the Service always sync, even with auto sync off. Pause the schedule first.
- With auto sync off, role changes, role membership, data source changes, OLS and dynamic RLS changes aren't supported. Disable scale-out, wait a few minutes, make the change, re-enable.
- There's no rollback after a sync, and breaking changes still break reports.
- XMLA clients connect to the read-write replica by default, so they see changes before the sync.

## Microsoft Learn

- [Power BI semantic model scale-out](https://learn.microsoft.com/power-bi/enterprise/service-premium-scale-out)
- [Synchronize scale-out replicas](https://learn.microsoft.com/power-bi/enterprise/service-premium-scale-out-sync-replica)
- [Enhanced refresh with the REST API](https://learn.microsoft.com/power-bi/connect-data/asynchronous-refresh)
- [Developer tenant settings](https://learn.microsoft.com/fabric/admin/service-admin-portal-developer)
