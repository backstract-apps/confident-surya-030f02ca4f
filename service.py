from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzODc5MzkzMDNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYTUzMTIwZDFhNjU0NGViMGIwYTc4NzdjZmJmYTNiYmUiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2FpcHJhc2FkIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg3MTk2NjIxLCAiZXhwaXJ5X3RpbWUiOiAxNzg3MTk2NjIxfQq8x85VIhslrmuHfJ493stwuh7eaG0s3_gQfBiaXF3YvfQ9TX1NBB18XdJfFSVsiHI_A7cWNAd-SFk_6EQpigs",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_bfbdb076addc4893a75dab9e9c5ad591",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_game_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GameItems)

    game_items_all = query.all()
    game_items_all = (
        [new_data.to_dict() for new_data in game_items_all]
        if game_items_all
        else game_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_items_all": game_items_all},
    }
    return res


async def get_player_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerProfiles)

    player_profiles_all = query.all()
    player_profiles_all = (
        [new_data.to_dict() for new_data in player_profiles_all]
        if player_profiles_all
        else player_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_all": player_profiles_all},
    }
    return res


async def get_match_results(
    request: Request,
    db: Session,
):

    query = db.query(models.MatchResults)

    match_results_all = query.all()
    match_results_all = (
        [new_data.to_dict() for new_data in match_results_all]
        if match_results_all
        else match_results_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_results_all": match_results_all},
    }
    return res


async def get_matches(
    request: Request,
    db: Session,
):

    query = db.query(models.Matches)

    matches_all = query.all()
    matches_all = (
        [new_data.to_dict() for new_data in matches_all] if matches_all else matches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_all": matches_all},
    }
    return res


async def get_player_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerSettings)

    player_settings_all = query.all()
    player_settings_all = (
        [new_data.to_dict() for new_data in player_settings_all]
        if player_settings_all
        else player_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_settings_all": player_settings_all},
    }
    return res


async def get_player_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSettings)
    query = query.filter(and_(models.PlayerSettings.id == id))

    player_settings_one = query.first()

    player_settings_one = (
        (
            player_settings_one.to_dict()
            if hasattr(player_settings_one, "to_dict")
            else vars(player_settings_one)
        )
        if player_settings_one
        else player_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_settings_one": player_settings_one},
    }
    return res


async def post_player_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    performance_mode_enabled: Union[int, float] = raw_data.performance_mode_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "updated_at_dt": updated_at_dt,
        "performance_mode_enabled": performance_mode_enabled,
    }
    new_player_settings = models.PlayerSettings(**record_to_be_added)
    db.add(new_player_settings)
    db.commit()
    db.refresh(new_player_settings)
    player_settings_inserted_record = new_player_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_settings_inserted_record": player_settings_inserted_record},
    }
    return res


async def put_player_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    performance_mode_enabled: Union[int, float] = raw_data.performance_mode_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerSettings)
    query = query.filter(and_(models.PlayerSettings.id == id))
    player_settings_edited_record = query.first()

    if player_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "updated_at_dt": updated_at_dt,
            "performance_mode_enabled": performance_mode_enabled,
        }.items():
            setattr(player_settings_edited_record, key, value)

        db.commit()

        db.refresh(player_settings_edited_record)

        player_settings_edited_record = (
            player_settings_edited_record.to_dict()
            if hasattr(player_settings_edited_record, "to_dict")
            else vars(player_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_settings_edited_record": player_settings_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_match_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MatchResults)
    query = query.filter(and_(models.MatchResults.id == id))

    match_results_one = query.first()

    match_results_one = (
        (
            match_results_one.to_dict()
            if hasattr(match_results_one, "to_dict")
            else vars(match_results_one)
        )
        if match_results_one
        else match_results_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_results_one": match_results_one},
    }
    return res


async def get_player_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))

    player_profiles_one = query.first()

    player_profiles_one = (
        (
            player_profiles_one.to_dict()
            if hasattr(player_profiles_one, "to_dict")
            else vars(player_profiles_one)
        )
        if player_profiles_one
        else player_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_one": player_profiles_one},
    }
    return res


