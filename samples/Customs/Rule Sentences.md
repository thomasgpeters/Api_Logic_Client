# Customs: the rules as sentences

These are the Customs sample's 93 rules, written as one plain-English sentence each, for testing App Builder's
Rules page. Try each sentence on the page (Project > Rules, paste the sentence, Translate) and compare what comes
back with the expected rule in brackets after it. The sentences use the model's exact names from `schema.sql`
(entities, attributes, the parent's role such as `Declaration` or `Tariff`, and child lists such as
`DeclarationLineList`), so the translation has nothing to guess. Code values are given by meaning with the
stored code in parentheses.

A note on dates and rounding: the generated rules file provides `StudioDays( first, last )` (inclusive days
between two ISO dates, so two dates one day apart give 2), `StudioOnOrAfter( a, b )`, `StudioRound( x, places )`
and `StudioRoundUp( x, step )`. Rounding below is `StudioRound`; amounts round to 2 places unless the sentence
says otherwise. Where a rule is written in the sample as a named function, the note says that the function comes
from the sample's `Rules.incl`.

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

## Value and duty

1. A Tariff's DutyRate must be between 0 and 300, and its SpecificRate and RateAbove cannot be negative. *[constraint on Tariff: DutyRate >= 0 and DutyRate <= 300 and SpecificRate >= 0 and RateAbove >= 0; "Tariff {Code}: rates cannot be negative, nor ad valorem over 300 percent"]*
2. An ExchangeRate's Rate must be more than 0. *[constraint on ExchangeRate: Rate > 0; "An exchange rate must be more than 0"]*
3. A DeclarationLine's Tariff must exist. *[parentCheck: DeclarationLine.Tariff; "There is no tariff heading {TariffCode}"]*
4. A DeclarationLine copies its Tariff's DutyRate when it is declared, and a later change to the Tariff leaves it alone. *[copy: DeclarationLine.DutyRate from Tariff.DutyRate]*
5. A DeclarationLine copies its Tariff's SpecificRate when it is declared. *[copy: DeclarationLine.SpecificRate from Tariff.SpecificRate]*
6. A DeclarationLine copies its Tariff's StepAbove when it is declared. *[copy: DeclarationLine.StepAbove from Tariff.StepAbove]*
7. A DeclarationLine copies its Tariff's RateAbove when it is declared. *[copy: DeclarationLine.RateAbove from Tariff.RateAbove]*
8. A DeclarationLine copies its Tariff's AgencyCode when it is declared. *[copy: DeclarationLine.AgencyCode from Tariff.AgencyCode]*
9. A DeclarationLine copies its Tariff's Prohibited flag when it is declared. *[copy: DeclarationLine.Prohibited from Tariff.Prohibited]*
10. A DeclarationLine copies its Tariff's ReferencePrice when it is declared. *[copy: DeclarationLine.ReferencePrice from Tariff.ReferencePrice]*
11. A DeclarationLine's Value is its InvoiceValue times its Declaration's Rate, rounded to 2 places. *[formula: DeclarationLine.Value = StudioRound( InvoiceValue * Declaration.Rate, 2 )]*
12. A DeclarationLine's Duty is 0 when ReliefClaimed is set; otherwise it is the Value times DutyRate percent (but when StepAbove is more than 0 and the Value is above it, StepAbove times DutyRate percent plus the part of the Value above StepAbove times RateAbove percent), plus Quantity times SpecificRate, rounded to 2 places. *[formula: DeclarationLine.Duty = 0 if ReliefClaimed, else StudioRound( ad valorem (stepped above StepAbove at RateAbove) + Quantity * SpecificRate, 2 )]* Note: the sample writes it as `LineDuty`, which comes from the sample's Rules.incl.
13. A DeclarationLine's Wharfage is 0 when its Declaration's Kind is Personal (P), otherwise its Value times its Declaration's WharfageRate divided by 100, rounded to 2 places. *[formula: DeclarationLine.Wharfage = 0 if Declaration.Kind = 'P', else StudioRound( Value * Declaration.WharfageRate / 100, 2 )]*
14. A DeclarationLine's Quantity must be more than 0. *[constraint on DeclarationLine: Quantity > 0; "Quantity {Quantity} must be more than 0"]*
15. A DeclarationLine's InvoiceValue cannot be negative. *[constraint on DeclarationLine: InvoiceValue >= 0; "Value {InvoiceValue} cannot be negative"]*
16. A DeclarationLine can have ReliefClaimed only when its Declaration's ReliefApproved is set. *[constraint on DeclarationLine: not ReliefClaimed or Declaration.ReliefApproved; "Relief is claimed, but the importer is not approved for duty relief"]*
17. An Arrival copies its PortOfEntry's WharfageRate. *[copy: Arrival.WharfageRate from PortOfEntry.WharfageRate]*
18. A Declaration copies its Arrival's WharfageRate. *[copy: Declaration.WharfageRate from Arrival.WharfageRate]*
19. A Declaration's Rate is always its ExchangeRate's Rate. *[formula: Declaration.Rate = ExchangeRate.Rate]*
20. A Declaration's LodgedDate must fall in its ExchangeRate's week: on or after the WeekOf date and less than 7 days after it. *[constraint on Declaration: StudioDays( ExchangeRate.WeekOf, LodgedDate ) between 1 and 7; "Exchange rate {ExchangeRateId} is not the week the entry was lodged"]*
21. A Declaration's ReliefApproved is 1 when its Importer's ReliefApproved is set, otherwise 0. *[formula: Declaration.ReliefApproved = 1 if Importer.ReliefApproved else 0]*
22. A Declaration's LineCount is the number of its DeclarationLineList. *[count: Declaration.LineCount = count of DeclarationLineList]*
23. A Declaration's TotalValue is the sum of its lines' Value. *[sum: Declaration.TotalValue = sum of DeclarationLineList.Value]*
24. A Declaration's TotalDuty is the sum of its lines' Duty. *[sum: Declaration.TotalDuty = sum of DeclarationLineList.Duty]*
25. A Declaration's TotalWharfage is the sum of its lines' Wharfage. *[sum: Declaration.TotalWharfage = sum of DeclarationLineList.Wharfage]*
26. A Declaration's CifValue is its TotalValue plus its Freight and Insurance converted at its Rate (rounded to 2 places), rounded to 2 places. *[formula: Declaration.CifValue = StudioRound( TotalValue + StudioRound( ( Freight + Insurance ) * Rate, 2 ), 2 )]*
27. A Declaration's Allowance is 300 when its Kind is Personal (P) and its Declarant is Resident (R), 50 when Personal (P) and Visitor (V), and 0 otherwise. *[formula: Declaration.Allowance = 300 / 50 / 0 by Kind and Declarant]*
28. A Declaration's AllowanceDuty is the smaller of its Allowance and its TotalValue, times its TotalDuty, divided by its TotalValue, rounded to 2 places; 0 when the TotalValue is 0. *[formula: Declaration.AllowanceDuty = StudioRound( min( Allowance, TotalValue ) * TotalDuty / TotalValue, 2 ) when TotalValue > 0, else 0]*
29. A Declaration's AmountDue is its TotalDuty minus its AllowanceDuty plus its TotalWharfage, rounded to 2 places. *[formula: Declaration.AmountDue = StudioRound( TotalDuty - AllowanceDuty + TotalWharfage, 2 )]*
30. A Declaration's Paid is the sum of its payments' Amount. *[sum: Declaration.Paid = sum of PaymentList.Amount]*
31. A Declaration's Balance is its AmountDue minus its Paid, rounded to 2 places. *[formula: Declaration.Balance = StudioRound( AmountDue - Paid, 2 )]*
32. A Declaration's Paid cannot be more than its AmountDue. *[constraint on Declaration: Paid <= AmountDue; "Entry {EntryNumber}: paid {Paid}, more than the {AmountDue} due"]*
33. When a Declaration has a Statement, the Statement's ImporterId must be the Declaration's ImporterId. *[constraint on Declaration: StatementId empty or Statement.ImporterId = ImporterId; "Statement {StatementId} is another importer's"]*
34. A Declaration whose Kind is Personal (P) must have a Declarant of Resident (R) or Visitor (V). *[constraint on Declaration: Kind <> 'P' or Declarant in ('R', 'V'); "A personal declaration says resident (R) or visitor (V)"]*
35. A Payment's Amount must be more than 0. *[constraint on Payment: Amount > 0; "A payment must be more than 0"]*
36. A Payment has either a DeclarationId or a StatementId, not both and not neither. *[constraint on Payment: exactly one of DeclarationId, StatementId is set; "A payment is for a declaration or for a statement"]*

