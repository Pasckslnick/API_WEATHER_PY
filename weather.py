import requests
import sys
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

def get_api_key(attempt=1):
    """Возвращает ключ в зависимости от номера попытки."""
    if attempt == 1:
        return os.getenv("API_KEY")
    else:
        return os.getenv("API_KEY2")

def get_weather(city="Moscow", lang="ru", attempt=1):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": get_api_key(attempt),
        "lang": lang,
        "units": "metric"
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        cod = data.get("cod")
        if cod is not None and int(cod) != 200:
            print(f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}")
            return None

        return data

    except requests.exceptions.ConnectTimeout:
            print("Ошибка: превышено время ожидания ответа от сервера.")
            return None

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code
        if status_code == 404:
            print(f"Город '{city}' не найден. Проверьте правильность написания.")
        elif status_code == 401:
            print("Неверный API-ключ.")
            if attempt < 2:
                print("Попытка использовать второй ключ (если он задан в .env)...")
                return get_weather(city, lang, attempt + 1)
            else:
                print("Все ключи недействительны. Проверьте их в файле .env.")
        else:
            print(f"HTTP ошибка: {e}")
        return None

    except requests.exceptions.RequestException as e:
        print(f"Ошибка соединения: {e}")
        print("Проверьте доступ к интернету и правильность URL.")
        return None

def print_weather(data):
    if not data:
        print("Данные о погоде отсутствуют.")
        return

    city = data.get("name", "Неизвестно")
    country = data.get("sys", {}).get("country", "")
    weather_desc = data["weather"][0]["description"].capitalize() if data.get("weather") else "нет данных"
    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    pressure = data["main"]["pressure"]
    humidity = data["main"]["humidity"]
    wind_speed = data.get("wind", {}).get("speed", 0)
    wind_deg = data.get("wind", {}).get("deg", 0)
    dt = data.get("dt")
    dt_str = datetime.fromtimestamp(dt).strftime("%Y-%m-%d %H:%M:%S") if dt else "неизвестно"

    print("\n" + "=" * 50)
    print(f"Погода в городе {city}, {country}")
    print("=" * 50)
    print(f"  Описание:        {weather_desc}")
    print(f"  Температура:     {temp:.1f} °C (ощущается как {feels_like:.1f} °C)")
    print(f"  Давление:        {pressure} гПа")
    print(f"  Влажность:       {humidity} %")
    print(f"  Ветер:           {wind_speed:.1f} м/с, направление {wind_deg}°")
    print(f"  Видимость:       {data.get('visibility', 0) // 1000} км")
    print(f"  Облачность:      {data.get('clouds', {}).get('all', 0)} %")
    print(f"  Время обновления: {dt_str}")
    print("=" * 50 + "\n")

def main():
    if len(sys.argv) > 1:
        city = " ".join(sys.argv[1:])
    else:
        city = input("Введите название города: ").strip()
        if not city:
            city = "Moscow"

    print(f"Ищем погоду для города: {city}")
    weather_data = get_weather(city, lang="ru")

    if weather_data:
        print_weather(weather_data)
    else:
        print("Не удалось получить данные о погоде.")

if __name__ == "__main__":
    main()