async def get_matches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    matches_one = query.first()

    matches_one = (
        (
            matches_one.to_dict()
            if hasattr(matches_one, "to_dict")
            else vars(matches_one)
        )
        if matches_one
        else matches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_one": matches_one},
    }
    return res


async def get_game_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameItems)
    query = query.filter(and_(models.GameItems.id == id))

    game_items_one = query.first()

    game_items_one = (
        (
            game_items_one.to_dict()
            if hasattr(game_items_one, "to_dict")
            else vars(game_items_one)
        )
        if game_items_one
        else game_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_items_one": game_items_one},
    }
    return res


async def post_player_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_kills: Union[int, float] = raw_data.total_kills
    total_wins: Union[int, float] = raw_data.total_wins
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "total_wins": total_wins,
        "total_kills": total_kills,
        "created_at_dt": created_at_dt,
    }
    new_player_profiles = models.PlayerProfiles(**record_to_be_added)
    db.add(new_player_profiles)
    db.commit()
    db.refresh(new_player_profiles)
    player_profiles_inserted_record = new_player_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_inserted_record": player_profiles_inserted_record},
    }
    return res


async def put_player_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_kills: Union[int, float] = raw_data.total_kills
    total_wins: Union[int, float] = raw_data.total_wins
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))
    player_profiles_edited_record = query.first()

    if player_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "total_wins": total_wins,
            "total_kills": total_kills,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(player_profiles_edited_record, key, value)

        db.commit()

        db.refresh(player_profiles_edited_record)

        player_profiles_edited_record = (
            player_profiles_edited_record.to_dict()
            if hasattr(player_profiles_edited_record, "to_dict")
            else vars(player_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_edited_record": player_profiles_edited_record},
    }
    return res


async def delete_player_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_profiles_deleted = record_to_delete.to_dict()
    else:
        player_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_deleted": player_profiles_deleted},
    }
    return res


async def post_matches(
    request: Request,
    db: Session,
    raw_data: schemas.PostMatches,
):
    status: str = raw_data.status
    player_count: Union[int, float] = raw_data.player_count
    zone_phase: Union[int, float] = raw_data.zone_phase
    winning_player_id: Union[int, float] = raw_data.winning_player_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "zone_phase": zone_phase,
        "ended_at_dt": ended_at_dt,
        "player_count": player_count,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "winning_player_id": winning_player_id,
    }
    new_matches = models.Matches(**record_to_be_added)
    db.add(new_matches)
    db.commit()
    db.refresh(new_matches)
    matches_inserted_record = new_matches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_inserted_record": matches_inserted_record},
    }
    return res


async def put_matches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMatchesId,
):
    id: str = raw_data.id
    status: str = raw_data.status
    player_count: Union[int, float] = raw_data.player_count
    zone_phase: Union[int, float] = raw_data.zone_phase
    winning_player_id: Union[int, float] = raw_data.winning_player_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))
    matches_edited_record = query.first()

    if matches_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "zone_phase": zone_phase,
            "ended_at_dt": ended_at_dt,
            "player_count": player_count,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "winning_player_id": winning_player_id,
        }.items():
            setattr(matches_edited_record, key, value)

        db.commit()

        db.refresh(matches_edited_record)

        matches_edited_record = (
            matches_edited_record.to_dict()
            if hasattr(matches_edited_record, "to_dict")
            else vars(matches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_edited_record": matches_edited_record},
    }
    return res


async def delete_matches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        matches_deleted = record_to_delete.to_dict()
    else:
        matches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_deleted": matches_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """zT9gI1GyEQhunvPTdA3n6mXaue1arHPTEA7G26SYfsI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_match_results(
    request: Request,
    db: Session,
    raw_data: schemas.PostMatchResults,
):
    match_id: Union[int, float] = raw_data.match_id
    user_id: Union[int, float] = raw_data.user_id
    placement: Union[int, float] = raw_data.placement
    kills: Union[int, float] = raw_data.kills
    damage_dealt: Union[int, float] = raw_data.damage_dealt
    survival_time_seconds: Union[int, float] = raw_data.survival_time_seconds
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "kills": kills,
        "user_id": user_id,
        "match_id": match_id,
        "placement": placement,
        "xp_earned": xp_earned,
        "damage_dealt": damage_dealt,
        "created_at_dt": created_at_dt,
        "survival_time_seconds": survival_time_seconds,
    }
    new_match_results = models.MatchResults(**record_to_be_added)
    db.add(new_match_results)
    db.commit()
    db.refresh(new_match_results)
    match_results_inserted_record = new_match_results.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_results_inserted_record": match_results_inserted_record},
    }
    return res


