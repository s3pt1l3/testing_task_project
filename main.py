from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from redis import Redis
import os

app = FastAPI(title="Phone-Address Service", version="1.0.0")

redis_client = Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=0,
    decode_responses=True
)


class PhoneAddressCreate(BaseModel):
    phone: str = Field(..., description="Номер телефона")
    address: str = Field(..., description="Адрес")


class PhoneAddressUpdate(BaseModel):
    address: str = Field(..., description="Новый адрес")


class AddressResponse(BaseModel):
    address: str


@app.get("/phone/{phone}", response_model=AddressResponse, status_code=status.HTTP_200_OK)
async def get_address(phone: str):
    """
    Получить сохраненный адрес по номеру телефона.
    Используется для быстрой проверки наличия данных и получения адреса клиента.
    """
    address = redis_client.get(phone)
    
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Телефон не найден"
        )
    
    return AddressResponse(address=address)


@app.post("/phone", status_code=status.HTTP_201_CREATED)
async def create_phone_address(data: PhoneAddressCreate):
    """
    Зарегистрировать новую связку телефон-адрес в системе.
    Используется при первом обращении клиента или регистрации нового пользователя.
    """
    exists = redis_client.exists(data.phone)
    
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Телефон уже существует"
        )
    
    redis_client.set(data.phone, data.address)
    
    return {"message": "Запись успешно создана", "phone": data.phone}


@app.put("/phone/{phone}", status_code=status.HTTP_200_OK)
async def update_phone_address(phone: str, data: PhoneAddressUpdate):
    """
    Актуализировать адрес клиента.
    Используется когда клиент переехал или изменил адрес доставки.
    """
    exists = redis_client.exists(phone)
    
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Телефон не найден"
        )
    
    redis_client.set(phone, data.address)
    
    return {"message": "Адрес успешно обновлен", "phone": phone}


@app.delete("/phone/{phone}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_phone_address(phone: str):
    """
    Удалить устаревшие или ошибочные данные из системы.
    """
    deleted = redis_client.delete(phone)
    
    if deleted == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Запись не найдена"
        )


@app.get("/health")
async def health_check():
    """Проверка работоспособности сервиса"""
    try:
        redis_client.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception:
        return {"status": "unhealthy", "redis": "disconnected"}

