# 1.1 — Capacities & F SKUs: what you pay for, CUs, throttling in plain words

## The throttling simulator

[`throttling-simulator.html`](throttling-simulator.html) is the page used in the video to show smoothing, carryforward and throttling moving over time.

**Open it:** download the file and open it in any browser. Nothing to install; it runs offline (fonts load from the web when you're online).

<div dir="rtl">

ده الـ Simulator اللي استخدمناه في الفيديو. نزّل الملف وافتحه في أي متصفح.

</div>

### Try these

| Scenario | What to watch |
|---|---|
| **One operation** | A 200% operation finishes in seconds (bursting) and is paid in 10 instalments of 20% (smoothing) |
| **Two operations** | Click any bar: each timepoint is the sum of the instalments landing there |
| **Busy users** | Instalments stack above 100%: the hatched part becomes **carryforward**. After 10 minutes of carryforward (**overage protection**) new queries hit **interactive delay**. When users stop, the booked instalments keep the debt growing for a few minutes, then spare room pays it back (**burndown**) |
| **Busy users**, then *until* 02:38 and *each batch* 300% | Carryforward passes 60 minutes: **interactive rejection** |

Use **Earlier / Later** or the scrub bar to look back; the bucket and the stat boxes show the timepoint you're looking at.

### It's a teaching model

- Every operation is smoothed over exactly 5 minutes here. In Fabric, interactive operations are smoothed over at least 5 and up to 64 minutes, and background operations over 24 hours.
- A delayed request is shifted by one 30-second timepoint here. Fabric delays it by 20 seconds.
- Background rejection (more than 24 hours of carryforward) isn't simulated.

## Key numbers from the lesson

| | |
|---|---|
| Timepoint | 30 seconds · 2,880 a day |
| F2 | 2 CUs · 48 CU-hours a day · 20 CU-minutes in 10 minutes |
| Microsoft Learn's example | a 1 CU-hour background job adds ~2.1% to every timepoint for 24 hours (in total it's 3× what an F2 has in 10 minutes) |
| Throttling stages | ≤ 10 min of future capacity: overage protection · 10–60 min: interactive delay (20 s) · 1–24 h: interactive rejection · > 24 h: background rejection |

## Keep a learning F2 cheap

1. Pause after every session (compute stops; the carryforward is billed at once).
2. Keep **capacity overage** off: it bills the carryforward at 3× the pay-as-you-go rate.
3. Storage is billed per GB even while the capacity is paused: delete test data you don't need.
4. No reservation for a capacity that's off most of the day.

## Microsoft Learn

- [Understand the Fabric capacity throttling policy](https://learn.microsoft.com/fabric/enterprise/throttling)
- [Microsoft Fabric licenses and capacity](https://learn.microsoft.com/fabric/enterprise/licenses)
- [Capacity overage in Microsoft Fabric](https://learn.microsoft.com/fabric/enterprise/capacity-overage-overview)
- [Pause and resume your Fabric capacity](https://learn.microsoft.com/fabric/enterprise/pause-resume)
- [Save costs with Microsoft Fabric capacity reservations](https://learn.microsoft.com/azure/cost-management-billing/reservations/fabric-capacity)
- [On-demand billing in Microsoft Fabric (preview)](https://learn.microsoft.com/fabric/enterprise/on-demand-billing)
