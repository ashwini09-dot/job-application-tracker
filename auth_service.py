from datetime import timedelta
from bson import ObjectId
from database import users_collection, job_application_collection,sessions_collection , otp_collection, gridfs_bucket
from config import settings
import random
from fastapi import HTTPException, UploadFile
from schemas import ApplicationStatus,ApplicationCreate,ApplicationUpdate,StatusUpdate,StatusHistory,ApplicationStatisticsResponse

from security import hash_password, utc_now, verify_password, create_jwt_token, decrypt_and_decode_token,HTTPBearer

from fastapi.responses import StreamingResponse
import io
async def signup(name: str, email: str, password: str):
    existing_user = await users_collection.find_one({"email": email})
    if existing_user:
        raise ValueError("User already exists")

    user_doc = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "is_email_verified": False,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }

    await users_collection.insert_one(user_doc)

    return {"message": "User created successfully"}


async def generate_otp(email: str):
    existing_user = await users_collection.find_one({"email": email})
    if not existing_user:
        raise ValueError("User not found")

    otp = str(random.randint(100000, 999999))
    await otp_collection.insert_one(
        {"email": email, "otp": otp, "created_at": utc_now(), "expires_at": utc_now() + timedelta(minutes=10)})
    return {"message": "OTP generated successfully"}


async def verify_email(email: str, otp: str):
    otp_doc = await otp_collection.find_one({"email": email, "otp": otp})
    if not otp_doc:
        raise ValueError("Invalid OTP")

    if otp_doc["expires_at"] < utc_now():
        raise ValueError("OTP expired")

    await users_collection.update_one({'email': email}, {'$set': {'is_email_verified': True}})

    await otp_collection.delete_one({"email": email, "otp": otp})
    return {"message": "Email verified successfully"}


async def login(email: str, password: str, device_name: str):
    user = await users_collection.find_one({"email": email})
    if not user:
        raise ValueError("User not found")

    if not verify_password(password, user["password"]):
        raise ValueError("Invalid Password")

    if not user["is_email_verified"]:
        raise ValueError("Email not Verified")

    user_id = str(user["_id"])

    active_sessions_count = await sessions_collection.count_documents({
        "user_id": user_id,
        "is_active": True,
        "refresh_expires_at": {"$gt": utc_now()}
    })

    if active_sessions_count >= settings.MAX_SESSIONS_PER_USER:
        raise ValueError("Maximum number of sessions reached")

    session_doc = {
        "user_id": user_id,
        "device_name": device_name,
        "refresh_token_hash": None,
        "is_active": True,
        "created_at": utc_now(),
        "last_used_at": utc_now(),
        "refresh_expires_at": utc_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    }

    result = await sessions_collection.insert_one(session_doc)
    session_id = str(result.inserted_id)

    access_token = create_jwt_token(
        user_id=user_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
        session_id=session_id,
    )

    refresh_token = create_jwt_token(
        user_id=user_id,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        session_id=session_id,
    )

    await sessions_collection.update_one(
        {
            "_id": ObjectId(session_id)
        },
        {
            "$set": {
                "refresh_token_hash": hash_password(refresh_token),
                "last_used_at": utc_now(),
            }
        }
    )

    return {
        "access_token": access_token,
        "access_token_expires_at": "1 Hour",
        "refresh_token": refresh_token,
        "refresh_token_expires_at": "7 Days",
        "token_type": "Bearer",
        "session_id": session_id,
    }

async def Application_Create(payload:ApplicationCreate,current_user:dict
):
     job_doc= {
     "user_id": str(current_user["_id"]),

     "company":payload.company,
     "role": payload.role,
     "location": payload.location,
     "salary_min": payload.salary_min,
     "salary_max": payload.salary_max,
     "status":ApplicationStatus.APPLIED,
     "notes":payload.notes,
     "applied_date": payload.applied_date
     }
     await job_application_collection.insert_one(job_doc)
     return {
    "message": "Application Created"}


async def get_application(_id:str,current_user:dict):
    application=await job_application_collection.find_one({"_id":ObjectId(_id),
                                                           "user_id": str(current_user["_id"])})
    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )


    else:
        application["_id"] = str(application["_id"])

        return application

async def get_all_applications(current_user:dict):
    applications= await job_application_collection.find({"user_id": str(current_user["_id"])}).to_list(length=None)
    if not applications:
            raise HTTPException(
            status_code=404,
            detail="Application not found")

    for application in applications:
        application["_id"] = str(application["_id"])
    return applications

async def upadate_job_appl(_id:str,data:ApplicationUpdate,current_user:dict):
      application=await job_application_collection.find_one({"_id":ObjectId(_id),"user_id": str(current_user["_id"])})
      if not application:
          return {"message":"Id not Found"}
      updated_data= data.model_dump(exclude_unset=True)
      updated_data["update_at"]=utc_now()
      await job_application_collection.update_one(
          {"_id": ObjectId(_id)},
          {
              "$set": updated_data
          }
      )
      return {"message":"updated"}