## The manifest

37. A MasterBill's HouseCount is the number of its HouseBillList. *[count: MasterBill.HouseCount = count of HouseBillList]*
38. A MasterBill's HousePackages is the sum of its house bills' Packages. *[sum: MasterBill.HousePackages = sum of HouseBillList.Packages]*
39. A MasterBill's ManifestMatch is 1 when its HouseCount is 0 or its HousePackages equals its Packages, otherwise 0. *[formula: MasterBill.ManifestMatch = 1 if HouseCount = 0 or HousePackages = Packages, else 0]*
40. A HouseBill copies its MasterBill's ArrivalId. *[copy: HouseBill.ArrivalId from MasterBill.ArrivalId]*
41. A HouseBill's LateFiling is 1 when its SecurityFiled date is less than one day before its LadingDate, or either date is empty, otherwise 0. *[formula: HouseBill.LateFiling = 1 if SecurityFiled or LadingDate empty, or StudioDays( SecurityFiled, LadingDate ) < 2, else 0]*
42. A Declaration copies its HouseBill's MasterBillId. *[copy: Declaration.MasterBillId from HouseBill.MasterBillId]*
43. When a Declaration has a HouseBill, the HouseBill's ArrivalId must be the Declaration's ArrivalId. *[constraint on Declaration: HouseBillId empty or HouseBill.ArrivalId = ArrivalId; "House bill {HouseBillId} came on another arrival"]*

