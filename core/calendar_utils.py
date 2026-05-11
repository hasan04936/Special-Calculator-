from datetime import datetime
from hijri_converter import Gregorian


def get_current_dates():
    """Returns formatted Hijri and Gregorian dates for the UI header."""
    now = datetime.now()

    # Format Gregorian: "MAY 11"
    greg_str = now.strftime("%b %d").upper()

    # Convert to Hijri and format: "23\nDHUL QADAH"
    hijri = Gregorian(now.year, now.month, now.day).to_hijri()
    hijri_str = f"{hijri.day}\n{hijri.month_name().upper()}"

    return hijri_str, greg_str