async def update_status(
    _id: str,
    payload: StatusUpdate,
    current_user: dict
):
    # Find the application that belongs to the logged-in user
    application = await job_application_collection.find_one(
        {
            "_id": ObjectId(_id),
            "user_id": str(current_user["_id"])
        }
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    # Current status
    current_status = ApplicationStatus(application["status"])

    # Allowed state transitions
    allowed_transitions = {
        ApplicationStatus.APPLIED: [ApplicationStatus.SCREENING],
        ApplicationStatus.SCREENING: [ApplicationStatus.INTERVIEW],
        ApplicationStatus.INTERVIEW: [ApplicationStatus.OFFER],
        ApplicationStatus.OFFER: [
            ApplicationStatus.ACCEPTED,
            ApplicationStatus.REJECTED
        ],
        ApplicationStatus.ACCEPTED: [],
        ApplicationStatus.REJECTED: []
    }

    # Validate transition
    if payload.status not in allowed_transitions[current_status]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change status from {current_status.value} to {payload.status.value}"
        )

    # Create history object
    history = StatusHistory(
        status=payload.status,
        changed_at=utc_now(),
        note=payload.note
    )

    # Update MongoDB
    result = await job_application_collection.update_one(
        {
            "_id": ObjectId(_id)
        },
        {
            "$set": {
                "status": payload.status.value,
                "updated_at": utc_now()
            },
            "$push": {
                "status_history": history.model_dump(mode="json")
            }
        }
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=400,
            detail="Status was not updated"
        )

    return {
        "message": "Status updated successfully"
    }

async def delete_app(_id:str,current_user:dict):
    application = await job_application_collection.find_one({"_id": ObjectId(_id),"user_id": str(current_user["_id"])})
    if not application:
        return {"message": "Id not Found"}
    await job_application_collection.delete_one(application)
    return {"message":"successfully deleted"}













async def refresh_access_token(old_refresh_token: str):
    payload = decrypt_and_decode_token(old_refresh_token)

    if payload["token"] != "refresh":
        raise ValueError("Invalid token type")

    user_id = payload["sub"]
    session_id = payload.get("session_id")

    session = await sessions_collection.find_one({
        "_id": ObjectId(session_id),
        "user_id": user_id,
        "is_active": True,
    })

    if not session:
        raise ValueError("Session not found or already expired or logged out")

    if session["refresh_expires_at"] < utc_now():
        await sessions_collection.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"is_active": False}},
        )
        raise ValueError("Session expired or logged out")

    if not verify_password(old_refresh_token, session["refresh_token_hash"]):
        await sessions_collection.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"is_active": False}},
        )
        raise ValueError("Invalid refresh token")

    new_access_token = create_jwt_token(
        user_id=user_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
        session_id=session_id,
    )

    new_refresh_token = create_jwt_token(
        user_id=user_id,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        session_id=session_id,
    )

    await sessions_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"refresh_token_hash": hash_password(new_refresh_token), "last_used_at": utc_now()}}
    )

    return {
        "access_token": new_access_token,
        "access_token_expires_at": "1 Hour",
        "refresh_token": new_refresh_token,
        "refresh_token_expires_at": "7 Days",
        "token_type": "Bearer",
        "session_id": session_id,
    }



async def logout(refresh_token: str):
    payload = decrypt_and_decode_token(refresh_token)

    if payload["token"] != "refresh":
        raise ValueError("Invalid token type")

    session_id = payload["session_id"]

    await sessions_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"is_active": False}}
    )

    await sessions_collection.delete_one({"_id": ObjectId(session_id)})
    return {"message": "Logged out successfully"}




async def upload_resume_service(
    job_id: str,
    file: UploadFile,
    current_user: dict
):
    # Check whether the application belongs to the current user
    application = await job_application_collection.find_one(
        {
            "_id": ObjectId(job_id),
            "user_id": str(current_user["_id"])
        }
    )

    if not application:
        raise ValueError("Application not found")

    # Validate file type
    if file.content_type != "application/pdf":
        raise ValueError("Only PDF files are allowed")

    # Read file contents
    file_data = await file.read()

    # Upload to GridFS
    file_id = await gridfs_bucket.upload_from_stream(
        file.filename,
        file_data,
        metadata={
            "content_type": file.content_type,
            "uploaded_by": str(current_user["_id"])
        }
    )

    # Save GridFS file id in MongoDB
    await job_application_collection.update_one(
        {
            "_id": ObjectId(job_id)
        },
        {
            "$set": {
                "resume_file_id": str(file_id),
                "resume_filename": file.filename
            }
        }
    )

    return {
        "message": "Resume uploaded successfully",
        "resume_file_id": str(file_id),
        "filename": file.filename
    }

async def download_resume_service(
    job_id: str,
    current_user: dict
):
    # Check application ownership
    application = await job_application_collection.find_one(
        {
            "_id": ObjectId(job_id),
            "user_id": str(current_user["_id"])
        }
    )

    if not application:
        raise ValueError("Application not found")

    resume_file_id = application.get("resume_file_id")

    if not resume_file_id:
        raise ValueError("Resume not uploaded")

    try:
        grid_out = await gridfs_bucket.open_download_stream(
            ObjectId(resume_file_id)
        )

        file_data = await grid_out.read()

        return StreamingResponse(
            io.BytesIO(file_data),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{grid_out.filename}"'
            },
        )

    except Exception:
        raise ValueError("Resume not found in GridFS")



async def get_application_statistics(current_user: dict):

    pipeline = [
        {
            "$match": {
                "user_id": str(current_user["_id"])
            }
        },
        {
            "$group": {
                "_id": "$status",
                "count": {
                    "$sum": 1
                }
            }
        }
    ]

    statistics = await job_application_collection.aggregate(
        pipeline
    ).to_list(length=None)

    result = {
        "Applied": 0,
        "Screening": 0,
        "Interview": 0,
        "Offer": 0,
        "Accepted": 0,
        "Rejected": 0
    }

    total = 0

    for item in statistics:
        status = item["_id"]
        count = item["count"]

        total += count

        if status in result:
            result[status] = count

    return ApplicationStatisticsResponse(
        total_applications=total,
        applied=result["Applied"],
        screening=result["Screening"],
        interview=result["Interview"],
        offer=result["Offer"],
        accepted=result["Accepted"],
        rejected=result["Rejected"]
    )