## Risk and lanes

44. A Declaration copies its Importer's CompliancePoints when it is lodged, and later changes to the Importer leave it alone. *[copy: Declaration.CompliancePoints from Importer.CompliancePoints]*
45. An Importer's DeclarationCount is the number of its DeclarationList. *[count: Importer.DeclarationCount = count of DeclarationList]*
46. An Inspection's Penalty is 25 when its Result is Failed (F), otherwise 0. *[formula: Inspection.Penalty = 25 if Result = 'F', else 0]*
47. A Declaration's Penalties is the sum of its inspections' Penalty. *[sum: Declaration.Penalties = sum of InspectionList.Penalty]*
48. An Importer's PenaltyPoints is the sum of its declarations' Penalties. *[sum: Importer.PenaltyPoints = sum of DeclarationList.Penalties]*
49. An Importer's CompliancePoints is its ComplianceBase minus its PenaltyPoints, as a whole number and never below 0. *[formula: Importer.CompliancePoints = max( 0, ComplianceBase - PenaltyPoints )]*
50. A DeclarationLine's Undervalued is 1 when its ReferencePrice and Quantity are more than 0 and its Value divided by its Quantity is less than half its ReferencePrice, otherwise 0. *[formula: DeclarationLine.Undervalued = 1 if ReferencePrice > 0 and Quantity > 0 and Value / Quantity < ReferencePrice / 2, else 0]*
51. A Declaration's UndervaluedLines is the number of its lines that are Undervalued. *[count: Declaration.UndervaluedLines = count of DeclarationLineList where Undervalued]*
52. A Declaration's RiskScore is its Country's RiskWeight, plus half of what its CompliancePoints is short of 100, plus 20 when its Importer is not Registered, plus 15 when its Importer's RegisteredSince is empty or less than 365 days before its LodgedDate, minus 30 when its Importer's TrustedTrader is AEO, plus 20 for each of its UndervaluedLines, plus 40 when it has a Container whose SealIntact is not set, plus 20 when it has a HouseBill with LateFiling set, rounded to a whole number and never below 0. *[formula: Declaration.RiskScore = the sum of those points, StudioRound( score, 0 ), not below 0]* Note: the sample writes it as `DeclarationRiskScore`, which comes from the sample's Rules.incl.
53. A Declaration's Lane is Red (R) when its RandomDraw is under 0.03; otherwise Red (R) when its RiskScore is 60 or more, Yellow (Y) when it is 30 or more, Blue (B) when its Importer's TrustedTrader is AEO and its AuditFlag is set, and Green (G) for the rest. *[formula: Declaration.Lane = 'R' / 'Y' / 'B' / 'G' by RandomDraw, RiskScore, Importer.TrustedTrader and AuditFlag]* Note: the sample writes it as `DeclarationLane`, which comes from the sample's Rules.incl.

