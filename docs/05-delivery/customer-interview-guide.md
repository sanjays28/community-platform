# Customer interview guide

Status: Ready to use. Goal: test the riskiest assumptions before and during the build (open questions OQ-1, OQ-2, OQ-8, OQ-10 and the RGHCL questions). Talk to 8 to 10 people: 4 treasurers or accountants of societies, 2 secretaries or presidents, 2 RGHCL committee members (start with your own project), 2 residents. 30 to 40 minutes each. Do not pitch until the last 5 minutes; listen for what they do today and what it costs them.

## Before the interview

- Tell them you are building software for associations and want to learn how they manage things today; nothing to buy.
- Ask permission to take notes. Do not record personal financial details of residents.
- If you live in their society, say so up front.

## Questions for treasurers and committee members

**Their society**

1. How many flats, how many occupied, and who runs maintenance today (association, builder, RGHCL, facility company)?
2. Is the association registered? Under which law? Who are the office bearers?

**Money today**

3. Walk me through last month's maintenance collection, step by step. What tools did you use?
4. How do residents pay? What share pays by UPI, bank transfer, cash, cheque? If cash: who collects it, door to door or at an office, and how does it reach the bank? (OQ-18, collector mode FIN-37)
5. How do you know who has paid? How long does matching payments take each month?
6. What happens when someone says "I already paid"?
7. How do you handle late payers? Is there a late fee? Does it cause arguments?
8. How are expenses approved and recorded? Who keeps the bills?
9. Who does the accounts and the audit? How much does that cost per year? What does the auditor ask for that is hard to give?
10. Have there been disputes about money in the last year? What started them?

**Communication and complaints**

11. How do you send notices today? How do you know people read them?
12. How do residents raise complaints? What happens next? How long does it take?

**Gate (mainly for larger societies)**

13. How are visitors handled at the gate today? Is anyone unhappy with it?

**Software today**

14. Do you use any app (NoBrokerHood, MyGate, ADDA, Excel, Tally)? What do you like and dislike? What does it cost the society?
15. If you could fix one thing about managing the society, what would it be?

**Money question (only after the above)**

16. If a tool removed [the pain they described], who would decide to buy it and how?
17. Societies pay roughly Rs 10 to 20 per flat per month for such software. Where would that be fair or unfair for you, and what would make it worth it?

**Close (show the demo if M1 exists, or the flows)**

18. Show journeys J-2 and J-3 (`docs/04-specs/flows/02-user-journey-maps.md`) or the mock dashboard. Ask: what is missing, what is confusing, what would stop you using it?
19. Would you try it as a pilot? What would you need from me?
20. Who else should I talk to?

## Questions for residents

1. How do you pay maintenance today? Any trouble?
2. Have you ever been told you had not paid when you had? What happened?
3. How do you hear about society notices? Which do you actually read?
4. Have you raised a complaint? What happened?
5. Would you install an app for the society, or prefer WhatsApp links? Which language?
6. Would you like to see where the society's money goes? How much detail?
7. Whose phone do you use for society matters: your own, or a family member's? Is it a smartphone? Would a short video in Kannada help you use a new app? (OQ-19, GEN-21, GEN-22)

## After each interview (same day)

Record in a simple table: date, role, society size, current tools, top 3 pains in their words, what they pay today, reaction to price, pilot interest (yes, maybe, no), referrals. After 8 interviews, update: personas (BRD section 10), journey scores (`flows/02-user-journey-maps.md`), open questions (`docs/02-business/35-open-questions-decisions.md`), and the gap analysis.

## Signals to watch

| Strong signal | Weak signal |
| --- | --- |
| They describe recent pain in detail and with numbers (hours, disputes, rupees) | "It would be nice to have" |
| They ask when they can start or offer their data | Polite praise with no next step |
| They name a decision maker and a budget | "We will discuss in the committee" with no date |
