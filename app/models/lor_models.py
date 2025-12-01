from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Optional, List, Union
from datetime import datetime

class RCCreate(BaseModel):
    name: Optional[str] = Field(default=None, description="Owner's Name")
    reg_num: Optional[str] = Field(default=None, description="Registration number")
    makers_name: Optional[str] = Field(default=None, description="Maker's name")
    vehicle_type: Optional[str] = Field(default=None, description="Vehicle type")
    issuing_authority: Optional[str] = Field(
        default=None, description="Issuing authority"
    )
    date_of_issue: Optional[datetime] = Field(default=None, description="Date of issue")

    @field_validator("date_of_issue", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("reg_num", mode="before")
    def check_data(cls, value):
        return str(value)


class PANCardCreate(BaseModel):
    name: Optional[str] = Field(default=None, description="Name")
    father_name: Optional[str] = Field(default=None, description="Father's name")
    date_of_birth: Optional[datetime] = Field(default=None, description="Date of birth")
    pan_num: Optional[str] = Field(default=None, description="PAN number")

    @field_validator("date_of_birth", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None


class AadhaarCardCreate(BaseModel):
    name: Optional[str] = Field(default=None, description="Name")
    date_of_birth: Optional[datetime] = Field(default=None, description="Date of birth")
    gender: Optional[str] = Field(default=None, description="Gender")
    aadhaar_num: Optional[str] = Field(default=None, description="Aadahar number")
    permanent_address: Optional[str] = Field(
        default=None, description="Permanent address"
    )

    @field_validator("date_of_birth", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("aadhaar_num", mode="before")
    def check_data(cls, value):
        return str(value)



class DrivingLicenseCreate(BaseModel):
    name: Optional[str] = Field(default=None, description="Name")
    address: Optional[str] = Field(default=None, description="Address")
    date_of_validity: Optional[datetime] = Field(
        default=None, description="Date of validity"
    )
    vehicle_type: Optional[str] = Field(default=None, description="Vehicle type")
    date_of_issue: Optional[datetime] = Field(
        default=None, description="Date of inquiry (DOI)"
    )
    date_of_birth: Optional[datetime] = Field(default=None, description="Date of Birth")
    vehicle_license: Optional[str] = Field(default=None, description="Vehicle license")
    issuing_authority: Optional[str] = Field(default=None, description="DL Issuing authority")

    @field_validator("date_of_validity", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("date_of_issue", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("date_of_birth", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("vehicle_type", mode="before")
    def check_data(cls, value):
        if isinstance(value, str):
            return value
        elif isinstance(value, list):
            return ", ".join(value)
        else:
            return None
    

class PolicyDocumentCreate(BaseModel):
    insured_name: Optional[str] = Field(
        default=None, description="Name of the insured person"
    )
    period_of_own_damage_cover: Optional[str] = Field(
        None, description="policy validity from and to date"
    )
    type_of_policy: Optional[str] = Field(default=None, description="Type of policy")
    nil_depreciation: Optional[str] = Field(
        default="No", description="Nil Depreaciation Check"
    )
    consumable_coverage: Optional[str] = Field(
        default="No", description="Checks if policy have Consumable Coverage value"
    )
    insured_declared_value: Optional[float] = Field(
        default=0, description="Total Insured Declared value"
    )
    imposed_excess: Optional[float] = Field(default=0, description="Imposed excess value")
    compulsory_excess: Optional[float] = Field(
        default=0, description="Compulsory excess value"
    )
    voluntary_excess: Optional[float] = Field(
        default=0, description="voluntary excess value"
    )
    no_claim_bonus: Optional[str] = Field(
        default="No", description="No claim bonus if present or not in doc"
    )
    policy_start_date: Optional[datetime] = Field(
        default=None, description="Policy Start date"
    )
    policy_end_date: Optional[datetime] = Field(
        default=None, description="Policy End date"
    )
    chassis_number: Optional[str] = Field(
        default=None, description="Chassis no mentioned in policy doc"
    )
    vehicle_number: Optional[str] = Field(
        default=None, description="Vehicle no mentioned in policy doc"
    )
    engine_number: Optional[str] = Field(
        default=None, description="Engine no mentioned in policy doc"
    )
    cubic_capacity: Optional[str] = Field(
        default=None, description="Cubic Capacity of the vehicle"
    )
    type_of_body: Optional[str] = Field(
        default=None, description="Vehicle body type"
    )
    make_model: Optional[str] = Field(
        default=None, description="Make and model of vehicle"
    )

    @model_validator(mode="before")
    def validate_fields(cls, values):
        # Convert values as needed
        if 'insured_declared_value' in values and values['insured_declared_value'] is not None:
            values['insured_declared_value'] = float(values['insured_declared_value'])
        
        if 'imposed_excess' in values and values['imposed_excess'] is not None:
            values['imposed_excess'] = float(values['imposed_excess'])
        
        if 'compulsory_excess' in values and values['compulsory_excess'] is not None:
            values['compulsory_excess'] = float(values['compulsory_excess'])
        
        if 'voluntary_excess' in values and values['voluntary_excess'] is not None:
            values['voluntary_excess'] = float(values['voluntary_excess'])
        
        # Convert string fields to string explicitly
        for field_name in ['chassis_number', 'vehicle_number', 'engine_number', 'cubic_capacity']:
            if field_name in values and values[field_name] is not None:
                values[field_name] = str(values[field_name])
        
        return values  # Return modified values

    @field_validator('policy_start_date', 'policy_end_date', mode="before")
    def check_date(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                pass
        return None  # Return as is if already a datetime object
    

class ClaimFormCreate(BaseModel):
    name_of_insured: Optional[str] = Field(
        default=None, description="Name of insured for verification"
    )
    place: Optional[str] = Field(default="", description="Place of accident")
    date: Optional[datetime] = Field(default=None, description="Date")
    time: Optional[str] = Field(default="", description="Time of")
    cause_of_accident: Optional[str] = Field(
        default=None, description="Cause of accident"
    )
    license_number: Optional[str] = Field(default=None, description="License number")
    vehicle_number: Optional[str] = Field(default=None, description="Vehicle/Registration Number")
    estimated_loss: Optional[str] = Field(default=None, description="Estimated Loss")
    workshop_address: Optional[str] = Field(default=None, description="Garage Address")
    workshop_contact: Optional[int] = Field(default=None, description="Garage Contact Number")

    @field_validator("date", mode="before")
    def check_date(cls, value):
        try:
            if isinstance(value, str):
                return datetime.strptime(value, "%Y-%m-%d")
            return None
        except ValueError:
            return None
    
    @field_validator("workshop_contact", mode="before")
    def check_contact(cls, value):
        if value is None:
            return None
        num = len(str(value))
        if num < 10 or num > 10:
            return None
        return value

    @field_validator("estimated_loss", mode="before")
    def check_estimated_loss(cls, value):
        try:
            if not isinstance(value, str):
                value = str(value)
            return value
        except Exception as e:
            return None
    

class PartDataCreate(BaseModel):
    part_number: Optional[str] = Field(default=None)
    part_name: Optional[str] = Field(default=None)
    part_type: Optional[str] = Field(default=None)
    part_quantity: Optional[int] = Field(default=None)
    part_total: Optional[float] = Field(default=None)
    part_service_type: Optional[str] = Field(default=None)
    HSN_sac: Optional[str] = Field(default=None)
    part_dep_perc: Optional[float] = Field(default=None)
    part_gst_perc: Optional[float] = Field(default=None)
    labour_gst_perc: Optional[float] = Field(default=None)
    labour_opening: Optional[float] = Field(default=None)
    labour_repairing: Optional[float] = Field(default=None)
    labour_painting: Optional[float] = Field(default=None)
    paint_dep_perc: Optional[float] = Field(default=None)
    
    @field_validator("HSN_sac", mode="before")
    def check_data(cls, value):
        if not isinstance(value, str):
            value = str(value)
        return value


class PISPartsDataCreate(BaseModel):
    part_damage: Optional[str] = Field


class EstimateBillCreate(BaseModel):
    customer_name: Optional[str] = Field(default=None, description="Customer Name")
    dealer_name: Optional[str] = Field(default=None, description="Dealer Name")
    dealer_workshop_address: Optional[str] = Field(
        default=None, description="Dealer Work Shop Address"
    )
    total_part_estimation_cost: Optional[float] = Field(
        default=None, description="Total Part Estimation Cost"
    )
    labour_estimation_cost: Optional[float] = Field(
        default=None, description="Labour Estimation Cost"
    )
    paint_estimation_cost: Optional[float] = Field(
        default=None, description="Paint Estimation Cost"
    )
    parts_data: List[PartDataCreate] = Field(default=[])
    date_of_invoice: Optional[datetime] = Field(default=None)

    @field_validator("date_of_invoice", mode="before")
    def check_data(cls, value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return None
    
    @field_validator("total_part_estimation_cost", "labour_estimation_cost", "paint_estimation_cost")
    def check_data(cls, value):
        if value:
            return float(value)
        return 0.0

class PriorPolicyDocumentCreate(BaseModel):
    effective_policy_period: Optional[str] = Field(
        default=None, description="Effective policy period"
    )

class PISReportCreate(BaseModel):
    prior_damages: Optional[str] = Field(
        default=None, description="Prior damages in vehicle"
    )
    damaged_parts: List[PISPartsDataCreate] = Field(default=[])


class OdometerImageCreate(BaseModel):
    total_distance_travelled: Optional[Union[str, int]] = Field(
        default="", description="Total distance travelled"
    )

    @field_validator("total_distance_travelled", mode="before")
    def check_data(cls, value):
        if value:
            return str(value)
        return ""

class CancelledChequeCreate(BaseModel):
    account_number: Optional[str] = Field(
        default="", description="Insured Bank Account Number"
    )
    ifsc_code: Optional[str] = Field(default="", description="Branch Ifsc code")
    
            
class ClaimDataCreate(BaseModel):
    name_of_the_insured: Optional[str] = Field(
        default=None, description="Name of the insured"
    )
    insured_email: Optional[str] = Field(
        default="", description="Email of Insured Person"
    )
    mobile_no: Optional[int] = Field(default=None, description="Mobile no")
    policy_issuing_office: Optional[str] = Field(
        default=None, description="Name of the policy issuing office"
    )
    policy_number: Optional[str] = Field(default=None, description="Policy no")
    pol_period: Optional[str] = Field(default=None, description="Pol period")
    date_of_loss: Optional[datetime] = Field(default=None, description="Date of loss")
    claim_no: Optional[str] = Field(default=None, description="Claim No")
    claim_servicing_office: Optional[str] = Field(
        default=None, description="Claim servicing office"
    )
    vehicle_particulars: Optional[str] = Field(default=None, description="")
    place_of_loss: Optional[str] = Field(default=None, description="Place of loss")
    city_tier: Optional[str] = Field(default=None, description="City tier")
    nature_of_loss: Optional[str] = Field(default=None, description="Nature of loss")
    estimated_loss: Optional[float] = Field(
        default=None, description="Loss Estimated value"
    )
    garage_name: Optional[str] = Field(
        default=None, description="Garage Name and Address"
    )
    garage_address: Optional[str] = Field(
        default=None, description="Garage Name and Address"
    )
    garage_email: Optional[list[str]] = Field(
        default=[], description="List of garage email address"
    )
    garage_contact_no: Optional[list[int]] = Field(
        default=[], description="Garage contact numbers"
    )
    email_text: Optional[str] = Field(default=None, description="Email content in text")
    ro_id: Optional[str] = Field(default="", description="Regional office id")
    ro_contact: Optional[int] = Field(
        default=None, description="Regional office contact no"
    )
    company_name: Optional[str] = Field(default="", description="Insurance company name")
    payment_mode: Optional[str] = Field(default="Other", description="True: Cashless mode, False: Non-Cashless mode")

    @field_validator("policy_number")
    def validate_policy_num(cls, value: str):
        if isinstance(value, str):
            return value.strip()

    @field_validator("claim_no")
    def validate_claim_num(cls, value: str):
        if isinstance(value, str):
            return value.strip()

    @field_validator("date_of_loss", mode="before")
    def validate_date(cls, value):
        if not isinstance(value, str):
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%dT%H:%M")
        except ValueError:
            try:
                return datetime.strptime(value, "%d/%m/%YT%H:%M")
            except ValueError:
                return None
    
    @field_validator("garage_email", mode="before")
    def validate_garage_email(cls, value):
        if isinstance(value, str):
            return list[value]
        elif isinstance(value, list):
            return value
        else:
            return []
    
    @field_validator("garage_contact_no", mode="before")
    def validate_garage_co(cls, value):
        if isinstance(value, int):
            return list[value]
        elif isinstance(value, list):
            return value
        else:
            return []