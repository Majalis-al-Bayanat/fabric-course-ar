# 0.3 — Tour of the Fabric portal: your first workspace and your first Lakehouse

No code in this lesson. Use this page to check your result.

## Self-check

- [ ] `Course-Dev` → `Workspace settings` → `Workspace type` shows **Fabric Trial** or **Fabric** (your capacity), not Pro
- [ ] `New item` in `Course-Dev` lists **Lakehouse**
- [ ] `lh_sandbox` and its **SQL analytics endpoint** are in `Course-Dev`
- [ ] F2: paused in the Azure portal · Trial: days left noted

## Naming rules

| Item | Rule | Course name |
|---|---|---|
| Workspace | No spaces: `abfss://` paths don't allow them in the workspace name | `Course-Dev` |
| Lakehouse | Starts with a letter; letters, digits and underscores only; up to 123 characters | `lh_sandbox` |

## If something is missing

| Symptom | Check |
|---|---|
| No `New workspace` button | Tenant setting `Create workspaces` |
| No Lakehouse in `New item` | ① `Workspace type` ② your capacity's region runs every Fabric workload ③ tenant setting `Users can create Fabric items` |
| No `Govern` tab or tenant settings | Your user needs the Fabric Administrator role (lesson 0.2) |

## Microsoft Learn

- [Create a workspace](https://learn.microsoft.com/fabric/fundamentals/create-workspaces)
- [Create a lakehouse](https://learn.microsoft.com/fabric/data-engineering/create-lakehouse)
- [About tenant settings](https://learn.microsoft.com/fabric/admin/about-tenant-settings)
- [Pause and resume your Fabric capacity](https://learn.microsoft.com/fabric/enterprise/pause-resume)
