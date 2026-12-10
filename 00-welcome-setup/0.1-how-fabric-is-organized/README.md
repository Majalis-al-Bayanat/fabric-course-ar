# 0.1 — How Fabric is organized: tenant → capacity → workspace → item

No code in this lesson. The diagrams from the video are in `diagrams/` (open them on [excalidraw.com](https://excalidraw.com)).

| Diagram | What it shows |
|---|---|
| `four-levels.excalidraw` | Tenant, capacity, workspace, item, and the one question each answers |
| `two-hierarchies.excalidraw` | The tree (tenant → workspace → item) is the **address**; the capacity is a **link** the workspace points to |
| `azure-vs-fabric.excalidraw` | Where the capacity lives in Azure, and where everything else lives in Fabric |

## The four levels in one line each

| Level | Question it answers |
|---|---|
| Tenant | Who are we, and what are the rules? |
| Workspace | Who works together on what? |
| Item | What are we building? |
| Capacity | Where does it run, where is it stored, and who pays? |

## Check yourself

- Read a OneLake path: `https://onelake.dfs.fabric.microsoft.com/<workspace>/<item>.Lakehouse/Files/...`. The capacity isn't in it. Why?
- A capacity is paused. Can another tool (DuckDB, Azure Storage Explorer) still read its data? No: reads of that data go through the capacity, so they're rejected until you resume it. The storage itself is untouched.

## Microsoft Learn

- [What is OneLake?](https://learn.microsoft.com/fabric/onelake/onelake-overview)
- [Workspaces in Microsoft Fabric](https://learn.microsoft.com/fabric/fundamentals/workspaces)
- [Microsoft Fabric licenses and capacity](https://learn.microsoft.com/fabric/enterprise/licenses)
- [Find your Fabric home region](https://learn.microsoft.com/fabric/admin/find-fabric-home-region)
- [Fabric region availability](https://learn.microsoft.com/fabric/admin/region-availability)
- [Reassign a workspace to a different capacity](https://learn.microsoft.com/fabric/fundamentals/workspace-license-mode)
- [Connecting to OneLake (URI syntax)](https://learn.microsoft.com/fabric/onelake/onelake-access-api)
