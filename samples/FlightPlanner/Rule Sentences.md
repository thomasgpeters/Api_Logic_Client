# Flight Planner: the rules as sentences

This is the Flight Planner sample's rules written as plain sentences, one per rule. Use it to test App Builder's Rules
page: open Project > Rules, paste a sentence, press Translate, and compare the result with the expected rule in brackets
after it. The sentences use the model's exact names from `schema.sql` (entities, attributes), the role names a child
uses for its parent (`Pilot`, `Aircraft`, `FromAirport`, `ToAirport`, `Runway`, `Weather`, `AircraftStation`,
`FlightPlan`) and the parent's list names (`LegList`, `LoadItemList`, `EndorsementList`, ...), as `flight_rules.py`
does. Codes are written by meaning with the code in parentheses.

Notes:
- The generated rules file provides helpers for date and rounding arithmetic: `StudioDays( first, last )` (inclusive
  days between two ISO dates), `StudioOnOrAfter( a, b )`, `StudioRound( x, places )` and `StudioRoundUp( x, step )`.
  Rounding in this sample is to the nearest (`StudioRound`).
- Some rules call a function plain wording can't compute. Each of those carries a note naming the function, which
  comes from the sample's `Rules.incl`: the great circle (`LegGreatCircle`), the wind triangle (`LegWindTriangle`),
  the crosswind (`FlightCrosswind`), the density-altitude factor (`FlightDistanceFactor`), the VFR cruising altitude
  (`FlightAltitudeOK`), the VFR minimums (`FlightMinimumsOK`), the end of a month some calendar months on
  (`FlightEndOfMonthAfter`), an age on a date (`FlightAgeOn`), the 90-day window (`FlightWithin90`) and clock time
  plus minutes (`FlightClockPlus`).
- Fuel weighs 6 lb a gallon (100LL).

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

## Airports and weather

1. An Airport's ClosedNotams counts its active Notams (Active) whose Kind is Closed (C) or TFR (T). *[count: Airport.ClosedNotams = count of NotamList where Active and Kind in (C, T)]*
2. A Runway's Variation is copied from its Airport's Variation. *[copy: Runway.Variation from Airport.Variation]*
3. A Runway's Airspace is copied from its Airport's Airspace. *[copy: Runway.Airspace from Airport.Airspace]*
4. A Weather's DensityAltitude is the pressure altitude (the Airport's Elevation + (29.92 - Altimeter) x 1000) plus 120 x (Temperature - (15 - 2 x pressure altitude / 1000)), rounded to a whole foot. *[formula: Weather.DensityAltitude]*
5. A Weather's Category is LIFR when the Ceiling is under 500 or the Visibility under 1, IFR when the Ceiling is under 1000 or the Visibility under 3, MVFR when the Ceiling is 3000 or less or the Visibility 5 or less, and VFR otherwise (no Ceiling counts as none at all). *[formula: Weather.Category]*

## The aircraft

