# User flows: gate and mobile (waves 2 and 3)

Status: Draft. Specs: `../mobile/`. Wave labels in each title.

## D-50 Pre-approved guest with a pass (wave 2: RA-11, GA-04 or guard lite)

```mermaid
flowchart TD
  A[RA-11 Resident creates pass: guest, time window, uses, vehicle] --> B[Share link by WhatsApp or SMS through the phone's share sheet]
  B --> C[Guest opens link: QR code and 6-digit code]
  C --> D[At the gate: guard scans QR or types code]
  D --> E{Pass check: signature, time window, uses left, not cancelled, right gate}
  E -- valid --> F[Green: guest name, flat, people, vehicle]
  F --> G[Mark entered] --> H([Entry logged; resident notified: visitor entered])
  E -- outside time window --> I[Amber: call resident before allowing]
  E -- "expired, used, cancelled, wrong gate" --> J[Red: deny with reason]
```

## D-51 Walk-in visitor needing approval (wave 2: GA-05, RA-13; call fallback wave 3)

```mermaid
flowchart TD
  A[Guard: flat, visitor name, purpose, people, vehicle, photo if required] --> B[Ask resident]
  B --> C([Push to all app users of that flat, with Approve and Deny buttons])
  C --> D{First answer within the society's wait time, default 20 seconds?}
  D -- approved --> E[Guard sees Allowed] --> F([Entry logged])
  D -- denied --> G[Guard sees Denied with reason]
  D -- no answer --> H([WhatsApp message to the flat])
  H --> I{Answer now?}
  I -- yes --> D
  I -- no --> J([Wave 3: automated phone call])
  J --> K{Still no answer}
  K --> L{Society rule}
  L -- default --> M[Guard calls resident, then denies if no answer]
  L -- allowed category such as food delivery --> F
  C --> N[Second family member opens: Already answered by first responder]
```

## D-52 Delivery at the gate (wave 2: RA-15, GA-07)

```mermaid
flowchart TD
  A[Delivery person arrives] --> B[Guard taps Delivery, chooses company and flat]
  B --> C{Resident pre-authorised this delivery?}
  C -- yes --> D{Leave at gate?}
  D -- yes --> E([Parcel logged at gate; resident notified])
  D -- no --> F([Allowed in; resident notified])
  C -- no --> G{Society rule for this category}
  G -- allowed without asking --> F
  G -- ask resident --> H[Walk-in approval flow D-51]
```

## D-53 Gate device set-up and guard shift (wave 2 guard lite, wave 3 app: GA-01, GA-02, GA-14)

```mermaid
flowchart TD
  A[Admin web: Gate devices, show one-time QR] --> B[Gate phone scans QR]
  B --> C([Device bound to society and gate; wave 3 downloads offline snapshot])
  C --> D[GA-02 Guard picks name, enters PIN]
  D --> E{PIN correct?}
  E -- "no, 5 times" --> F[That guard locked for 15 minutes]
  E -- no --> D
  E -- yes --> G[Reads handover notes from previous shift]
  G --> H[GA-03 Gate home: work the shift]
  H --> I[GA-14 Handover: notes, people still inside, keys]
  I --> J([Shift ends; automatic sign-out at shift end time])
  A2[Admin revokes device] --> K([Next contact: local data wiped, back to registration])
```

## D-54 Guard works offline and syncs later (wave 3: guard-offline-sync.md)

```mermaid
flowchart TD
  A[Guard action: scan, walk-in, delivery, staff, exit] --> B([Saved on phone with action id and sequence number])
  B --> C{Online?}
  C -- no --> D[Banner: offline, N entries waiting] --> E{Offline more than 72 hours?}
  E -- yes --> E1[New shifts blocked until the phone goes online]
  E -- no --> C
  C -- yes --> F([Batch upload in order, up to 100 actions])
  F --> G{Server result per action}
  G -- accepted or duplicate --> H([Removed from phone queue])
  G -- flagged --> I([Stored; supervisor reviews, for example pass cancelled while offline])
  G -- rejected --> J[Kept on phone, shown as error, reported to support; never dropped]
  F --> K([Changes downloaded every 30 seconds while online])
```

## D-55 SOS (wave 3: RA-20, GA-15)

```mermaid
flowchart TD
  A[Resident holds SOS for 3 seconds] --> B[Choose medical, fire or security]
  B --> C([Alert to guards, committee and chosen contacts])
  C --> D[Guard app: full-screen alert with sound]
  D --> E[Guard taps Acknowledge, then On my way]
  E --> F([Resident sees who acknowledged])
  C --> G{Guard devices unreachable?}
  G -- yes --> H([Phone call to the security supervisor])
  F --> I[Closed when a guard marks it handled]
```

## D-56 Construction Tracker to a running society (wave 2: USP-06 to USP-11, USP-04, USP-05)

```mermaid
flowchart TD
  A{Who starts the project?} -- builder --> B[Builder mode: builder posts milestones, photos, stage certificates]
  A -- buyers --> C[Buyer group mode: buyers post photos, track RERA filings and delays]
  B & C --> D[Buyers join the project community]
  D --> E[Timeline: planned versus actual dates, delay alerts]
  E --> F[Wave 3: demand letters shown beside stage evidence]
  E --> G[Pre-possession: inspection booking, snag tickets to builder]
  G --> H[Possession: keys handed over]
  H --> I([Convert to society: units, owners, documents, open defects carried over])
  I --> J[Handover vault: 60-day clock for records and deposits]
  I --> K[Defect Shield: 5-year defect liability tracked with claim packs]
  I --> L[Normal society life: billing, helpdesk, notices]
```
