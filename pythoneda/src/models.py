"""
프로그램명: Open-Meteo 서울 날씨 데이터 검증을 위한 Pydantic 모델
작성일   : 2026-07-15
작성자 : 이준희

"""

from pydantic import BaseModel # BaseModel : 데이터 형태(필드명+타입)를 강제 검증

#Open-Meteo 서울 날씨 데이터 검증을 위한 Pydantic 모델
class Weather(BaseModel):
    time: str
    temperature_2m: float
    precipitation_probability: int
