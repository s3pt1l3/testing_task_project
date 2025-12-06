import pytest
from fastapi import status
from unittest.mock import Mock


class TestGetAddress:
    def test_get_address_success(self, client, mock_redis):
        phone = "+79991234567"
        address = "г. Москва, ул. Примерная, д. 1"
        mock_redis.get.return_value = address
        
        response = client.get(f"/phone/{phone}")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"address": address}
        mock_redis.get.assert_called_once_with(phone)
    
    def test_get_address_not_found(self, client, mock_redis):
        phone = "+79991234567"
        mock_redis.get.return_value = None
        
        response = client.get(f"/phone/{phone}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Телефон не найден"
        mock_redis.get.assert_called_once_with(phone)


class TestCreatePhoneAddress:
    def test_create_phone_address_success(self, client, mock_redis):
        mock_redis.exists.return_value = False
        data = {
            "phone": "+79991234567",
            "address": "г. Москва, ул. Примерная, д. 1"
        }
        
        response = client.post("/phone", json=data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["message"] == "Запись успешно создана"
        assert response.json()["phone"] == data["phone"]
        mock_redis.exists.assert_called_once_with(data["phone"])
        mock_redis.set.assert_called_once_with(data["phone"], data["address"])
    
    def test_create_phone_address_conflict(self, client, mock_redis):
        mock_redis.exists.return_value = True
        data = {
            "phone": "+79991234567",
            "address": "г. Москва, ул. Примерная, д. 1"
        }
        
        response = client.post("/phone", json=data)
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Телефон уже существует"
        mock_redis.exists.assert_called_once_with(data["phone"])
        mock_redis.set.assert_not_called()


class TestUpdatePhoneAddress:
    def test_update_phone_address_success(self, client, mock_redis):
        phone = "+79991234567"
        new_address = "г. Санкт-Петербург, ул. Новая, д. 2"
        mock_redis.exists.return_value = True
        data = {"address": new_address}
        
        response = client.put(f"/phone/{phone}", json=data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Адрес успешно обновлен"
        assert response.json()["phone"] == phone
        mock_redis.exists.assert_called_once_with(phone)
        mock_redis.set.assert_called_once_with(phone, new_address)
    
    def test_update_phone_address_not_found(self, client, mock_redis):
        phone = "+79991234567"
        mock_redis.exists.return_value = False
        data = {"address": "г. Санкт-Петербург, ул. Новая, д. 2"}
        
        response = client.put(f"/phone/{phone}", json=data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Телефон не найден"
        mock_redis.exists.assert_called_once_with(phone)
        mock_redis.set.assert_not_called()


class TestDeletePhoneAddress:
    def test_delete_phone_address_success(self, client, mock_redis):
        phone = "+79991234567"
        mock_redis.delete.return_value = 1
        
        response = client.delete(f"/phone/{phone}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        mock_redis.delete.assert_called_once_with(phone)
    
    def test_delete_phone_address_not_found(self, client, mock_redis):
        phone = "+79991234567"
        mock_redis.delete.return_value = 0
        
        response = client.delete(f"/phone/{phone}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Запись не найдена"
        mock_redis.delete.assert_called_once_with(phone)


class TestHealthCheck:
    def test_health_check_healthy(self, client, mock_redis):
        mock_redis.ping.return_value = True
        
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "healthy", "redis": "connected"}
        mock_redis.ping.assert_called_once()
    
    def test_health_check_unhealthy(self, client, mock_redis):
        mock_redis.ping.side_effect = Exception("Connection failed")
        
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "unhealthy", "redis": "disconnected"}

