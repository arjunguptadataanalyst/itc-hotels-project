"""Audit the synthetic hotel data and redraw the booking-channel comparison.

Run `python analysis.py` from any directory. The original project exercises and
Matplotlib charts remain in script/ and visuals/.
"""

from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CHANNELS = ("Website", "MakeMyTrip")
GREEN, LIME, BLUE, INK, MUTED = "#101e19", "#c6fa76", "#82dcff", "#f4f8ef", "#b5c9bc"


def load_bookings(path):
    df = pd.read_csv(path)
    for name in df.select_dtypes(include=["object", "string"]):
        df[name] = df[name].str.strip()
    for field in ("Checkin_Date", "Checkout_Date"):
        df[field] = pd.to_datetime(df[field], unit="D", origin="1899-12-30")
    print(f"Source: {len(df):,} rows, {df.shape[1]} columns, {df.isna().sum().sum():,} empty cells")
    print(f"Unique IDs: {df.Booking_ID.nunique():,}. Exact duplicate rows: {df.duplicated().sum():,}")
    # Repeated IDs with different booking details are distinct simulated observations.
    df = df.drop_duplicates().copy()
    if not (df.Checkout_Date - df.Checkin_Date).dt.days.eq(df.Nights_Stayed).all():
        raise ValueError("A stay length does not match its dates.")
    if not (df.Gross_Revenue - df.Discount).eq(df.Net_Revenue).all():
        raise ValueError("The recorded net value does not reconcile with gross less discount.")
    if not np.allclose(df.Net_Revenue + df.GST_Amount, df.Total_With_GST, rtol=0, atol=0.005):
        raise ValueError("A tax-inclusive amount does not reconcile to the nearest paisa.")
    if (df[["Guests", "Nights_Stayed", "Gross_Revenue"]] <= 0).any().any():
        raise ValueError("Check denominators before calculating unit metrics.")
    df["Revenue_Per_Night"] = df.Net_Revenue / df.Nights_Stayed
    df["Revenue_Per_Guest"] = df.Net_Revenue / df.Guests
    df["Discount_Pct"] = 100 * df.Discount / df.Gross_Revenue
    df["High_Rating"] = (df.Customer_Rating >= 4.5).astype("int8")
    return df


def compare(frame, title):
    totals = frame.groupby("Booking_Channel").Net_Revenue.agg(["size", "sum", "mean", "median"])
    print(f"\n{title} ({len(frame):,} rows)")
    print(totals.sort_values("mean", ascending=False).round(2).to_string())
    direct, ota = totals.loc[list(CHANNELS), "mean"]
    print(f"Website minus MakeMyTrip: INR {direct - ota:+,.2f} ({direct / ota - 1:+.2%})")
    return totals


def draw(summary, output):
    """Draw a paired dot plot. The horizontal axis shows the difference in INR."""
    labels = ["All booking records", "Checked-out stays"]
    diffs = [s.at["Website", "mean"] - s.at["MakeMyTrip", "mean"] for s in summary]
    limit = max(100, int(np.ceil(max(map(abs, diffs)) / 100) * 100))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-labelledby="title desc">',
        '<title id="title">Hotel channel comparison by booking status</title>',
        '<desc id="desc">Average recorded net value per row, website minus MakeMyTrip. '
        + ' '.join(f'{label}: {value:+.2f} INR.' for label, value in zip(labels, diffs)) + '</desc>',
        f'<rect width="1200" height="675" fill="{GREEN}"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, label, size=26, colour=INK, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{colour}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(label)}</text>')

    def line(x1, y1, x2, y2, colour="#345047", thickness=2):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                   f'stroke="{colour}" stroke-width="{thickness}"/>')

    text(58, 56, "ITC HOTELS    /    PYTHON", 23, LIME, 700)
    text(1142, 56, "SYNTHETIC DATA", 22, MUTED, 700, "end")
    text(56, 129, "Which booking channel leads?", 55, INK, 700)
    text(58, 181, "Mean net value per record in INR, website minus MakeMyTrip", 30, MUTED)
    line(58, 218, 1142, 218)
    text(348, 273, "MakeMyTrip leads", 25, BLUE, 700)
    text(1004, 273, "Website leads", 25, LIME, 700, "end")
    for x, sign in [(348, "−"), (676, ""), (1004, "+")]:
        line(x, 303, x, 508, MUTED if x == 676 else "#345047", 2)
        text(x, 543, f"{sign}{limit}" if sign else "0", 24, MUTED, 400, "middle")
    for label, table, diff, y in zip(labels, summary, diffs, (351, 463)):
        colour = LIME if diff > 0 else BLUE
        text(58, y - 4, label, 26, INK, 700)
        text(58, y + 31, f'{table["size"].sum():,} rows', 24, MUTED)
        line(348, y, 1004, y)
        x = round(676 + 328 * diff / limit, 1)
        line(676, y, x, y, colour, 10)
        svg.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{colour}"/>')
        text(1142, y + 9, f"{diff:+,.2f}".replace("-", "−"), 29, colour, 700, "end")
    line(58, 578, 1142, 578)
    text(58, 633, "The leader changes when the comparison is limited to completed stays.", 29, INK, 700)
    svg.append("</g></svg>")
    output.write_text("\n".join(svg), encoding="utf-8")


if __name__ == "__main__":
    df = load_bookings(HERE / "ITC_Hotels.zip")
    print(f"\n{df.Hotel_Name.nunique()} hotels in {df.City.nunique()} cities.")
    print(df.Occupancy_Status.value_counts().to_string())
    print("\nNet booking value by check-in month (INR)")
    print(df.groupby(df.Checkin_Date.dt.to_period("M")).Net_Revenue.sum().to_string())
    print(f"\nDiscount and rating correlation: {df.Discount.corr(df.Customer_Rating):.5f}")
    full = compare(df, "All statuses")
    complete = compare(df.loc[df.Occupancy_Status.eq("Checked-Out")], "Checked-out stays")
    draw([full, complete], HERE / "preview.svg")
