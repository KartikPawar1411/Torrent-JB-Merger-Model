# Precedent transactions

**Question:** the model implies Torrent paid 25.2x FY25 EV/EBITDA for JB Chemicals (EV ₹25,989 cr over EBITDA ₹1,032 cr). Is that a full price?

**Answer:** yes, on the evidence available, but the evidence is thin. 25.2x is above three of the four Indian branded-formulation deals for which EV/EBITDA can be verified from filings, and 70% above their median of 14.8x. Only Mankind's purchase of Bharat Serums (27.9x on adjusted EBITDA) was dearer. Four data points do not make a distribution, so read the quartiles as a description of four deals, not as a market range.

INR crore throughout. Data: `data/precedent_transactions.csv`. Code: `precedents.py`. Workbook: `Precedents` sheet.

## Result

| | n | Low | 25th | Median | 75th | High | Torrent / JB | Position |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| EV / EBITDA | 4 | 11.2x | 13.6x | 14.8x | 18.5x | 27.9x | 25.2x | Between 75th and high; above 3 of 4 |
| EV / Sales | 6 | 2.9x | 3.1x | 3.5x | 6.9x | 8.4x | 6.6x | Between median and 75th; above 4 of 6 |

Quartiles use linear interpolation, the same method as Excel's `QUARTILE`.

At the precedent multiples, JB's FY25 EBITDA implies an enterprise value of ₹11,570 cr (low), ₹15,319 cr (median) and ₹28,765 cr (high), against ₹25,989 cr in the model.

## Selection criteria

1. Target is an Indian pharma business that sells branded formulations in India.
2. Control or significant-stake deal: a majority stake, 100% of a company, or the outright purchase of a business.
3. Announced in roughly the last ten years (2016 onwards).
4. Deal value and target financials are disclosed in a primary source: an exchange filing, a company press release, an offer document or an annual report.
5. I read the primary document myself. A figure seen only in a press report or a search summary is not entered.

## Deals included

| Announced | Acquirer / target | Stake | EV | Revenue | EBITDA | EV/EBITDA | EV/Sales |
|---|---|---:|---:|---:|---:|---:|---:|
| 12 Feb 2020 | Dr. Reddy's / Wockhardt domestic brands and Baddi plant | Business | 1,850 | 594 (FY19) | n.d. | | 3.1x |
| 2 Jul 2020 | KKR / J.B. Chemicals | 54% | 5,425 | 1,775 (FY20) | 378 | 14.4x | 3.1x |
| 4 May 2022 | Eris / Oaknet Healthcare | 100% | blank | blank | blank | | |
| 27 Sep 2022 | Torrent / Curatio Healthcare | 100% | 1,885 | 224 (FY22) | n.d. | | 8.4x |
| 25 Jul 2024 | Mankind / Bharat Serums and Vaccines | 100% | 13,630 | 1,723 (FY24) | 489 adj. | 27.9x | 7.9x |
| 1 Jan 2026 | Aurobindo / Khandelwal non-oncology business | Business | 325 | 114 (FY25) | 29 | 11.2x | 2.9x |
| 19 Feb 2026 | ChrysCapital-led group / Novartis India | 70.68% | 1,398 | 356 (FY25) | 91 | 15.3x | 3.9x |

n.d. = not disclosed. Seven deals are in the file. Six have EV/Sales and four have EV/EBITDA. Where only revenue is disclosed, only EV/Sales is computed and the `notes` column says so.

### Sources

