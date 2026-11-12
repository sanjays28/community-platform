# 16. Module 5: Communication and community (COM)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 16. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Replace scattered WhatsApp groups with a structured channel for official notices and a safe space for neighbours to talk, trade and organise.

**Users.** Committee, secretary, manager, residents.

## 16.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| COM-01 | Notices and circulars | Rich-text notice with attachments, audience (all, tower, floor, owners, tenants, committee), schedule, expiry, read receipts | P0 | W1 |
| COM-02 | Multi-channel delivery | One notice goes by app, WhatsApp, SMS or email by resident preference, with delivery report | P0 | W1 |
| COM-03 | Notice acknowledgement | Required acknowledgement for important notices; reminder to those who have not read | P1 | W2 |
| COM-04 | Emergency broadcast | One-tap alert to all residents across all channels (water cut, fire, lift outage) | P0 | W2 |
| COM-05 | Digital notice board | Pinned notices, categories, archive, search | P0 | W1 |
| COM-06 | Community feed | Posts, photos and comments among residents, with moderation and report tools | P1 | W3 |
| COM-07 | Groups and interest clubs | Sports, kids, seniors, cultural; membership, posts and events | P2 | W3 |
| COM-08 | Events | Create event, RSVP, calendar, reminders, ticketing and contribution collection, photos after the event | P1 | W3 |
| COM-09 | Polls and surveys | Quick poll, multi-question survey, anonymous option, result view rules | P1 | W2 |
| COM-10 | Directory messaging | Message a neighbour without exposing phone number, with opt-out | P2 | W3 |
| COM-11 | Lost and found | Post items, claim, close | P2 | W3 |
| COM-12 | Classifieds | Resident-to-resident buy, sell and give-away listings | P2 | W3 |
| COM-13 | Recommendations | Neighbourhood recommendations for services, with ratings among residents | P2 | W4 |
| COM-14 | Carpool and ride share | Offer and request rides between residents | P2 | W4 |
| COM-15 | Resident feedback | Periodic satisfaction survey, NPS, comments to committee | P1 | W3 |
| COM-16 | Content moderation | Rules, report button, hide and remove, moderator log, banned words, appeals | P1 | W3 |
| COM-17 | Translation | Notices translated to selected languages with committee review | P1 | W3 |
| COM-18 | Mentions of committee | Residents can address a post to the committee and get a tracked reply | P2 | W3 |
| COM-19 | Announcement templates | Reusable templates for common notices such as water cut, lift maintenance, fumigation, festival timings | P1 | W2 |
| COM-20 | Society newsletter | Monthly digest compiled from notices, events and achievements | P2 | W4 |

## 16.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a secretary I can post one notice that reaches every resident on their preferred channel so that nobody says they missed it | The notice dashboard shows delivered, read and failed counts per channel; failures fall back to the next channel |
| As a resident I can see old notices so that I can refer to a decision | The notice board searches by keyword and date and keeps archive for at least 5 years |
| As a committee member I can send an emergency alert in one step so that residents are warned immediately | The alert needs a confirmation step, reaches app and WhatsApp within 30 seconds for 95 percent of residents, and is logged |
| As a resident I can post in the community feed without being abused so that it remains pleasant | A reported post is hidden for review after a threshold, and moderators see the history of the poster |

## 16.3 Business rules

- Official notices can be posted only by roles allowed by the society; residents cannot post to official channels.
- Marketing messages from third parties are never sent through notices. Sponsored content appears only in labelled placements if the society enables it (see decision O-3 in section 35).
- A community post can be removed by moderators with a recorded reason; the author sees the reason.
- Anonymous polls store votes without linking identity, but eligibility is checked per unit to prevent duplicates.
- Emergency broadcast ignores quiet hours but is limited to roles that hold the permission.
- A block representative drafts notices only for their own blocks; by default the committee approves them before they go out, and a society may allow direct publishing of non-emergency block notices (decision B3). Emergency broadcasts and notices that name units together with dues are never published directly by a representative (PLT-24, FIN-40).

## 16.4 Key screens

Notice composer, audience picker, delivery report, notice board, community feed, event page, poll builder, poll results, survey builder, moderation queue, group page.

## 16.5 Notifications, reports, entities and integrations

- **Notifications:** new notice, reminder to acknowledge, emergency alert, event invitation, poll opened or closing, comment or reply, moderation outcome.
- **Reports:** notice reach and read rate, poll and survey results, engagement by group, moderation log, event attendance.
- **Entities:** Notice, NoticeAudience, NoticeDelivery, Acknowledgement, Post, Comment, Reaction, Group, Event, Rsvp, Poll, PollVote, Survey, SurveyResponse, ModerationAction, Listing, LostFoundItem, RideOffer.
- **Integrations:** WhatsApp provider, SMS gateway, email provider, push gateway, translation service, calendar export (ICS).