## Release

54. A DeclarationLine's ApprovedPermits is the number of its permits whose Status is Approved (A). *[count: DeclarationLine.ApprovedPermits = count of PermitList where Status = 'A']*
55. A DeclarationLine's PermitMissing is 1 when it has an AgencyCode and its ApprovedPermits is 0, otherwise 0. *[formula: DeclarationLine.PermitMissing = 1 if AgencyCode not empty and ApprovedPermits = 0, else 0]*
56. A Permit's AgencyCode must be its DeclarationLine's AgencyCode. *[constraint on Permit: AgencyCode = DeclarationLine.AgencyCode; "Permit {Number} is from {AgencyCode}: the goods need another agency's"]*
57. A Declaration's ProhibitedLines is the number of its lines that are Prohibited. *[count: Declaration.ProhibitedLines = count of DeclarationLineList where Prohibited]*
58. A Declaration's PermitsMissing is the number of its lines whose PermitMissing is set. *[count: Declaration.PermitsMissing = count of DeclarationLineList where PermitMissing]*
59. A Declaration's OpenHolds is the number of its holds that are Open. *[count: Declaration.OpenHolds = count of HoldList where Open]*
60. A Hold whose Source is Agency (A) must have an AgencyCode. *[constraint on Hold: Source <> 'A' or AgencyCode not empty; "An agency hold names its agency"]*
61. A Declaration's PassedChecks is the number of its inspections whose Result is Passed (P). *[count: Declaration.PassedChecks = count of InspectionList where Result = 'P']*
62. A Declaration's PassedExams is the number of its inspections whose Result is Passed (P) and whose Kind is Physical examination (P) or X-ray scan (X). *[count: Declaration.PassedExams = count of InspectionList where Result = 'P' and Kind in ('P', 'X')]*
63. A Declaration's FailedInspections is the number of its inspections whose Result is Failed (F). *[count: Declaration.FailedInspections = count of InspectionList where Result = 'F']*
64. A Declaration's ReleaseReason is the first of these that applies, and empty when none does: its LineCount is 0; it has ProhibitedLines; its Arrival's ArrivedDate is empty; it has a MasterBill whose ManifestMatch is not set; it has OpenHolds; it has PermitsMissing; it has FailedInspections; its Lane is Red (R) and its PassedExams is 0; its Lane is Yellow (Y) and its PassedChecks is 0; its Balance is more than 0 and it has no Statement. *[formula: Declaration.ReleaseReason = the first reason's text, else empty]* Note: the sample writes it as `DeclarationReleaseReason` (with the reason texts), which comes from the sample's Rules.incl.
65. A Declaration's Releasable is 1 when its ReleaseReason is empty, otherwise 0. *[formula: Declaration.Releasable = 1 if ReleaseReason empty, else 0]*
66. A Declaration's Status can be Released (R) only when it is Releasable. *[constraint on Declaration: Status <> 'R' or Releasable = 1; "Entry {EntryNumber} is not released: {ReleaseReason}"]*

## The bond

67. An Importer's StatementBalance is the sum of its statements' Balance where the Status is Open (O). *[sum: Importer.StatementBalance = sum of StatementList.Balance where Status = 'O']*
68. An Importer's StatementBalance cannot be more than its BondAmount. *[constraint on Importer: StatementBalance <= BondAmount; "{Name}: its statements would owe {StatementBalance}, more than its bond {BondAmount} - pay first"]*
69. An Importer's YearDuty is the sum of its declarations' TotalDuty where the Status is Released (R). *[sum: Importer.YearDuty = sum of DeclarationList.TotalDuty where Status = 'R']*
70. An Importer's RequiredBond is 10 percent of its YearDuty, rounded to whole dollars, and at least 10,000. *[formula: Importer.RequiredBond = max( 10000, StudioRound( YearDuty * 0.10, 0 ) )]*
71. An Importer's BondSufficient is 1 when its BondAmount is at least its RequiredBond, otherwise 0. *[formula: Importer.BondSufficient = 1 if BondAmount >= RequiredBond, else 0]*
72. A Statement's Total is the sum of its declarations' AmountDue where the Status is Released (R). *[sum: Statement.Total = sum of DeclarationList.AmountDue where Status = 'R']*
73. A Statement's Paid is the sum of its payments' Amount. *[sum: Statement.Paid = sum of PaymentList.Amount]*
74. A Statement's Balance is its Total minus its Paid, rounded to 2 places. *[formula: Statement.Balance = StudioRound( Total - Paid, 2 )]*
75. A Statement's Status can be Closed (C) only when its Balance is 0 or less. *[constraint on Statement: Status <> 'C' or Balance <= 0; "Statement {Period} still owes {Balance}: it cannot be closed"]*
76. A Statement's Importer must have OnStatement set. *[constraint on Statement: Importer.OnStatement; "The importer does not pay on statements"]*

## The gate

77. A Movement's Reason is the first of these that applies, and empty when none does: its Declaration's Status is not Released (R); its TransponderRead is not set; its ObservedSeal is not its Container's SealNumber; its Truck's ClearedUntil is before its MoveDate; its Driver's ClearedUntil is before its MoveDate; its Route is not Approved. *[formula: Movement.Reason = the first failing check's text, else empty; the dates with StudioOnOrAfter]* Note: the sample writes it as `MovementReason` (with the reason texts), which comes from the sample's Rules.incl.
78. A Movement's Lane is Gate open (G) when its Reason is empty, otherwise Stop (R). *[formula: Movement.Lane = 'G' if Reason empty, else 'R']*
79. A Movement's Status can be Gate out (O) only when its Lane is G. *[constraint on Movement: Status <> 'O' or Lane = 'G'; "The gate stays closed: {Reason}"]*
80. A Movement's ContainerId must be its Declaration's ContainerId. *[constraint on Movement: ContainerId = Declaration.ContainerId; "Container {ContainerId} is not the one entry {DeclarationId} declares"]*