| Deal | Document | Date | Used for |
|---|---|---|---|
| Wockhardt | [Wockhardt board outcome, Reg. 30](https://wockhardt.com/wp-content/uploads/2022/10/outcome-12-02-20.pdf) | 12 Feb 2020 | Consideration, FY19 and 9M FY20 revenue |
| Wockhardt | [Dr. Reddy's completion release](https://nsearchives.nseindia.com/corporate/DRREDDY_10062020135545_PR10062020.pdf) | 10 Jun 2020 | Amended payment terms |
| J.B. Chemicals | [Public announcement of open offer](https://nsearchives.nseindia.com/corporate/JBCHEPHARM_02072020231405_NSEPA.pdf) | 2 Jul 2020 | 41,732,332 shares (54%) at ₹745; consideration ₹3,109.06 cr |
| J.B. Chemicals | [Letter of offer](https://www.sebi.gov.in/sebi_data/commondocs/sep-2020/LOF%20JB_p.pdf) | Sep 2020 | 77,282,097 shares outstanding |
| J.B. Chemicals | [Q4 FY20 investor presentation](https://www.bseindia.com/xml-data/corpfiling/AttachHis/0ca02a42-8066-4925-9771-fef9a0cc9c07.pdf) | 25 Jun 2020 | FY20 revenue, EBITDA, balance sheet |
| Oaknet | [Eris Reg. 30 intimation](https://www.bseindia.com/xml-data/corpfiling/AttachHis/15ede0c7-f25f-4eab-91a7-2dc8fa83c046.pdf) | 4 May 2022 | ₹650 cr for 100%; turnover history to FY21 |
| Curatio | [Torrent press release](https://www.torrentpharma.com/pdf/investors/Press_Release_Torrent_Pharma_27_09_22.pdf) | 27 Sep 2022 | Consideration, cash, stated EV, FY22 revenue |
| Bharat Serums | [Mankind investor presentation](https://www.bseindia.com/xml-data/corpfiling/AttachHis/87dce799-cad1-4805-8128-4d819376836c.pdf) | 2 Sep 2024 | Stated EV, FY24 revenue, adjusted EBITDA |
| Khandelwal | [Aurobindo Reg. 30 intimation](https://www.bseindia.com/xml-data/corpfiling/AttachHis/0e96b535-a0c4-410c-8a2b-8109d142582e.pdf) | 1 Jan 2026 | Consideration, FY25 turnover and EBITDA |
| Novartis India | [Draft letter of offer](https://www.novartis.com/in-en/sites/novartis_in/files/Signed-%20DLOF%20-%20March%2006%2C%202026.pdf) | 6 Mar 2026 | SPA terms, share count, FY25 financials |

## How EV was derived

**100% share purchases.** EV = consideration plus net debt. Where the acquirer states the EV (Curatio, Bharat Serums), the stated figure is used.

**Slump sales** (Wockhardt, Khandelwal). The buyer takes a business, not a company, so no debt or cash transfers with it. EV is taken as the headline consideration. Both are subject to working-capital adjustments that are not disclosed.

**Partial stakes.** The price paid for the stake is grossed up to 100% of the equity, then net debt is added.

- *J.B. Chemicals, 54%.* One price. Equity value = ₹745 × 77,282,097 shares = ₹5,757.5 cr, which equals the ₹3,109.06 cr consideration ÷ 54%. Net cash at 31 March 2020 was ₹332.7 cr: borrowings 32.0, less cash 29.0, bank balances 1.9 and current investments 333.8. EV = ₹5,424.8 cr. Non-current investments of ₹69.5 cr were not deducted; deducting them would lower the multiple from 14.4x to 14.2x.
- *Novartis India, 70.68%.* Two prices: 13,938,382 shares at ₹860.64 and 3,512,298 at ₹701.25, total ₹1,445.89 cr. Equity value uses the blended price the seller received (₹828.56) × 24,690,797 shares = ₹2,045.8 cr. Net cash at 31 March 2025 was ₹648.0 cr (cash 52.07 and other bank balances 595.96; no borrowings). EV = ₹1,397.7 cr. Using the ₹860.64 open-offer price for all shares instead would give EV of ₹1,477 cr and 16.2x.

No control premium is added or removed. The gross-up assumes minority shares are worth the price paid for the control block.

**EBITDA.** Excludes other income in every case. J.B. Chemicals and Khandelwal are as stated by the company. Novartis India is computed from the disclosed income statement: revenue 356.27 less purchases 199.07, inventory change 3.75, employee cost 18.72 and other expenses 43.48 = 91.25. Bharat Serums is Mankind's adjusted figure.

**Period.** The last full financial year disclosed at announcement, not a true last-twelve-months figure. This matches the model, which uses FY25A for a June 2025 deal.

## Deals excluded, and why

| Deal | Reason |
|---|---|
| Sun Pharma / Ranbaxy (Apr 2014) | Outside the ten-year window. Ranbaxy was a global generics company, not an India branded business. The release gives value only in US dollars (equity about US$3.2 bn, transaction US$4 bn) and a 2.2x revenue multiple; no EBITDA for Ranbaxy alone. |
| Eris / Swiss Parenterals (Feb 2024) | Target is an export-only injectables maker. Not an India branded business. |
| Ipca / Unichem Laboratories (2023) | After selling its India brands to Torrent in 2017, Unichem is an export generics and API business. |
| Anupam Rasayan / Bliss GVS (2026) | Export-led target; acquirer is a chemicals company. |

### Fit the criteria but not verified: needs manual entry

These would lift the set past ten. I found the figures only in press reports, so they are not in the CSV.

| Deal | Reported in the press (unverified) | Collect from |
|---|---|---|
| Torrent / Unichem India and Nepal business (3 Nov 2017) | ₹3,600 cr; FY17 revenue ₹842 cr or ₹856 cr (reports conflict) | Torrent press release of 3 Nov 2017 and Unichem's Reg. 30 filing and postal ballot notice on BSE (scrip 506690) for the undertaking's turnover; Unichem FY18 annual report, discontinued operations note, for any profit figure |
| Mankind / Panacea Biotec domestic brands (28 Feb 2022) | ₹1,872 cr; FY21 turnover ₹219.85 cr | Panacea Biotec Reg. 30 filing of 1 Mar 2022 on BSE (scrip 531349). Check what the ₹1,872 cr covers: it includes royalty and an advance against a supply agreement |
| J.B. Chemicals / Sanzyme brands (26 Jan 2022) | ₹628 cr; FY21 revenue ₹88 cr | J.B. Chemicals press release and Reg. 30 filing on BSE (scrip 506943) |
| Eris / Biocon Biologics India branded business (14 Mar 2024) | ₹1,242 cr; revenue "₹360+ cr" | Eris investor presentation of 14 Mar 2024 on BSE (scrip 540596). The revenue figure is approximate as disclosed |
| Eris / Oaknet (in the CSV, multiples blank) | FY22 revenue about ₹195 cr; EBITDA margin about 10% | Eris Q4 FY22 investor presentation for FY22 revenue and EBITDA; Oaknet's FY22 balance sheet (MCA filing) for net debt |

## Limitations

1. **Four EV/EBITDA observations.** Private Indian targets rarely disclose EBITDA. One more deal would move every quartile.
2. **The four are not alike.** Bharat Serums is a specialty biologics platform with 46% of sales abroad. Khandelwal is a ₹325 cr brand portfolio. Novartis India sells its former parent's brands and holds cash worth 32% of its equity value. KKR's JB deal is the same asset five years earlier, when 47% of its revenue was domestic and 53% exports.
3. **EBITDA definitions differ.** Bharat Serums is adjusted (28.4% margin against 23% reported). On the reported margin the multiple would be about 34x; that is my arithmetic on a disclosed percentage, not a disclosed EBITDA, so it is not in the data.
4. **Trailing against stale.** Novartis India's FY25 figures were eleven months old at announcement. Wockhardt's revenue was falling: 9M FY20 was ₹377 cr against ₹594 cr for FY19, so 3.1x understates what Dr. Reddy's paid for the run-rate. Wockhardt's own release calls it about 3.8x annualised revenue.
5. **Net debt dates.** Balance sheets are at the last year-end, not at signing.
6. **Headline, not final, prices.** Dr. Reddy's paid ₹1,483 cr at closing with ₹367 cr deferred or contingent. Novartis India's SPA prices adjust for net cash and working capital.
7. **Access.** BSE and NSE documents were retrieved directly from the exchange archives. BSE's announcement index could not be searched, which is why the Unichem, Panacea and Sanzyme filings were not located.
8. **Not a valuation.** Precedents show what others paid. They do not show what JB is worth to Torrent, which depends on synergies and the cost of Torrent's paper.

## Five questions an interviewer would ask

**1. You say 25.2x is full. Full against what?**
Against four verified deals with a median of 14.8x and a range of 11.2x to 27.9x. Torrent paid more than KKR did for the same company in 2020 (14.4x), more than the ChrysCapital group paid for Novartis India (15.3x) and more than Aurobindo paid for Khandelwal (11.2x). Only Mankind paid more, 27.9x for Bharat Serums. On EV/Sales, where there are six deals, 6.6x is above the 3.5x median but below Curatio (8.4x) and Bharat Serums (7.9x).

**2. With four data points, why should I believe the quartiles?**
You should not lean on them. The 25th and 75th percentiles are interpolated between two deals each. The claim the data supports is ordinal: three of four cheaper, one dearer. I show EV/Sales alongside because it has six points and tells the same story less strongly, and I list four more deals that would enlarge the set once their filings are read.

**3. Which precedent is most comparable, and what does it say?**
Mankind / Bharat Serums: the only other large, 100%, strategic purchase of a scaled Indian branded business from a private equity seller. It is the one deal above Torrent's multiple. Mankind also quoted 22x to 23x on FY25E EBITDA; the model's own forward multiple for JB is 22.1x on FY26E. On a like-for-like forward basis the two deals are priced almost the same. So the fair statement is that Torrent paid the going rate for a scarce platform asset, and that rate is well above what smaller or less clean assets fetch.

**4. JB traded hands at 14.4x in 2020 and 25.2x in 2025. What changed?**
EV rose 4.8x, from ₹5,425 cr to ₹25,989 cr. EBITDA rose 2.7x, from ₹378 cr to ₹1,032 cr, and the multiple rose 1.75x, from 14.4x to 25.2x. So earnings growth explains the larger part and re-rating the rest. In FY20 only 47% of JB's revenue was domestic. The precedents cannot say how much of the re-rating is a better business and how much is a dearer market. The 2025 deal was also struck at a discount to JB's market price, so 25.2x does not contain a conventional control premium.

**5. How did you get an enterprise value for a deal where only 54% or 71% was bought?**
I grossed the price per share up to all shares outstanding and added net debt from the last balance sheet. For JB that is ₹745 × 7.73 cr shares less ₹333 cr net cash. For Novartis India there were two prices, so I used the blended price the seller actually received rather than the higher open-offer price; the choice moves the multiple from 15.3x to 16.2x. The weakness is that a control block and a minority share are not worth the same, so grossing up overstates equity value if the buyer paid a control premium. In both deals the open offer to minorities was at or above the price paid for the block (₹745 for JB; ₹860.64 against a blended ₹828.56 for Novartis India), so no control premium over the minority price is evident.

## Rebuild and test

```powershell
python precedents.py
python -m unittest discover -s tests -v
python build.py
powershell -ExecutionPolicy Bypass -File finalize.ps1
python verify.py
```

To add a deal, append a row to the CSV with EV, revenue and EBITDA from a primary source, leave unknown cells blank, and rebuild. The tests fail if a stored multiple does not equal EV over the metric, if EV does not equal equity plus net debt, or if a row lacks a source URL.
