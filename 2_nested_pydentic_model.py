from pydantic import BaseModel

class Address(BaseModel) :
    city : str
    state : str
    pin : int

class Patient(BaseModel) :
    name : str
    gender : str 
    age : int
    address : Address

address_dict = {'city':'Sultanpur','state':'Uttar Pradesh', 'pin':229307}

address1 = Address(**address_dict)

patient_dict = {'name':'Ashish', 'gender':'Male','age':30, 'address':address1}

patient1 = Patient(**patient_dict)

# Exporting as Dictionary
# temp = patient1.model_dump()
# print(temp, type(temp))

# Exporting as json
temp_json = patient1.model_dump_json(include=['address'],exclude = {'address':['state']})
print(temp_json,type(temp_json))