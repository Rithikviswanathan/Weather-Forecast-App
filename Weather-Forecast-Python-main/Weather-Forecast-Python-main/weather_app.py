import tkinter as tk
from tkinter import *
from tkinter import messagebox
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
from datetime import datetime, timedelta
import requests
import pytz
from PIL import Image, ImageTk
import os

# ================== CONFIG ==================
API_KEY = "YOUR_API_KEY"
ICON_PATH = "icons"  # Folder containing weather icons
# ============================================

# -------- App Window --------
root = tk.Tk()
root.title("Weather Forecast App")
root.geometry("1000x650")
root.config(bg="#aee4f2")
root.resizable(False, False)

# -------- Weather Function --------
def getWeather(event=None):
    city = textfield.get().strip()

    if city == "":
        messagebox.showerror("Error", "Please enter a city name")
        return

    try:
        # Get location
        geolocator = Nominatim(user_agent="weather_app")
        location = geolocator.geocode(city)

        if location is None:
            messagebox.showerror("Error", "City not found")
            return

        lat = location.latitude
        lon = location.longitude

        # Get timezone
        obj = TimezoneFinder()
        result = obj.timezone_at(lng=lon, lat=lat)

        timezone_label.config(text=result)
        long_lat.config(text=f"{round(lat,4)}°N, {round(lon,4)}°E")

        home = pytz.timezone(result)
        local_time = datetime.now(home)
        clock.config(text=local_time.strftime("%I:%M %p"))

        # Weather API (One Call 3.0)
        api = f"https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&units=metric&appid={API_KEY}"
        response = requests.get(api)

        if response.status_code != 200:
            messagebox.showerror("Error", "Weather API Error")
            return

        json_data = response.json()

        # Current Weather
        current = json_data["current"]

        temp_label.config(text=f"{current['temp']} °C")
        humidity_label.config(text=f"{current['humidity']} %")
        pressure_label.config(text=f"{current['pressure']} hPa")
        wind_label.config(text=f"{current['wind_speed']} m/s")
        desc_label.config(text=current["weather"][0]["description"].title())
        feels_label.config(text=f"{current['feels_like']} °C")
        visibility_label.config(text=f"{current['visibility']} m")
        uv_label.config(text=current["uvi"])
        cloud_label.config(text=f"{current['clouds']} %")
        dew_label.config(text=f"{current['dew_point']} °C")

        # 7 Day Forecast
        today = datetime.now(home)

        for i in range(7):
            day = today + timedelta(days=i)
            daily = json_data["daily"][i]

            day_labels[i].config(text=day.strftime("%A"))
            temp_labels[i].config(
                text=f"Day: {int(daily['temp']['day'])}°C\nNight: {int(daily['temp']['night'])}°C"
            )

            # Load icon
            icon_code = daily["weather"][0]["icon"]
            icon_file = os.path.join(ICON_PATH, f"{icon_code}.png")

            if os.path.exists(icon_file):
                img = Image.open(icon_file).resize((80, 80))
                photo = ImageTk.PhotoImage(img)
                icon_labels[i].config(image=photo)
                icon_labels[i].image = photo

    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong\n{e}")

# -------- Popup --------
def open_popup():
    top = Toplevel(root)
    top.geometry("400x300")
    top.title("Developer Details")
    top.config(bg="white")

    Label(top, text="Weather Forecast App",
          font=("Arial", 18, "bold"),
          bg="white").pack(pady=20)

    Label(top, text="Developed using Python & Tkinter",
          font=("Arial", 12),
          bg="white").pack(pady=10)

# -------- UI Elements --------
textfield = Entry(root, font=("Arial", 18), justify="center")
textfield.pack(pady=20)
textfield.focus()

Button(root, text="Search", command=getWeather).pack()

root.bind("<Return>", getWeather)

clock = Label(root, font=("Arial", 20), bg="#aee4f2")
clock.pack()

timezone_label = Label(root, bg="#aee4f2")
timezone_label.pack()

long_lat = Label(root, bg="#aee4f2")
long_lat.pack()

# Current Weather Labels
temp_label = Label(root, font=("Arial", 30), bg="#aee4f2")
temp_label.pack()

desc_label = Label(root, font=("Arial", 16), bg="#aee4f2")
desc_label.pack()

feels_label = Label(root, bg="#aee4f2")
feels_label.pack()

humidity_label = Label(root, bg="#aee4f2")
humidity_label.pack()

pressure_label = Label(root, bg="#aee4f2")
pressure_label.pack()

wind_label = Label(root, bg="#aee4f2")
wind_label.pack()

visibility_label = Label(root, bg="#aee4f2")
visibility_label.pack()

uv_label = Label(root, bg="#aee4f2")
uv_label.pack()

cloud_label = Label(root, bg="#aee4f2")
cloud_label.pack()

dew_label = Label(root, bg="#aee4f2")
dew_label.pack()

# Forecast Section
forecast_frame = Frame(root, bg="#aee4f2")
forecast_frame.pack(pady=20)

day_labels = []
icon_labels = []
temp_labels = []

for i in range(7):
    frame = Frame(forecast_frame, bg="#ded5c1", padx=10, pady=10)
    frame.grid(row=0, column=i, padx=5)

    day_lbl = Label(frame, bg="#ded5c1", font=("Arial", 10, "bold"))
    day_lbl.pack()

    icon_lbl = Label(frame, bg="#ded5c1")
    icon_lbl.pack()

    temp_lbl = Label(frame, bg="#ded5c1")
    temp_lbl.pack()

    day_labels.append(day_lbl)
    icon_labels.append(icon_lbl)
    temp_labels.append(temp_lbl)

Button(root, text="Developer Info", command=open_popup).pack(pady=10)

root.mainloop()