6. An Aircraft's CruiseKnots is copied from its AircraftType's CruiseKnots. *[copy: Aircraft.CruiseKnots from AircraftType.CruiseKnots]*
7. An Aircraft's FuelBurn is copied from its AircraftType's FuelBurn. *[copy: Aircraft.FuelBurn from AircraftType.FuelBurn]*
8. An Aircraft's UsableFuel is copied from its AircraftType's UsableFuel. *[copy: Aircraft.UsableFuel from AircraftType.UsableFuel]*
9. An Aircraft's MaxCrosswind is copied from its AircraftType's MaxCrosswind. *[copy: Aircraft.MaxCrosswind from AircraftType.MaxCrosswind]*
10. An Aircraft's TakeoffDistance is copied from its AircraftType's TakeoffDistance. *[copy: Aircraft.TakeoffDistance from AircraftType.TakeoffDistance]*
11. An Aircraft's LandingDistance is copied from its AircraftType's LandingDistance. *[copy: Aircraft.LandingDistance from AircraftType.LandingDistance]*
12. An Aircraft's TaxiFuel is copied from its AircraftType's TaxiFuel. *[copy: Aircraft.TaxiFuel from AircraftType.TaxiFuel]*
13. An Aircraft's ClimbFuel is copied from its AircraftType's ClimbFuel. *[copy: Aircraft.ClimbFuel from AircraftType.ClimbFuel]*
14. An Aircraft's EmptyMoment is EmptyWeight x EmptyArm, rounded to 0.1. *[formula: Aircraft.EmptyMoment]*
15. An Aircraft's AnnualDue is the last day of the month 12 calendar months after LastAnnual. *[formula: Aircraft.AnnualDue]* (The end of the month comes from `FlightEndOfMonthAfter` in the sample's Rules.incl.)
16. An Aircraft's TransponderDue is the last day of the month 24 calendar months after LastTransponder. *[formula: Aircraft.TransponderDue]* (`FlightEndOfMonthAfter`.)
17. An Aircraft's EltDue is the last day of the month 12 calendar months after LastElt. *[formula: Aircraft.EltDue]* (`FlightEndOfMonthAfter`.)
18. An Aircraft's HoursSince100 is Hours100Base + FlownMinutes / 60, rounded to 0.1. *[formula: Aircraft.HoursSince100]*
19. An Aircraft's FlownMinutes is the sum of the Minutes of its closed (C) FlightPlans. *[sum: Aircraft.FlownMinutes = sum of FlightPlanList.Minutes where Status = C]*
20. An AircraftType can't be deleted while Aircraft of that type are on file. *[deleteAction: AircraftType.AircraftList prevent]*
21. An Aircraft can't be deleted while it has FlightPlans. *[deleteAction: Aircraft.FlightPlanList prevent]*
22. Deleting an Aircraft deletes its AircraftStations. *[deleteAction: Aircraft.AircraftStationList cascade]*

## The pilot

23. A Pilot's MedicalExpires is the last day of the month 60 calendar months after MedicalExam when the Pilot was under 40 on the MedicalExam date (by BirthDate), otherwise 24 months after; empty without a MedicalClass or a MedicalExam. *[formula: Pilot.MedicalExpires]* (`FlightEndOfMonthAfter` and `FlightAgeOn` from the sample's Rules.incl.)
24. A Pilot's BasicMedUntil is the earlier of the end of the month 24 calendar months after BasicMedCourse and the end of the month 48 calendar months after BasicMedExam; empty unless both dates are given. *[formula: Pilot.BasicMedUntil]* (`FlightEndOfMonthAfter`.)
25. A Pilot's ReviewDue is the last day of the month 24 calendar months after FlightReview. *[formula: Pilot.ReviewDue]* (`FlightEndOfMonthAfter`.)
26. A LogbookEntry is Recent when its EntryDate falls within the 90 days up to its Pilot's AsOf. *[formula: LogbookEntry.Recent]* (`FlightWithin90` from the sample's Rules.incl: 0 to 90 days before AsOf.)
27. A LogbookEntry's NightLandings may not be more than its Landings. *[constraint on LogbookEntry: NightLandings <= Landings]*
28. A Pilot's Landings90 is the sum of the Landings of their Recent LogbookEntries. *[sum: Pilot.Landings90 = sum of LogbookEntryList.Landings where Recent]*
29. A Pilot's NightLandings90 is the sum of the NightLandings of their Recent LogbookEntries. *[sum: Pilot.NightLandings90 = sum of LogbookEntryList.NightLandings where Recent]*
30. An Endorsement is Recent when its EndorsedDate falls within the 90 days up to its Pilot's AsOf. *[formula: Endorsement.Recent]* (`FlightWithin90`.)
31. A Pilot's SoloEndorsements counts their Recent Endorsements whose Kind is Solo (S). *[count: Pilot.SoloEndorsements = count of EndorsementList where Kind = S and Recent]*
32. A Pilot's ClassBEndorsements counts their Recent Endorsements whose Kind is Class B (B). *[count: Pilot.ClassBEndorsements = count of EndorsementList where Kind = B and Recent]*
33. A cross-country (X) Endorsement must name its FlightPlan. *[constraint on Endorsement: Kind <> X or FlightPlanId is not empty]*
34. A Pilot's FlightCount counts their closed (C) FlightPlans. *[count: Pilot.FlightCount = count of FlightPlanList where Status = C]*
35. A Pilot's FlownMinutes is the sum of the Minutes of their closed (C) FlightPlans. *[sum: Pilot.FlownMinutes = sum of FlightPlanList.Minutes where Status = C]*
36. A Pilot can't be deleted while they have FlightPlans. *[deleteAction: Pilot.FlightPlanList prevent]*
37. Deleting a Pilot deletes their LogbookEntries. *[deleteAction: Pilot.LogbookEntryList cascade]*
38. Deleting a Pilot deletes their Endorsements. *[deleteAction: Pilot.EndorsementList cascade]*

