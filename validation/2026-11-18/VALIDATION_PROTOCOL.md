# Extraction validation protocol (November 18, 2026)

## Purpose and scope

The check compared the collector's lowest recorded fare and associated departure and arrival times with the options displayed by the portal. It used new November queries because the May fares could no longer be checked at their original collection time. The results describe this historical check; they do not establish equivalence with the current collector or revalidate the May dataset.

## Study design

Four routes were included: BSB-GIG, PVH-BSB, BSB-FLN, and JPA-BSB. Each route was queried at 7- and 30-day advance windows in manual collection and in the first scheduler cycle, giving 16 queries.

| Execution | Run identifier | Window | Queries |
|---|---|---|---|
| Manual | `VALID-01` | 7 days | 4 |
| Manual | `VALID-02` | 30 days | 4 |
| Scheduler | `SCHED-VALID-01`, cycle 1 | 7 and 30 days | 8 |

Runs started with `Sem cookies (perfil limpo)` (Clean). A fallback attempt used Incognito when the first attempt returned no fare. The query table records 13 final Clean profiles and 3 Incognito profiles. The stored `dias_antecedencia` values are 6 and 29 because the historical calculation measured whole days from collection time to midnight on the flight date.

## Recorded procedure

1. **Collect the route/window combinations.** Associate each query with its experiment identifier, collection timestamp, profile, and browser attempt. Keep failed attempts and queries without a price in the records.
2. **Compare priced queries with saved HTML.** Identify the lowest fare among the listed flight cards and compare the collected fare and times. Where several cards share the minimum fare, retain the selected card's departure and arrival pair and record the tie.
3. **Check the portal manually.** Open the query in a regular Chrome private window and record the lowest displayed fare, its departure and arrival times, and the check timestamp. Record fare changes, portal errors, and other discrepancies in `observacoes`.
4. **Measure the delay.** The intended target was approximately 15 minutes after collection. The 12 completed manual checks took place 6 to 76 minutes later, with a median of 11 minutes; the target was not met for every check. One of the 13 priced queries could not be checked manually because the portal returned its slow/error page.
5. **Calculate separate outcomes.** Use priced and manually checked queries for fare/time agreement. Use all included attempts for the attempt success rate, and all 16 queries for the rate of obtaining a price after T1/T2. A query without a collected price is not a fare mismatch and does not enter the agreement denominator.

## Comparison criteria

- **Fare agreement:** absolute difference no greater than R$ 0.01.
- **Time agreement:** equal departure and arrival times for the selected minimum-fare option.
- **Changed fares or unavailable manual checks:** keep the query and explain the outcome in `observacoes`.
- **Original acceptance target:** at least 90% fare agreement among checked queries, with disagreements explained. The observed agreement is reported separately below rather than treated as a guarantee for other collections.

## Attempt accounting

The attempt CSV contains 24 rows. The reported analysis includes 22 attempts for the 16 queries; two attempts from an initial interrupted run (`rodada = inicial interrompida`) are outside that analysis.

Four included attempts were reconstructed from Excel and saved HTML because their rows were absent from the original attempt log. Their `origem_registro` fields identify the reconstruction, and HTTP status and duration remain blank.

Of the 22 included attempts, 13 have `status=sucesso` and 9 have `status=sem_preco` with HTTP 403. The latter are described as portal-block outcomes in `desfecho`; they must not be counted a second time as a separate set of failed attempts. The workbook summary groups them under `bloqueado`, while the source attempt sheet preserves `sem_preco`.

## Recorded results and evidence

- 13 of 16 queries returned a price.
- 12 of the 13 priced queries were checked manually; fare and time agreement was 12/12.
- The saved-HTML comparison table reports minimum-fare and time agreement for 13/13 priced queries.

The [validation summary](../README.md), query CSV, attempt CSV, summary CSV, and checking workbook contain the published results. Original HTML and screenshots are outside this distribution, so the HTML comparisons cannot be independently repeated from this package alone. The historical logging code and workbook-preparation helper are preserved in the separate source archive; they are not required to inspect these results or to run the current AirPrice application.