async def put_match_results_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMatchResultsId,
):
    id: str = raw_data.id
    match_id: Union[int, float] = raw_data.match_id
    user_id: Union[int, float] = raw_data.user_id
    placement: Union[int, float] = raw_data.placement
    kills: Union[int, float] = raw_data.kills
    damage_dealt: Union[int, float] = raw_data.damage_dealt
    survival_time_seconds: Union[int, float] = raw_data.survival_time_seconds
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MatchResults)
    query = query.filter(and_(models.MatchResults.id == id))
    match_results_edited_record = query.first()

    if match_results_edited_record:
        for key, value in {
            "id": id,
            "kills": kills,
            "user_id": user_id,
            "match_id": match_id,
            "placement": placement,
            "xp_earned": xp_earned,
            "damage_dealt": damage_dealt,
            "created_at_dt": created_at_dt,
            "survival_time_seconds": survival_time_seconds,
        }.items():
            setattr(match_results_edited_record, key, value)

        db.commit()

        db.refresh(match_results_edited_record)

        match_results_edited_record = (
            match_results_edited_record.to_dict()
            if hasattr(match_results_edited_record, "to_dict")
            else vars(match_results_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_results_edited_record": match_results_edited_record},
    }
    return res


async def delete_match_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MatchResults)
    query = query.filter(and_(models.MatchResults.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        match_results_deleted = record_to_delete.to_dict()
    else:
        match_results_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_results_deleted": match_results_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_game_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameItems,
):
    item_code: str = raw_data.item_code
    item_name: str = raw_data.item_name
    item_category: str = raw_data.item_category
    rarity: str = raw_data.rarity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rarity": rarity,
        "item_code": item_code,
        "item_name": item_name,
        "created_at_dt": created_at_dt,
        "item_category": item_category,
    }
    new_game_items = models.GameItems(**record_to_be_added)
    db.add(new_game_items)
    db.commit()
    db.refresh(new_game_items)
    game_items_inserted_record = new_game_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_items_inserted_record": game_items_inserted_record},
    }
    return res


async def put_game_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameItemsId,
):
    id: str = raw_data.id
    item_code: str = raw_data.item_code
    item_name: str = raw_data.item_name
    item_category: str = raw_data.item_category
    rarity: str = raw_data.rarity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameItems)
    query = query.filter(and_(models.GameItems.id == id))
    game_items_edited_record = query.first()

    if game_items_edited_record:
        for key, value in {
            "id": id,
            "rarity": rarity,
            "item_code": item_code,
            "item_name": item_name,
            "created_at_dt": created_at_dt,
            "item_category": item_category,
        }.items():
            setattr(game_items_edited_record, key, value)

        db.commit()

        db.refresh(game_items_edited_record)

        game_items_edited_record = (
            game_items_edited_record.to_dict()
            if hasattr(game_items_edited_record, "to_dict")
            else vars(game_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_items_edited_record": game_items_edited_record},
    }
    return res


async def delete_game_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameItems)
    query = query.filter(and_(models.GameItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_items_deleted = record_to_delete.to_dict()
    else:
        game_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_items_deleted": game_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """zT9gI1GyEQhunvPTdA3n6mXaue1arHPTEA7G26SYfsI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_player_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSettings)
    query = query.filter(and_(models.PlayerSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_settings_deleted = record_to_delete.to_dict()
    else:
        player_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_settings_deleted": player_settings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """zT9gI1GyEQhunvPTdA3n6mXaue1arHPTEA7G26SYfsI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
