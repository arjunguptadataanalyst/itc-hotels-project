# ITC Hotels booking analysis in Python

**Arjun Gupta · [Arjun Analyst](https://arjunguptadataanalyst.github.io/)** · [Read the case study](https://arjunguptadataanalyst.github.io/itc-hotels-python.html) · [About the dataset](https://arjunguptadataanalyst.github.io/hotel-booking-dataset.html) · [Run it in a Kaggle notebook](https://www.kaggle.com/code/arjunguptadatanalyst/hotel-booking-analysis-in-python-300k-rows)

Would a hotel earn more by moving bookings to its own website? I compared six booking channels in **300,000 synthetic records**. The website had the highest average recorded value across all bookings. Once I restricted the comparison to checked-out stays, MakeMyTrip took the lead.

![Average recorded value per row was INR 96.26 higher on the website for all records and INR 284.43 higher on MakeMyTrip for completed stays.](preview.svg)

## Why the result changes

Each row has a value in `Net_Revenue`, including **29,698 cancellations** and **14,927 no-shows**. In this dataset the field equals gross booking value less discount. The records do not establish that a guest paid the amount. I compared the full sample with a narrower group using `Occupancy_Status == "Checked-Out"`.

| Sample | Website rows | Website mean | MakeMyTrip rows | MakeMyTrip mean | Website minus MakeMyTrip |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 300,000 rows | 49,960 | ₹49,908.15 | 50,159 | ₹49,811.89 | +₹96.26 |
| 105,215 checked-out stays | 17,505 | ₹49,768.47 | 17,632 | ₹50,052.90 | −₹284.43 |

The sample sizes in the first column include all six channels. Each mean uses only the indicated channel and sample. The website's lead across all statuses amounts to **0.19%** of the MakeMyTrip mean. In a real channel decision, I would first compare acquisition costs, commissions and refunds for similar rooms and stay lengths. These data alone cannot establish a profit advantage.

## Reproduce the comparison

Use Python 3.12 in a fresh environment. From the repository root, run the commands below. The script reads the compressed CSV directly.

```sh
python -m pip install -r requirements.txt
python analysis.py
```

[analysis.py](analysis.py) prints the checks, monthly totals in calendar order and both channel tables. It also regenerates [the comparison chart](preview.svg). The tested versions are listed in [requirements.txt](requirements.txt).

## What I checked

- The [zipped CSV](ITC_Hotels.zip) contains 28 columns, 15 hotels and 10 Indian cities. Check-ins run from 1 April 2021 to 31 March 2022.
- There are no missing cells or fully duplicated rows. The 300,000 records have 295,087 distinct booking IDs. I kept rows with different booking details because dropping repeated IDs would discard observations.
- I converted Excel date serials to dates and verified that check-out minus check-in matched nights stayed. Gross less discount reconciled to net, and net plus GST reconciled to the tax-inclusive total.
- I calculated value per guest, value per night, discount percentage and a flag for ratings of 4.5 or higher. The Pearson correlation between discount amount and rating was 0.00192, giving little evidence of a linear relationship in this sample.

## Original project

The [project brief](analytics-questions/Project%20Questions.pdf) covers 55 exercises across data cleaning, feature engineering, business questions, NumPy, pandas and visualisation. The [Python exercise script](script/ITC_Hotels_Project.py) now loads the same archive and orders the months by check-in date. The [original seven Matplotlib figures](visuals/) remain available for comparison. Some older figures sort month names alphabetically.

To regenerate the figures, install Matplotlib alongside NumPy and pandas, then run `python script/ITC_Hotels_Project.py` from the repository root. The script writes seven PNG files into the working directory. I tested the full exercise with Python 3.15, pandas 3.1.1, NumPy 2.5.4 and Matplotlib 3.11.2.

<img src="visuals/V5_vertical_dashboard.png" alt="Original Matplotlib dashboard with net booking value by hotel category, booking count by channel and a distribution of booking values" width="600">

This is an independent portfolio project using simulated data. All values describe the exercise and carry no claim about ITC Hotels' actual financial results or operations.