## A leg

The natural sentence "a Leg's Distance and TrueCourse come from the great circle between its airports" needs two
rules, one per attribute (39 and 40); the same holds for the wind triangle (42 and 43).

39. A Leg's Distance is the great-circle distance in nautical miles from its FromAirport to its ToAirport (Latitude and Longitude), rounded to 0.1. *[formula: Leg.Distance]* (`LegGreatCircle` from the sample's Rules.incl.)
40. A Leg's TrueCourse is the initial great-circle true course from its FromAirport to its ToAirport, in whole degrees 0 to 359. *[formula: Leg.TrueCourse]* (`LegGreatCircle`.)
41. A Leg's MagneticCourse is TrueCourse + the FromAirport's Variation, kept within 0 to 359. *[formula: Leg.MagneticCourse]*
42. A Leg's WindCorrection is the wind correction angle from the wind triangle: TrueCourse, the FlightPlan's CruiseKnots, WindDirection and WindSpeed, in whole degrees. *[formula: Leg.WindCorrection]* (`LegWindTriangle` from the sample's Rules.incl.)
43. A Leg's GroundSpeed is the ground speed from the same wind triangle, in whole knots. *[formula: Leg.GroundSpeed]* (`LegWindTriangle`.)
44. A Leg's TrueHeading is TrueCourse + WindCorrection, kept within 0 to 359. *[formula: Leg.TrueHeading]*
45. A Leg's MagneticHeading is TrueHeading + the FromAirport's Variation, kept within 0 to 359. *[formula: Leg.MagneticHeading]*
46. A Leg's Minutes is Distance / GroundSpeed x 60, rounded to a whole minute; empty when GroundSpeed is 0. *[formula: Leg.Minutes]*
47. A Leg's Fuel is Minutes / 60 x the FlightPlan's FuelBurn, rounded to 0.1. *[formula: Leg.Fuel]*
48. A Leg's ToAirspace is copied from its ToAirport's Airspace. *[copy: Leg.ToAirspace from ToAirport.Airspace]*
49. A Leg's LandingDistance is the FlightPlan's LandingDistance x (1 + 0.10 x the Weather's DensityAltitude / 1000, no less than 1), rounded to a whole foot. *[formula: Leg.LandingDistance]* (`FlightDistanceFactor` from the sample's Rules.incl.)
50. A Leg's Crosswind is the crosswind component on its Runway (Heading and Variation) from its Weather's WindDirection and the stronger of WindSpeed and Gust, in whole knots; empty without a Runway or Weather. *[formula: Leg.Crosswind]* (`FlightCrosswind` from the sample's Rules.incl.)
51. A Leg's Problem is the first of these that applies, else empty: the Altitude is not a VFR cruising altitude for the MagneticCourse (more than 3,000 ft above the higher of the two airports' Elevation, odd thousands + 500 for courses 0 to 179, even for 180 to 359); the ToAirport has ClosedNotams; no Runway chosen; LandingDistance x 1.5 longer than the Runway's Length; no Weather briefed; Crosswind above the FlightPlan's MaxCrosswind; the Weather's Visibility or Ceiling below the VFR minimums for ToAirspace, the FlightPlan's Night and Student. *[formula: Leg.Problem]* (`FlightAltitudeOK` and `FlightMinimumsOK` from the sample's Rules.incl.)
52. A Leg's FromAirport must exist. *[parentCheck: Leg.FromAirport]*
53. A Leg's ToAirport must exist. *[parentCheck: Leg.ToAirport]*
54. A Leg's FromAirportId and ToAirportId must differ. *[constraint on Leg: FromAirportId <> ToAirportId]*
55. A Leg's WindSpeed must be less than its FlightPlan's CruiseKnots. *[constraint on Leg: WindSpeed < FlightPlan.CruiseKnots]*
56. A Leg's Altitude must be at least 1,000 ft above the higher of its FromAirport's and ToAirport's Elevation. *[constraint on Leg: Altitude >= max(FromAirport.Elevation, ToAirport.Elevation) + 1000]*
57. A Leg's Runway, when chosen, must be at its ToAirport. *[constraint on Leg: RunwayId is empty or Runway.AirportId = ToAirportId]*
58. A Leg's Weather, when briefed, must be its ToAirport's. *[constraint on Leg: WeatherId is empty or Weather.AirportId = ToAirportId]*

## The load

59. A LoadItem's Arm is copied from its AircraftStation's Arm. *[copy: LoadItem.Arm from AircraftStation.Arm]*
60. A LoadItem's MaxWeight is copied from its AircraftStation's MaxWeight. *[copy: LoadItem.MaxWeight from AircraftStation.MaxWeight]*
61. A LoadItem's Moment is Weight x Arm, rounded to 0.1. *[formula: LoadItem.Moment]*
62. A LoadItem's Weight may not be more than its MaxWeight. *[constraint on LoadItem: Weight <= MaxWeight]*
63. A LoadItem's AircraftStation must belong to its FlightPlan's Aircraft. *[constraint on LoadItem: AircraftStation.AircraftId = FlightPlan.AircraftId]*
64. A FlightPlan's PersonsOnBoard is the sum of its LoadItems' Persons. *[sum: FlightPlan.PersonsOnBoard = sum of LoadItemList.Persons]*
65. A FlightPlan's PayloadWeight is the sum of its LoadItems' Weight. *[sum: FlightPlan.PayloadWeight = sum of LoadItemList.Weight]*
66. A FlightPlan's PayloadMoment is the sum of its LoadItems' Moment. *[sum: FlightPlan.PayloadMoment = sum of LoadItemList.Moment]*
67. A FlightPlan's RampWeight is the Aircraft's EmptyWeight + PayloadWeight + FuelOnBoard x 6, rounded to 0.1. *[formula: FlightPlan.RampWeight]*
68. A FlightPlan's TakeoffWeight is RampWeight - the Aircraft's TaxiFuel x 6, rounded to 0.1. *[formula: FlightPlan.TakeoffWeight]*
69. A FlightPlan's LandingWeight is TakeoffWeight - (TripFuel + the Aircraft's ClimbFuel) x 6, rounded to 0.1. *[formula: FlightPlan.LandingWeight]*
70. A FlightPlan's CG is (the Aircraft's EmptyMoment + PayloadMoment + (FuelOnBoard - the Aircraft's TaxiFuel) x 6 x the Aircraft's FuelArm) / TakeoffWeight, rounded to 0.01; empty when TakeoffWeight is 0. *[formula: FlightPlan.CG]*
71. A FlightPlan's ForwardLimit is the Aircraft's FwdLimitLight at or below FwdBreakWeight, rising in a straight line to FwdLimitHeavy at MaxTakeoff, read at the TakeoffWeight and rounded to 0.01. *[formula: FlightPlan.ForwardLimit]*

## The plan

72. A FlightPlan's CruiseKnots is copied from its Aircraft's CruiseKnots. *[copy: FlightPlan.CruiseKnots from Aircraft.CruiseKnots]*
73. A FlightPlan's FuelBurn is copied from its Aircraft's FuelBurn. *[copy: FlightPlan.FuelBurn from Aircraft.FuelBurn]*
74. A FlightPlan's MaxCrosswind is copied from its Aircraft's MaxCrosswind. *[copy: FlightPlan.MaxCrosswind from Aircraft.MaxCrosswind]*
75. A FlightPlan's LandingDistance is copied from its Aircraft's LandingDistance. *[copy: FlightPlan.LandingDistance from Aircraft.LandingDistance]*
76. A FlightPlan's Student is true when its Pilot's Certificate is Student (S). *[formula: FlightPlan.Student]*
77. A FlightPlan's LegCount counts its Legs. *[count: FlightPlan.LegCount = count of LegList]*
78. A FlightPlan's Distance is the sum of its Legs' Distance. *[sum: FlightPlan.Distance = sum of LegList.Distance]*
79. A FlightPlan's Minutes is the sum of its Legs' Minutes. *[sum: FlightPlan.Minutes = sum of LegList.Minutes]*
80. A FlightPlan's TripFuel is the sum of its Legs' Fuel. *[sum: FlightPlan.TripFuel = sum of LegList.Fuel]*
81. A FlightPlan's LegProblems counts its Legs that have a Problem. *[count: FlightPlan.LegProblems = count of LegList where Problem is not empty]*
82. A FlightPlan's ClassBLegs counts its Legs whose ToAirspace is Class B (B). *[count: FlightPlan.ClassBLegs = count of LegList where ToAirspace = B]*
83. A FlightPlan's XcEndorsements counts its cross-country (X) Endorsements. *[count: FlightPlan.XcEndorsements = count of EndorsementList where Kind = X]*
84. A FlightPlan's ReserveFuel is FuelBurn x 45 minutes at Night, else 30 minutes, over 60, rounded to 0.1. *[formula: FlightPlan.ReserveFuel]*
85. A FlightPlan's FuelRequired is the Aircraft's TaxiFuel + the Aircraft's ClimbFuel + TripFuel + ReserveFuel, rounded to 0.1. *[formula: FlightPlan.FuelRequired]*
86. A FlightPlan's FuelMargin is FuelOnBoard - FuelRequired, rounded to 0.1. *[formula: FlightPlan.FuelMargin]*
87. A FlightPlan's Endurance is FuelOnBoard / FuelBurn x 60, rounded to a whole minute; 0 when FuelBurn is 0. *[formula: FlightPlan.Endurance]*
88. A FlightPlan's FuelOnBoard may not be more than its Aircraft's UsableFuel. *[constraint on FlightPlan: FuelOnBoard <= Aircraft.UsableFuel]*
89. A FlightPlan's TakeoffDistance is the Aircraft's TakeoffDistance x (1 + 0.10 x the Weather's DensityAltitude / 1000, no less than 1) x TakeoffWeight / the Aircraft's MaxTakeoff, rounded to a whole foot. *[formula: FlightPlan.TakeoffDistance]* (`FlightDistanceFactor` from the sample's Rules.incl.)
90. A FlightPlan's Crosswind is the crosswind component on its departure Runway from its Weather's WindDirection and the stronger of WindSpeed and Gust, in whole knots; empty without a Runway or Weather. *[formula: FlightPlan.Crosswind]* (`FlightCrosswind` from the sample's Rules.incl.)
91. A FlightPlan's Weather, with a Runway chosen, must be for the Runway's Airport. *[constraint on FlightPlan: RunwayId is empty or WeatherId is empty or Runway.AirportId = Weather.AirportId]*
92. A FlightPlan's ETA is ActualDeparture, or DepartureTime when there is none, plus Minutes, as HH:MM around the clock. *[formula: FlightPlan.ETA]* (`FlightClockPlus` from the sample's Rules.incl.)
93. A FlightPlan's SearchAt is ETA plus 30 minutes, as HH:MM. *[formula: FlightPlan.SearchAt]* (`FlightClockPlus`.)

## Go / no-go

94. A FlightPlan's NoGoReason is the first of these that applies on the DepartureDate, else empty: no Legs (LegCount 0); no one on board (PersonsOnBoard under 1); the Pilot's MedicalExpires before the DepartureDate, unless BasicMedUntil is on or after it with no more than 6 PersonsOnBoard and the Aircraft's MaxTakeoff no more than 6000; for a Student, passengers (PersonsOnBoard over 1), no SoloEndorsements, Distance over 25 with no XcEndorsements, or ClassBLegs with no ClassBEndorsements; for anyone else, ReviewDue before the DepartureDate; with passengers, Landings90 under 3, and at Night NightLandings90 under 3; the Aircraft's AnnualDue, TransponderDue, EltDue or EltBatteryExpires before the DepartureDate; a ForHire Aircraft whose HoursSince100 + Minutes / 60 passes 100; TakeoffWeight over MaxTakeoff; CG below ForwardLimit or above the Aircraft's AftLimit; no Runway or Weather; TakeoffDistance x 1.5 longer than the Runway's Length; Crosswind above MaxCrosswind; the Weather below the VFR minimums for the Runway's Airspace; LegProblems over 0; FuelMargin below 0. *[formula: FlightPlan.NoGoReason]* (`FlightMinimumsOK` from the sample's Rules.incl; dates compare with `StudioOnOrAfter`.)
95. A FlightPlan's GoNoGo is GO when NoGoReason is empty, else NO-GO. *[formula: FlightPlan.GoNoGo]*
96. A FlightPlan can be Filed (F) only when GoNoGo is GO. *[constraint on FlightPlan: Status <> F or GoNoGo = GO]*
97. A FlightPlan's Status goes Draft (D), Filed (F), Active (A), Closed (C) in order: a new plan starts as Draft; a Draft can stay or be Filed; a Filed plan can go back to Draft or become Active; an Active plan can be Closed; a Closed plan stays Closed. *[constraint on FlightPlan: Status follows D -> F -> A -> C, compared with the old Status]* (The old value of Status is needed: this one may need a rowEvent or a hand-written check if the translator can't read the old row.)
98. An Active (A) or Closed (C) FlightPlan must have its ActualDeparture. *[constraint on FlightPlan: Status not in (A, C) or ActualDeparture is not empty]*

## The plan's track and deleting

99. A FlightPlan's ReportCount counts its PositionReports. *[count: FlightPlan.ReportCount = count of PositionReportList]*
100. A PositionReport's Latitude must be between -90 and 90 and its Longitude between -180 and 180. *[constraint on PositionReport: -90 <= Latitude <= 90 and -180 <= Longitude <= 180]*
101. A FlightPlan that has PositionReports (a flown flight's track) can't be deleted. *[deleteAction: FlightPlan.PositionReportList prevent]*
102. Deleting a FlightPlan deletes its Legs. *[deleteAction: FlightPlan.LegList cascade]*
103. Deleting a FlightPlan deletes its LoadItems. *[deleteAction: FlightPlan.LoadItemList cascade]*
104. Deleting a FlightPlan deletes its Endorsements (a cross-country endorsement is for that flight). *[deleteAction: FlightPlan.EndorsementList cascade]*

Total: 104 sentences, one per rule in `flight_rules.py` (104 rules).
