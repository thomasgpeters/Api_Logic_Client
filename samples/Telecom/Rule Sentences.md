# Telecom: the rules as sentences

This file lists sentences to try on App Builder's Rules page. Each of Northstar Mobile's 39 business rules
(`telecom_rules.py`, the same rules as `Rules.incl`) is written as one plain-English sentence. To test one, open
**Project > Rules**, paste the sentence, choose **Translate**, and compare the result with the expected rule
in brackets after it. The sentences use the model's exact names: entities and attributes as written in
`schema.sql`, the parent's role from a child's foreign key (`ZoneId` gives `Zone`, `RoamingAgreementId` gives
`RoamingAgreement`; a TravelPlanCountry's `CountryCode` gives `Country`), and the children as `<Child>List`
(`PhoneList`, `TravelPlanList`, `TravelPlanCountryList`, `UsageList`, `PlanList`).

Date and rounding arithmetic: the generated rules file has helpers for it, and a translation may use them:
`StudioDays( first, last )` (inclusive days between two ISO dates), `StudioOnOrAfter( a, b )`,
`StudioRound( x, places )` and `StudioRoundUp( x, step )`.

## How to try it

1. In App Builder: **New Project**, choose this sample's `.sqlite`, Create. Keep the generated app's own `Rules.incl`
   (the empty template): copying the sample's `Rules.incl` over it as well would declare the same rules twice.
2. **Project > Rules** (Command-4). The first time, **AI Key…**: paste your Anthropic API key (console.anthropic.com,
   API Keys). It is kept in your Keychain; what is sent is the sentence, the model's names and types, and the rules
   already approved, never your data.
3. Paste a sentence, **Translate** (the AI thinks first: up to a minute or two). It may ask a question; answer it.
   Read the rules it proposes (their titles, in plain terms, their FutureBasic) and **Approve** or **Discard**.
4. Approve a few, then **Generate App**, build in FutureBasic and try them in the app. The approved rules are in
   `<project>/Rules.json`; Generate App writes them into `FBapp/Studio Rules.incl`.

A rule the sample writes as a named function (its note says so) cannot call that function from `Studio Rules.incl`,
which the project builds before `Rules.incl`. Expect the AI to write the arithmetic into the rule's statements, or
leave that rule in `Rules.incl` by hand.

## Pricing

1. A Country's CostPerDay is a typical day abroad at its RoamingAgreement's rates: 0.5 times RatePerGB, plus 30 times RatePerMinute, plus 20 times RatePerText, rounded to 2 places, and empty when the Country has no RoamingAgreement. *[formula: Country.CostPerDay, from RoamingAgreementId, RoamingAgreement.RatePerGB, RoamingAgreement.RatePerMinute, RoamingAgreement.RatePerText]*
2. A Country's DayPrice is its CostPerDay times its Zone's Markup (1 when the Zone has none), rounded up to the next 5, and empty when CostPerDay is empty. *[formula: Country.DayPrice, from CostPerDay, Zone.Markup]*
3. A Plan's ZoneId is copied from its PlanOffer's ZoneId. *[copy: Plan.ZoneId from PlanOffer.ZoneId]*
4. A Phone's ZoneId is copied from its Plan's ZoneId. *[copy: Phone.ZoneId from Plan.ZoneId]*
5. A TravelPlan's ZoneId is copied from its Phone's ZoneId. *[copy: TravelPlan.ZoneId from Phone.ZoneId]*
6. A TravelPlan's Days is the number of days from its StartDate to its EndDate, both included. *[formula: TravelPlan.Days, from StartDate, EndDate]*
7. A TravelPlanCountry's Days is the number of days from its ArriveDate to its LeaveDate, both included. *[formula: TravelPlanCountry.Days, from ArriveDate, LeaveDate]*
8. A TravelPlanCountry's DayPrice is copied from its Country's DayPrice when it is added, and kept when the Country's DayPrice changes later. *[copy: TravelPlanCountry.DayPrice from Country.DayPrice]*
9. A TravelPlanCountry is Included (1) when its Country's ZoneId is the same as its TravelPlan's ZoneId, and not included (0) otherwise. *[formula: TravelPlanCountry.Included, from CountryCode, Country.ZoneId, TravelPlan.ZoneId]*
10. A TravelPlanCountry's Amount is 0 when it is Included, else its Days times its DayPrice, rounded to 2 places. *[formula: TravelPlanCountry.Amount, from Included, Days, DayPrice]*
11. A TravelPlan's CountryCount is the count of its TravelPlanCountryList. *[count: TravelPlan.CountryCount = count of TravelPlanCountryList]*
12. A TravelPlan's Price is the sum of its TravelPlanCountryList's Amount. *[sum: TravelPlan.Price = sum of TravelPlanCountryList.Amount]*

## What the account owes

13. A Plan's MonthlyPrice is copied from its PlanOffer's MonthlyPrice. *[copy: Plan.MonthlyPrice from PlanOffer.MonthlyPrice]*
14. An Account's MonthlyCharges is the sum of its PlanList's MonthlyPrice. *[sum: Account.MonthlyCharges = sum of PlanList.MonthlyPrice]*
15. A Phone's TravelTotal is the sum of its TravelPlanList's Price, counting only travel plans whose Status is Purchased (P). *[sum: Phone.TravelTotal = sum of TravelPlanList.Price where Status = 'P']*
16. A Plan's TravelTotal is the sum of its PhoneList's TravelTotal. *[sum: Plan.TravelTotal = sum of PhoneList.TravelTotal]*
17. An Account's TravelCharges is the sum of its PlanList's TravelTotal. *[sum: Account.TravelCharges = sum of PlanList.TravelTotal]*
18. An Account's Balance is its MonthlyCharges plus its TravelCharges, rounded to 2 places. *[formula: Account.Balance, from MonthlyCharges, TravelCharges]*
19. An Account's Balance may not exceed its CreditLimit. *[constraint on Account: Balance at most CreditLimit; message "Account {AccountNumber}: the balance {Balance} would exceed the credit limit {CreditLimit}"]*

## Checks

20. A TravelPlan's EndDate is on or after its StartDate. *[constraint on TravelPlan: EndDate on or after StartDate; message "The trip ends ({EndDate}) before it starts ({StartDate})"]*
21. A TravelPlan can be Purchased (P) only when its Phone's Status is Active (A). *[constraint on TravelPlan: Status is not 'P', or Phone.Status = 'A'; message "Phone {PhoneId} is not active: the travel plan cannot be bought"]*
22. A TravelPlanCountry's LeaveDate is on or after its ArriveDate. *[constraint on TravelPlanCountry: LeaveDate on or after ArriveDate; message "Leaving {CountryCode} ({LeaveDate}) before arriving ({ArriveDate})"]*
23. A TravelPlanCountry's ArriveDate is on or after its TravelPlan's StartDate, and its LeaveDate is on or before its TravelPlan's EndDate. *[constraint on TravelPlanCountry: ArriveDate on or after TravelPlan.StartDate and LeaveDate on or before TravelPlan.EndDate; message "{CountryCode} ({ArriveDate} to {LeaveDate}) is outside the trip's dates"]*
24. A TravelPlanCountry that is not Included needs its Country to have a RoamingAgreementId. *[constraint on TravelPlanCountry: Included = 1, or Country.RoamingAgreementId is not empty; message "No partner network in {CountryCode}: there is no service there"]*
25. A TravelPlanCountry's CountryCode must name an existing Country. *[parentCheck: TravelPlanCountry.Country; message "There is no country {CountryCode}"]*
26. A Plan's MaxLines is copied from its PlanOffer's MaxLines. *[copy: Plan.MaxLines from PlanOffer.MaxLines]*
27. A Plan's PhoneCount is the count of its PhoneList. *[count: Plan.PhoneCount = count of PhoneList]*
28. A Plan's PhoneCount may not exceed its MaxLines. *[constraint on Plan: PhoneCount at most MaxLines; message "The plan allows {MaxLines} phone(s); it would have {PhoneCount}"]*
29. A RoamingAgreement's ValidTo is on or after its ValidFrom. *[constraint on RoamingAgreement: ValidTo on or after ValidFrom; message "The agreement ends ({ValidTo}) before it starts ({ValidFrom})"]*
30. A RoamingAgreement's RatePerGB, RatePerMinute and RatePerText are none of them negative. *[constraint on RoamingAgreement: RatePerGB, RatePerMinute and RatePerText each 0 or more; message "Rates cannot be negative"]*

## Usage

31. A Plan's DataGB is copied from its PlanOffer's DataGB. *[copy: Plan.DataGB from PlanOffer.DataGB]*
32. A Phone's DataUsedGB is the sum of its UsageList's DataGB. *[sum: Phone.DataUsedGB = sum of UsageList.DataGB]*
33. A Plan's DataUsedGB is the sum of its PhoneList's DataUsedGB. *[sum: Plan.DataUsedGB = sum of PhoneList.DataUsedGB]*
34. A Plan's DataOverGB is its DataUsedGB minus its DataGB, never below 0, rounded to 3 places, and 0 when DataGB is empty (unlimited). *[formula: Plan.DataOverGB, from DataUsedGB, DataGB]*

## Deleting

35. Deleting a TravelPlan deletes its TravelPlanCountryList. *[deleteAction: TravelPlan.TravelPlanCountryList cascade]*
36. Deleting a Phone deletes its TravelPlanList. *[deleteAction: Phone.TravelPlanList cascade]*
37. Deleting a Phone deletes its UsageList. *[deleteAction: Phone.UsageList cascade]*
38. An Account cannot be deleted while it has a PlanList. *[deleteAction: Account.PlanList prevent; message "Account {AccountNumber} still has plans"]*
39. A Plan cannot be deleted while it has a PhoneList. *[deleteAction: Plan.PhoneList prevent; message "The plan still has phones"]*

Total: 39 sentences, one per rule in `telecom_rules.py`: 8 formulas, 9 constraints, 7 sums, 2 counts, 7 copies,
1 parentCheck and 5 deleteActions.
