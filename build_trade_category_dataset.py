"""Build the category-level Bangladesh trade dataset used in the project.

The values below are transcribed from Bangladesh Bureau of Statistics,
Foreign Trade Statistics, June 2026 release, Tables 5-11. All values are
million Taka and follow the fiscal-year month order July through June.
"""

from pathlib import Path
import csv


MONTHS = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]
SOURCE_REPORT = (
    "BBS Foreign Trade Statistics, June 2026 release, Tables 5-11"
)
SOURCE_URL = (
    "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/"
    "axvjbnqprylg/b/V2Ministry/o/office-bbs/2026/8/"
    "e3463caf-4c49-4455-b15b-f7b3d1301e60.pdf"
)

# Each item is: flow, product category, table number, FY2024-25 values,
# FY2025-26 values. Values are million BDT (million Taka).
SERIES = [
    ("Export", "Readymade garments (knitted)", "Table 5",
     [203882, 224449, 207364, 222949, 211124, 227027, 225614, 201635, 220331, 160624, 263996, 189704],
     [265800, 218233, 198439, 202292, 204420, 216057, 219847, 171478, 174709, 209138, 241638, 225823]),
    ("Export", "Readymade garments (not knitted)", "Table 5",
     [170989, 170341, 153630, 172634, 190552, 225219, 220608, 193829, 200366, 132918, 214752, 153905],
     [217581, 171869, 147240, 166209, 193209, 212911, 221190, 174027, 166810, 176405, 199427, 189940]),
    ("Export", "Raw hides, skins and leather", "Table 6",
     [895, 1033, 1351, 1372, 1329, 1507, 1391, 1350, 1769, 1007, 1488, 1040],
     [1126, 1288, 1419, 1256, 1122, 1471, 1210, 1515, 1701, 1355, 1695, 1468]),
    ("Export", "Shrimps and prawn", "Table 7",
     [2592, 3039, 3470, 4612, 3998, 3792, 3044, 2473, 1954, 2382, 3142, 3038],
     [4011, 3665, 4040, 4129, 4263, 3565, 3440, 2214, 1974, 2002, 2319, 2652]),
    ("Import", "Machinery and parts", "Table 8",
     [65702, 52367, 50560, 50235, 47479, 56922, 68453, 48684, 49306, 53172, 53580, 43953],
     [82993, 60805, 56881, 45075, 49150, 53456, 56744, 50536, 64591, 67241, 51205, 63657]),
    ("Import", "Electrical machinery", "Table 8",
     [40644, 38909, 41889, 35504, 28966, 40594, 45086, 31414, 30660, 41844, 49665, 33782],
     [47730, 40438, 39210, 29848, 38065, 39357, 38878, 38209, 39047, 51674, 41886, 45718]),
    ("Import", "Soya bean", "Table 9",
     [15372, 10817, 9236, 12685, 10444, 16112, 30309, 16675, 50176, 17594, 17640, 10577],
     [10998, 12737, 10016, 10764, 21798, 9473, 21797, 28668, 15691, 9568, 15862, 10433]),
    ("Import", "Palm oil", "Table 9",
     [18122, 27878, 19155, 26310, 26432, 32434, 30327, 39302, 29566, 28532, 28019, 30088],
     [38117, 28212, 29372, 27575, 21201, 32617, 27648, 36226, 29246, 8582, 29402, 24751]),
    ("Import", "Rice", "Table 10",
     [66, 76, 114, 239, 2130, 7563, 12691, 12885, 25738, 14280, 3867, 6163],
     [2486, 4875, 12686, 8966, 9025, 1518, 6552, 8233, 11884, 3624, 3990, 946]),
    ("Import", "Wheat", "Table 10",
     [17094, 23825, 27738, 7916, 17229, 26013, 18981, 15231, 15365, 15890, 24246, 15244],
     [9314, 12267, 13123, 19557, 34685, 28947, 34099, 30515, 41278, 23576, 5461, 5677]),
    ("Import", "Iron and steel", "Table 11",
     [41598, 41407, 47881, 52342, 39710, 39267, 38970, 27300, 45928, 43667, 56000, 33611],
     [49948, 50531, 47367, 42791, 32822, 47880, 41011, 30012, 35061, 46429, 46550, 55590]),
    ("Import", "Plastics and articles", "Table 11",
     [34802, 33020, 37105, 39573, 32302, 35539, 37603, 32328, 38340, 41739, 37659, 30681],
     [40640, 31700, 39629, 32579, 31455, 34986, 34956, 34408, 36530, 38480, 29724, 48799]),
]


def build_rows():
    for flow, product, table, fy24, fy25 in SERIES:
        for fiscal_year, values in (("FY2024-25", fy24), ("FY2025-26", fy25)):
            if len(values) != len(MONTHS):
                raise ValueError(f"Expected 12 values for {product} {fiscal_year}")
            for month_number, (month, value) in enumerate(zip(MONTHS, values), start=1):
                yield {
                    "fiscal_year": fiscal_year,
                    "month_number": month_number,
                    "month": month,
                    "trade_flow": flow,
                    "product_category": product,
                    "value_million_bdt": value,
                    "unit": "million BDT",
                    "source_table": table,
                    "source_report": SOURCE_REPORT,
                    "source_url": SOURCE_URL,
                    "data_status": "Official BBS series; reported values",
                }


def main():
    output = Path(__file__).with_name(
        "bangladesh_trade_category_monthly_FY2024-25_FY2025-26.csv"
    )
    rows = list(build_rows())
    fieldnames = list(rows[0])
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
