from pydantic import BaseModel, Field, field_validator
from typing import Optional

class ShipmentData(BaseModel):
    id: str
    product_line: Optional[str] = Field(None, description="pl_sea_import_lcl or pl_sea_export_lcl")
    origin_port_code: Optional[str] = Field(None,description="5-letter UN/LOCODE")
    origin_port_name: Optional[str] = None
    destination_port_code: Optional[str] = Field(None,description="5-letter UN/LOCODE")
    destination_port_name: Optional[str] = None
    incoterm: str = Field("FOB",description="Normalized uppercase incoterm (FOB, CIF, etc.)")
    cargo_weight_kg: Optional[float] = Field(None,description="Weight in kilograms, rounded to 2 decimals")
    cargo_cbm: Optional[float] = Field(None,description="Volume in cubic meters, rounded to 2 decimals")
    is_dangerous: bool = Field(False,description="True if dangerous goods, false otherwise")
    
    @field_validator('cargo_weight_kg', 'cargo_cbm')
    @classmethod
    def round_to_two_decimals(cls, v):
# Round numeric fields to 2 decimal places
        if v is not None:
            return round(float(v), 2)
        return v
    
    @field_validator('incoterm')
    @classmethod
    def normalize_incoterm(cls, v):
# Ensure incoterm is uppercase
        if v:
            return v.upper()
        return "FOB"