from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class GameItems(BaseModel):
    item_code: str
    item_name: str
    item_category: str
    rarity: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGameItems(BaseModel):
    item_code: str
    item_name: str
    item_category: str
    rarity: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MatchResults(BaseModel):
    match_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    placement: Optional[Union[int, float]]=None
    kills: Optional[Union[int, float]]=None
    damage_dealt: Optional[Union[int, float]]=None
    survival_time_seconds: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMatchResults(BaseModel):
    match_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    placement: Optional[Union[int, float]]=None
    kills: Optional[Union[int, float]]=None
    damage_dealt: Optional[Union[int, float]]=None
    survival_time_seconds: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Matches(BaseModel):
    status: Optional[str]=None
    player_count: Optional[Union[int, float]]=None
    zone_phase: Optional[Union[int, float]]=None
    winning_player_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMatches(BaseModel):
    status: Optional[str]=None
    player_count: Optional[Union[int, float]]=None
    zone_phase: Optional[Union[int, float]]=None
    winning_player_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    avatar_url: Optional[str]=None
    total_kills: Optional[Union[int, float]]=None
    total_wins: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPlayerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    avatar_url: Optional[str]=None
    total_kills: Optional[Union[int, float]]=None
    total_wins: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    performance_mode_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    performance_mode_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlayerSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    performance_mode_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    performance_mode_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_kills: Optional[Union[int, float]]=None
    total_wins: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_kills: Optional[Union[int, float]]=None
    total_wins: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMatches(BaseModel):
    status: Optional[str]=None
    player_count: Optional[Union[int, float]]=None
    zone_phase: Optional[Union[int, float]]=None
    winning_player_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMatchesId(BaseModel):
    id: str = Field(..., max_length=100)
    status: Optional[str]=None
    player_count: Optional[Union[int, float]]=None
    zone_phase: Optional[Union[int, float]]=None
    winning_player_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMatchResults(BaseModel):
    match_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    placement: Optional[Union[int, float]]=None
    kills: Optional[Union[int, float]]=None
    damage_dealt: Optional[Union[int, float]]=None
    survival_time_seconds: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMatchResultsId(BaseModel):
    id: str = Field(..., max_length=100)
    match_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    placement: Optional[Union[int, float]]=None
    kills: Optional[Union[int, float]]=None
    damage_dealt: Optional[Union[int, float]]=None
    survival_time_seconds: Optional[Union[int, float]]=None
    xp_earned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGameItems(BaseModel):
    item_code: str = Field(..., max_length=50)
    item_name: str = Field(..., max_length=100)
    item_category: str = Field(..., max_length=50)
    rarity: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    item_code: str = Field(..., max_length=50)
    item_name: str = Field(..., max_length=100)
    item_category: str = Field(..., max_length=50)
    rarity: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPlayerSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMatchResultsIdQueryParams(BaseModel):
    """Query parameter validation for get_match_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMatchesIdQueryParams(BaseModel):
    """Query parameter validation for get_matches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMatchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_matches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMatchResultsIdQueryParams(BaseModel):
    """Query parameter validation for delete_match_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
