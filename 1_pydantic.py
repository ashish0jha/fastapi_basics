from pydantic import BaseModel, EmailStr, AnyUrl, Field, field_validator, model_validator, computed_field
from typing import List, Optional, Dict, Annotated

class Patient(BaseModel):

    name : Annotated[str , Field(max_length=50, title='Name of the patient', description='Enter the full name , dont use the prefixes', examples=['ashish Ojha'])]
    email : EmailStr
    linkden_url : AnyUrl
    age : int = Field(gt=0, lt=120)
    gender : str
    height : float
    weight : float = Field(gt=0)
    married : Annotated[bool , Field(default=False)]
    allergies : Annotated[Optional[List[str]], Field(default=None, max_length=5)]
    contact_details : Dict[str,str]

    @field_validator('email')
    @classmethod
    def validate_email(cls, value):
        valid_domains = ['hdfc.com','sbi.in']

        domain_name = value.split('@')[-1]

        if domain_name not in valid_domains : 
            raise ValueError('Not a valid Domain')

        else : 
            return value

    @field_validator('name')
    @classmethod
    def transform_name(cls,value):
        return value.upper()

    @model_validator(mode = 'after')
    def validate_emergency_contact(self) :
        if self.age > 60 and 'emergency' not in self.contact_details:
            raise ValueError('There should be a emergency contact in a 60 aged person')
        else :
            return self

    @computed_field
    @property
    def bmi(self)->float:
        bmi = round(self.weight/(self.height**2), 2)
        return bmi

def insert_user_into_DB(patient:Patient) :
    print(patient.name)
    print(patient.age)
    print(patient.gender)
    print(patient.bmi)
    print("Data inserted Successfully")

patient_dict = {'name':'Ashish kumar ojha', 'email':'ako@sbi.in','linkden_url':'https://www.linkden.com/ashish0jha', 'age':70, 'gender':'male', 'height':1.60, 'weight':70.0, 'contact_details':{'phone':'800098', 'emergency':'738089'}}

patient1 = Patient(**patient_dict)

insert_user_into_DB(patient1)