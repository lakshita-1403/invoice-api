import re
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


app = FastAPI()


# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class InvoiceRequest(BaseModel):
    invoice_text: str



def parse_date(text):
    if not text:
        return None

    patterns = [
        r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",
        r"(\d{4}-\d{2}-\d{2})"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            date_value = match.group(1)

            try:
                if "-" in date_value:
                    return date_value

                return datetime.strptime(
                    date_value,
                    "%d %B %Y"
                ).strftime("%Y-%m-%d")

            except:
                pass

    return None



def extract_invoice_no(text):

    match = re.search(
        r"(?:Invoice\s*(?:No|Number)?|INV)\s*[:#-]?\s*([A-Z0-9-]+)",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    return None



def extract_vendor(text):

    match = re.search(
        r"Vendor\s*:\s*(.+)",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    return None



def extract_money(pattern, text):

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:
        value = match.group(1)

        value = value.replace(",", "")

        return float(value)

    return None



@app.post("/extract")
def extract_invoice(data: InvoiceRequest):

    text = data.invoice_text


    result = {

        "invoice_no":
            extract_invoice_no(text),

        "date":
            parse_date(text),

        "vendor":
            extract_vendor(text),

        "amount":
            extract_money(
                r"(?:Subtotal|Amount)\s*[:\-]?\s*(?:Rs\.?|₹)?\s*([\d,]+\.\d+)",
                text
            ),

        "tax":
            extract_money(
                r"(?:GST|Tax|CGST|SGST).*?(?:Rs\.?|₹)\s*([\d,]+\.\d+)",
                text
            ),

        "currency":
            "INR"
            if re.search(
                r"(Rs\.?|₹|INR)",
                text,
                re.IGNORECASE
            )
            else None
    }


    return result