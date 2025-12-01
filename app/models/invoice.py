from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date

class InvoiceItem(BaseModel):
    sno: Optional[int] = Field(None, description="Serial number")
    hsn_sac: Optional[str] = Field(None, description="HSN/SAC code")
    particulars: Optional[str] = Field(None, description="Item description")
    part_type: Optional[str] = Field(None, description="Part type")
    quantity: Optional[float] = Field(None, description="Quantity")
    rate: Optional[float] = Field(None, description="Rate per unit")
    part_dep_perc: Optional[float] = Field(None, description="Part Depreciation percentage")
    part_gst_perc: Optional[float] = Field(None, description="Part GST/TAX percentage")
    salvage: Optional[float] = Field(None, description="Salvage")
    labour_opening: Optional[float] = Field(None, description="labour opening")
    labour_painting: Optional[float] = Field(None, description="labour painting")
    labour_repairing: Optional[float] = Field(None, description="labour repairing")
    paint_dep_perc: Optional[float] = Field(None, description="paint depreciation percentage")
    labour_gst_perc: Optional[float] = Field(None, description="paint depreciation percentage")
    total_final_amt: Optional[float] = Field(
        None, description="Total amount including taxes"
    )
    
    @field_validator("hsn_sac", mode="before")
    def check_data(cls, value):
        if not isinstance(value, str):
            value = str(value)
        return value

class ComprehensiveInvoiceModel(BaseModel):
    invoice_no: Optional[str] = Field(None, description="Invoice number")
    invoice_date: Optional[date] = Field(None, description="Invoice date")
    parts: Optional[List[InvoiceItem]] = Field([], description="List of parts")
    final_labour_invoice_amount: Optional[float] = Field(
        None, description="Final labour invoice amount"
    )
    final_paint_invoice_amount: Optional[float] = Field(
        None, description="Final paint invoice amount"
    )
    final_parts_invoice_amount: Optional[float] = Field(
        None, description="Final parts invoice amount"
    )
    grand_total: Optional[float] = Field(None, description="Grand total amount")
    
    class Config:
        populate_by_name = True
        
    @field_validator("invoice_no", mode="before")
    def check_data(cls, value):
        if not isinstance(value, str):
            value = str(value)
        return value
