from app.models.lor_models import (
    RCCreate, 
    DrivingLicenseCreate, 
    AadhaarCardCreate, 
    PolicyDocumentCreate, 
    EstimateBillCreate, 
    PANCardCreate, 
    ClaimFormCreate, 
    PriorPolicyDocumentCreate, 
    PISReportCreate,
    OdometerImageCreate,
    CancelledChequeCreate
)

data_dict = {
    "registration_certificate": ["name", "reg_num", "makers_name", "vehicle_type", "issuing_authority", "date_of_issue"],
    "pan_card": ["name", "father_name", "date_of_birth", "pan_num"],
    "aadhaar_card": ["name", "date_of_birth", "gender", "aadhaar_num", "permanent_address"],
    "driving_license": ["name", "address", "date_of_validity", "vehicle_type", "date_of_issue", "date_of_birth", "vehicle_license", "issuing_authority"],
    "policy_document": ["type_of_policy", "insured_name", "period_of_own_damage_cover","policy_start_date","policy_end_date","chassis_number","vehicle_number","engine_number","cubic_capacity", "nil_depreciation", "consumable_coverage", "insured_declared_value", "imposed_excess", "compulsory_excess", "voluntary_excess", "no_claim_bonus", "type_of_body", "make_model"],
    "claim_form": ["name_of_insured", "place", "date", "time", "cause_of_accident", "license_number", "vehicle_number", "estimated_loss", "workshop_address", "workshop_contact"],
    "estimate_bill": ["customer_name", "dealer_name", "dealer_workshop_address", "total_part_estimation_cost", "labour_estimation_cost", 
                      "paint_estimation_cost","date_of_invoice","parts_data"],
    "prior_policy_document": ["effective_policy_period"],
    "pis_report": ["prior_damages"],
    "odometer_image": ["total_distance_travelled"],
    "cancelled_cheque": ["account_number", "ifsc_code"]
}

parts_dict = {
    "parts_data" : ["part_name", "part_type", "part_quantity","part_total","part_claim_value",
                       "part_service_type", "HSN_sac", "labour_opening", "labour_repairing", "labour_painting", "part_dep_perc", "part_gst_perc", "paint_dep_perc", "labour_gst_perc"],
    "damaged_parts" : ["part_damage"],
    "part_types": ["Plastic", "Nylon", "Metal", "Fiber_Glass", "Glass", "Rubber", "Other"],
    "part_gst_perc": [0, 5, 12, 18, 28],
    "labour_gst_perc": [0, 5, 12, 18, 28],
    "part_dep_perc": [0, 30, 40, 50],
    "paint_dep_perc": [0, 5, 12, 18, 28]
}


allowed_car_parts = [ "Front_Bumper", "Hood_Bonnet", "Grill", "Left_Headlight", 
                     "Right_Headlight", "Left_Fog_Lamp", "Right_Fog_Lamp", "Left_Fender", 
                     "Right_Fender", "Left_Side_Mirror", "Right_Side_Mirror", "Left_Front_Door", 
                     "Right_Front_Door", "Left_Rear_Door", "Right_Rear_Door", "Left_Side_Body", 
                     "Right_Side_Body", "Left_Running_Board", "Right_Running_Board", "Left_Quarter_Panel", 
                     "Right_Quarter_Panel", "Roof", "Front_Windshield_Glass", "Diggi_Back_Door", 
                     "Diggi_Back_Door_Glass", "Rear_Bumper", "Left_Front_Door_Glass", "Left_Rear_Door_Glass", 
                     "Right_Front_Door_Glass", "Right_Rear_Door_Glass", "Left_Front_Tyre", "Left_Rear_Tyre", 
                     "Right_Front_Tyre", "Right_Rear_Tyre", "Left_Front_Wheel", "Left_Rear_Wheel", 
                     "Right_Front_Wheel", "Right_Rear_Wheel", "Left_Indicator", "Right_Indicator", 
                     "Left_Taillight", "Right_Taillight" 
                    ]

