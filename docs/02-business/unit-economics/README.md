# Unit economics (first model, 12 November 2026)

Made with the `founder-cfo` skill (`.claude/skills/founder-cfo`). Inputs, sources and estimates: `sources.md`. The full report for each scenario is next to its input file (`*.report.md`). This is a first model built from list prices and estimates. Replace the estimates with quotes and with the pilot's measured numbers before publishing prices (OQ-3). Not financial or tax advice: a chartered accountant should check the structure and GST treatment before money moves.

## The answer in one table

One "unit" is one flat billed for one month. Fixed costs are monthly. Year 1 starts at pilot launch (3 free months, then one more 500-flat society every 2 months, reaching 2,500 billed flats in month 12).

| Scenario | Cost per flat | Left per flat | Fixed a month | Break-even | Year 1 operating result | Cash needed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rs 10, planned AWS setup | Rs 1.54 | Rs 8.46 | Rs 34,714 | 4,106 flats | -Rs 3.11 lakh | Rs 4.89 lakh |
| Rs 15, planned AWS setup | Rs 1.66 | Rs 13.34 | Rs 34,714 | 2,603 flats | -Rs 2.50 lakh | Rs 4.28 lakh |
| Rs 20, planned AWS setup | Rs 1.78 | Rs 18.22 | Rs 34,714 | 1,906 flats | -Rs 1.89 lakh | Rs 3.81 lakh |
| Rs 10, lean pilot setup | Rs 1.54 | Rs 8.46 | Rs 11,273 | 1,334 flats | -Rs 0.30 lakh | Rs 2.32 lakh |
| Rs 15, lean pilot setup | Rs 1.66 | Rs 13.34 | Rs 11,273 | 846 flats | +Rs 0.31 lakh | Rs 2.21 lakh |
| Rs 20, lean pilot setup | Rs 1.78 | Rs 18.22 | Rs 11,273 | 619 flats | +Rs 0.92 lakh | Rs 2.16 lakh |
| Rs 15, planned, notices billed as WhatsApp marketing | Rs 3.25 | Rs 11.75 | Rs 34,714 | 2,955 flats | -Rs 2.70 lakh | Rs 4.48 lakh |

"Cash needed" includes Rs 1.78 lakh of one-off costs (security test, lawyer, accountant, registrations, dev environment during the build). In no scenario is that one-off spend earned back within year 1. All figures are before paying the founder anything.

## What it means

1. **Messaging is not the problem.** About 7.6 messages per flat per month cost about Rs 1.3, roughly 9% of a Rs 15 price. The earlier fear (architecture spec 13.6) that WhatsApp could take 10 to 50% of revenue was based on Rs 0.15 to 0.50 per message; Meta's India utility rate is now Rs 0.115 plus GST.
2. **Fixed infrastructure is the problem at small scale.** The planned production setup costs about Rs 34,700 a month before the first flat pays. At Rs 15 that needs about 2,600 billed flats (six 500-flat societies) just to break even. It is the right setup for 50 societies, not for one.
3. **Price matters less than size.** Going from Rs 15 to Rs 20 cuts break-even from 2,603 to 1,906 flats. Cutting fixed costs to the lean setup cuts it to 846 flats.
4. **The line to watch is how many flats are billed and when.** Volume -20% makes the Rs 15 planned case lose a further Rs 33,000 in year 1. The ramp (how fast societies join after the pilot) is an estimate; your interviews in START-HERE step 3 are where it gets real.

## Three ways to improve the margin (each from a tool run)

| Lever | What changes | Effect (Rs 15 price) |
| --- | --- | --- |
| Run the first societies on the lean setup, move to the planned setup at an agreed trigger | Fixed Rs 34,714 to Rs 11,273 a month | Break-even 2,603 to 846 flats; year 1 from -Rs 2.50 lakh to +Rs 0.31 lakh. Needs decision D-9: it trades automatic failover for cost |
| Keep society notices off WhatsApp marketing (app and push first; WhatsApp only for emergency notices and acknowledgement reminders, which is already the template design) | Avoids about Rs 1.59 per flat | Break-even stays at 2,603 instead of 2,955 flats |
| Ask societies to pay our invoice by NEFT or UPI to our account instead of a gateway | Removes 2.36% of price | Rs 0.35 more per flat at Rs 15 |

## Business registration and GST

- Not GST-registered means the 18% GST on AWS, Meta and MSG91 is a cost (it is included above). After registration most of it is recoverable, which cuts costs by about 15%, but you then add 18% GST to your invoice to societies. Registration is compulsory for services above Rs 20 lakh a year of turnover; your accountant will advise whether to register voluntarily earlier.
- Paying pilot societies need a proper invoice from a registered business. See START-HERE step 2 for when to register.

## Re-running it

```bash
# change an assumption in build_inputs.py (or edit a .json directly), then:
python3 docs/02-business/unit-economics/build_inputs.py docs/02-business/unit-economics
python3 .claude/skills/founder-cfo/unit_economics.py docs/02-business/unit-economics/rs15-planned.json --out docs/02-business/unit-economics/rs15-planned.report.md
# quick what-ifs without editing:
python3 .claude/skills/founder-cfo/unit_economics.py docs/02-business/unit-economics/rs15-lean.json --price 12
python3 .claude/skills/founder-cfo/unit_economics.py docs/02-business/unit-economics/rs15-lean.json --volume 0.5
```

## Next numbers to replace with real ones

1. Your own RGHCL society's flat count, and how many RGHCL societies you can realistically reach in year 1 (interviews).
2. Messages per flat per month, measured in the pilot (metrics plan: message cost per society).
3. Quotes for the security test, lawyer and accountant.
4. An AWS calculator estimate for the chosen setup, then the first real AWS bill.