## Deleting

81. A Tariff cannot be deleted while it has declaration lines. *[deleteAction: Tariff.DeclarationLineList prevent; "Tariff {Code} is used by declarations"]*
82. An Importer cannot be deleted while it has declarations. *[deleteAction: Importer.DeclarationList prevent; "{Name} has declarations"]*
83. An Importer cannot be deleted while it has statements. *[deleteAction: Importer.StatementList prevent; "{Name} has statements"]*
84. An Arrival cannot be deleted while it has containers. *[deleteAction: Arrival.ContainerList prevent; "Arrival {VoyageNumber} still has containers"]*
85. An Arrival cannot be deleted while it has master bills. *[deleteAction: Arrival.MasterBillList prevent; "Arrival {VoyageNumber} still has bills of lading"]*
86. A HouseBill cannot be deleted while it has declarations. *[deleteAction: HouseBill.DeclarationList prevent; "House bill {Number} is declared"]*
87. Deleting a MasterBill deletes its house bills. *[deleteAction: MasterBill.HouseBillList cascade]*
88. Deleting a DeclarationLine deletes its permits. *[deleteAction: DeclarationLine.PermitList cascade]*
89. A Declaration cannot be deleted while it has payments. *[deleteAction: Declaration.PaymentList prevent; "Entry {EntryNumber} has payments: it cannot be deleted"]*
90. A Declaration cannot be deleted while it has movements. *[deleteAction: Declaration.MovementList prevent; "Entry {EntryNumber} has moved through the gate"]*
91. A Declaration cannot be deleted while it has inspections. *[deleteAction: Declaration.InspectionList prevent; "Entry {EntryNumber} was inspected: the record stays"]*
92. Deleting a Declaration deletes its declaration lines. *[deleteAction: Declaration.DeclarationLineList cascade]*
93. Deleting a Declaration deletes its holds. *[deleteAction: Declaration.HoldList cascade]*

Total: 93 sentences, one for each rule in `customs_rules.py` (20 constraints, 12 copies, 11 counts, 11 sums,
25 formulas, 1 parent check, 13 delete actions).