allowed_scooter_parts = [
    "Left_BodyCover", "Right_BodyCover", "Carrier", "Center_Cover",
    "Floor_Board","Left_Floor_Cover","Right_Floor_Cover","Left_Footrest",
    "Right_Footrest","Left_Front_Cover","Right_Front_Cover",
    "Left_Front_Indicator","Right_Front_Indicator","Front_Mudguard",
    "Front_Shocker","Front_Tyre","Front_Wheel_Rim","Left_Grip",
    "Right_Grip","Headlight","Inner_Cover","Left_Lever","Right_Lever",
    "Meter_Assembly","Meter_Cover","Left_Rear_Indicator","Right_Rear_Indicator",
    "Rear_Mudguard","Rear_Tyre","Rear_Wheel_Rim","Seat",
    "Side-Stand","Side_Footrest","Left_Side_Mirror","Right_Side_Mirror",
    "Silencer_Cover","Silencer_Mufler","Taillight","Visor"
]

allowed_motorcycle_parts = [
    'Brake_Lever', 'Brake_Pedal', 'Carrier', 'Center_Cowl', 
    'Chain_Cover', 'Chassis_Frame', 'Clutch_Lever', 'Left_Cover', 
    'Right_Cover', 'Left_Cowl', 'Right_Cowl', 'Left_Crank_Case', 
    'Right_Crank_Case', 'Disk_plate', 'Fork_Assembly', 
    'Left_Front_Indicator', 'Right_Front_Indicator', 
    'Front_Mudguard', 'Left_Front_Rider_Footrest', 
    'Right_Front_Rider_Footrest', 'Front_Tyre', 'Front_Wheel_Rim', 
    'Fuel_Tank', 'Gear_Shifter', 'Left_Grip', 'Right_Grip', 
    'Handle_Bar', 'Headlight', 'Leg_Guard', 'Lock_Set', 
    'Main_Stand', 'Master_Cylinder', 'Meter_Assembly', 
    'Left_Mirror', 'Right_Mirror', 'Left_Rear_Indicator', 
    'Right_Rear_Indicator', 'Rear_Mudguard', 
    'Left_Rear_Pillion_Footrest', 'Right_Rear_Pillion_Footrest', 
    'Rear_Shocker', 'Rear_Tyre', 'Rear_Wheel_Rim', 'Saree_Guard', 
    'Seat', 'Side_Stand', 'Silencer_Cover', 'Silencer_Muffler', 
    'Swing_Arm', 'Left_Switch', 'Right_Switch', 'Taillight', 
    'Left_Tank_Cover', 'Right_Tank_Cover', 'Tool_Box', 'Visor', 
    'Windscreen'
]

allowed_damage_types = {
    "two_wheeler": ["Damage", "Dent", "Scratch"],
    "four_wheeler": ["Damage", "Major_Dent", "Minor_Dent", "Scratch"]
}

vehicle_category_wise_parts_data = {
    "LMV": allowed_car_parts,
    "LPV": allowed_car_parts,
    "2WN": allowed_scooter_parts,
    "MCWG": allowed_motorcycle_parts
}


policy_type_dict = ["standalone_policy", "package_policy", "third_party_policy"]

email_data = {
    "Claim_Initiation": ["name_of_the_insured", "mobile_no", ]
}

ro_id_mapping: dict[str, str] = {"madhya-pradesh": "bhopal","uttar-pradesh": "lucknow", "uttarakhand": "dehradun"}

document_models = {
    "registration_certificate": RCCreate,
    "pan_card": PANCardCreate,
    "aadhaar_card": AadhaarCardCreate,
    "driving_license": DrivingLicenseCreate,
    "policy_document": PolicyDocumentCreate,
    "claim_form": ClaimFormCreate,
    "estimate_bill": EstimateBillCreate,
    "prior_policy_document": PriorPolicyDocumentCreate,
    "pis_report": PISReportCreate,
    "odometer_image": OdometerImageCreate,
    "cancelled_cheque": CancelledChequeCreate
}