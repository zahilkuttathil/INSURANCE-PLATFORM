"""ISO 20022 payment message adapter subset."""
from __future__ import annotations

from xml.etree import ElementTree as ET


class ISO20022PaymentAdapter:
    def write(self, payment: dict) -> str:
        root = ET.Element("Document")
        cstmr = ET.SubElement(root, "CstmrCdtTrfInitn")
        ET.SubElement(cstmr, "MsgId").text = payment.get("payment_id", "PMT-UNKNOWN")
        tx = ET.SubElement(cstmr, "CdtTrfTxInf")
        ET.SubElement(tx, "EndToEndId").text = payment.get("claim_id", "UNKNOWN")
        amt = ET.SubElement(tx, "InstdAmt", Ccy=payment.get("currency", "USD"))
        amt.text = str(payment.get("amount", "0.00"))
        ET.SubElement(tx, "CdtrNm").text = payment.get("payee", "claimant")
        return ET.tostring(root, encoding="unicode")

    def read(self, xml: str) -> dict:
        root = ET.fromstring(xml)
        amt = root.find(".//InstdAmt")
        return {
            "payment_id": (root.findtext(".//MsgId") or ""),
            "claim_id": (root.findtext(".//EndToEndId") or ""),
            "amount": amt.text if amt is not None else "0.00",
            "currency": amt.attrib.get("Ccy", "USD") if amt is not None else "USD",
            "payee": root.findtext(".//CdtrNm") or "",
        }
