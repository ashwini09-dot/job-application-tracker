from fastapi import FastAPI, HTTPException,Depends
from security import HTTPBearer,get_current_user
from fastapi import UploadFile, File


from schemas import (
    SignupRequest,
    verifyOtpRequest,
    LoginRequest,
    RefreshTokenRequest,
    LogoutRequest,
    generateOtpRequest,
    ApplicationUpdate,
 ApplicationCreate,
StatusUpdate,ApplicationStatisticsResponse
)



from auth_service import signup, generate_otp, verify_email,login,Application_Create,get_application,get_all_applications,upadate_job_appl,update_status,delete_app,upload_resume_service,download_resume_service,get_application_statistics

app = FastAPI(
    title=" JOB APLICATION API",
    description="job application tracker",
    version="0.1.0"
)

security = HTTPBearer()


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


@app.post("/auth/signup")
async def signup_api(payload: SignupRequest):
    try:
        return await signup(payload.name, payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/generate-otp")
async def generate_otp_api(payload: generateOtpRequest):
    try:
        return await generate_otp(payload.email)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/verify-email")
async def verify_email_api(payload: verifyOtpRequest):
    try:
        return await verify_email(payload.email, payload.otp)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
@app.post("/auth/login")
async def login_api(payload: LoginRequest):
    try:
        return await login(payload.email,payload.password,payload.device_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/job_application/add")
async def job_app_create(payload:ApplicationCreate,current_user:dict=Depends(get_current_user)):
    try:
        return await Application_Create(payload,current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/job_application/id/{_id}")
async def get_appl(_id:str,current_user:dict=Depends(get_current_user)):
    try:
        return await get_application(_id,current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/job_application/")
async def get_all_application(current_user:dict=Depends(get_current_user)):
    try:
        return await get_all_applications(current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
@app.get(
    "/job_application/statistics",
    response_model=ApplicationStatisticsResponse
)
async def application_statistics(
    current_user: dict = Depends(get_current_user)
):
    return await get_application_statistics(
        current_user
    )

@app.patch("/job_application/app")
async def update_appl(_id:str,data:ApplicationUpdate,current_user:dict=Depends(get_current_user)):
    try:
        return await upadate_job_appl(_id,data,current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.patch("/job_application/")
async def updating_status(_id:str,payload:StatusUpdate,current_user:dict=Depends(get_current_user)):
    try:
        return await update_status(_id,payload,current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/job_application/")
async def delete_appli(_id:str,current_user:dict=Depends(get_current_user)):
    try:
        return await delete_app(_id,current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
@app.post("/job_application/{job_id}/resume")
async def upload_resume(
    job_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await upload_resume_service(
            job_id,
            file,
            current_user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
@app.get("/job_application/{job_id}/resume")
async def download_resume(
    job_id: str,
    current_user: dict = Depends(get_current_user)
):
    try:
        return await download_resume_service(
            job_id,
            current_user
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
