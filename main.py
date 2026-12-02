from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel, computed_field, Field
from typing import Annotated, Literal, Optional

app = FastAPI()

class Patient(BaseModel) :

    id : Annotated[str , Field(..., description='ID of the patient', examples=['P001'])]
    name : Annotated[str , Field(..., description='Name of the patient', max_length=50)]
    city : Annotated[str, Field(..., description='City of the patient')]
    age : Annotated[int, Field(..., description='Current age of the patient', gt=0, lt=120)]
    gender : Annotated[str , Literal['male', 'female', 'others'], Field(..., description='gender of the patient')]
    height : Annotated[float, Field(..., description='height of the patient in meters', examples=['1.55'], gt=0)]
    weight : Annotated[float, Field(..., description='weight of the patient in kg', gt=0)]

    @computed_field
    @property
    def bmi(self) -> float :
        bmi = round(self.weight/(self.height**2),2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str :
        if self.bmi < 18.5 :
            return 'Underweight'
        elif self.bmi < 25 :
            return 'Normal'
        elif self.bmi < 30 :
            return 'Overweight'
        else : 
            return 'Obese'

class Patient_Update(BaseModel) :

    name : Annotated[Optional[str] , Field(default=None, description='Updated name of the patient', max_length=50)]
    city : Annotated[Optional[str], Field(default=None, description='Updated city of the patient')]
    age : Annotated[Optional[int], Field(default=None, description='Updated current age of the patient', gt=0, lt=120)]
    gender : Annotated[Optional[str] , Literal['male', 'female', 'others'], Field(default=None, description='Updated gender of the patient')]
    height : Annotated[Optional[float], Field(default=None, description='Updated height of the patient in meters', gt=0)]
    weight : Annotated[Optional[float], Field(default=None, description='Updated weight of the patient in kg', gt=0)]

def save_data(data) :
    with open('patients.json','w') as file:
        json.dump(data , file)


def load_data() :
    with open('patients.json','r') as file:
        data = json.load(file)
    
    return data

@app.get("/")
def hello():
    return {"message":"Health Management System"}

@app.get("/about")
def about():
    return {"message":"This clinic is for everyone and want to serve the society"}


@app.get("/view")
def view():
    data = load_data() 
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id : str = Path(..., description="Enter Patient ID which is present in DB",examples=["P001"])) :
    data = load_data()

    if patient_id in data :
        return data[patient_id]
    else : 
        raise HTTPException(status_code=404,detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by:str = Query('height',description="Enter the filter type between height , weight and bmi"), order_by : str = Query('asc',description="Enter the sorting order either asc or desc")) :

    valid_fields = ['height', 'weight', 'bmi']

    if sort_by not in valid_fields :
        raise HTTPException(status_code=400,detail=f"Bad Request, Enter valid fields from {valid_fields}")

    if order_by not in ['asc','desc'] :
        raise HTTPException(status_code=400,detail="Order only by asc or desc")

    data = load_data()

    order = True if order_by == 'desc' else False

    #Code to sort the total data
    sorted_data = sorted(data.values(),key=lambda x : x.get(sort_by,0) , reverse = order)

    return sorted_data

@app.post('/create')
def create_patient(patient : Patient):
    # extract data from the db
    data = load_data()

    # check if the patient already exists
    if patient.id in data :
        raise HTTPException(status_code=400, detail='Patient already exists')

    # if not , add the data into the DB
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save the data
    save_data(data)

    # return json response to user
    return JSONResponse(status_code=201, content='Patient created successfully')

@app.put('/edit/{patient_id}')
def update_patient(patient_id : str, patient: Patient_Update):

    #load the data
    data = load_data()

    #check if patient id is valid
    if patient_id not in data :
        raise HTTPException(status_code=404, detail='Patient not found')

    # getting patient existing data
    existing_patient_data = data[patient_id]

    # converting the pydantic updated model into the dictionary
    # exclude_unset = true , because we only want those fields which user has sent
    updated_info = patient.model_dump(exclude_unset=True)

    # updating the fields in the existing data
    for key, value in updated_info.items() :
        existing_patient_data[key] = value

    # what if patient has updated the weight and height 
    # then we need to update the bmi and verdict too
    # Approach : making patient pydantic model from updated existing code , 
    # then converting back to dictionary

    # adding id too, b/z patient pydantic model reauires id too
    existing_patient_data['id'] = patient_id
    updated_pydantic_model = Patient(**existing_patient_data)

    # converting back to dictionary
    existing_patient_data = updated_pydantic_model.model_dump(exclude='id')

    #Adding this data to DATA
    data[patient_id] = existing_patient_data

    # saving the data
    save_data(data)

    return JSONResponse(status_code=200, content='data Updated Successfully')


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):

    data = load_data()

    if patient_id not in data :
        raise HTTPException(status_code=404, detail='Patient not found')

    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content='Deleted Successfully') 

    