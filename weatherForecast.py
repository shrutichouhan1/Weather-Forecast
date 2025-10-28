import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Weather conditions
WEATHER_CONDITIONS = ["Sunny", "Cloudy", "Rainy", "Stormy", "Snowy"]

# Weather icons for visual appeal
WEATHER_ICONS = {
    "Sunny": "S",
    "Cloudy": "C",
    "Rainy": "R",
    "Stormy": "St",
    "Snowy": "Sn"
}

# Color schemes
DARK_MODE = {
    'bg': '#1e1e1e',
    'fg': '#ffffff',
    'input_bg': '#2d2d2d',
    'button_bg': '#0d7377',
    'button_fg': '#ffffff',
    'frame_bg': '#252525',
    'tree_bg': '#2d2d2d',
    'tree_fg': '#ffffff',
    'tree_field_bg': '#2d2d2d',
    'alert_bg': '#3d3d3d'
}

LIGHT_MODE = {
    'bg': '#f0f0f0',
    'fg': '#000000',
    'input_bg': '#ffffff',
    'button_bg': '#4CAF50',
    'button_fg': '#ffffff',
    'frame_bg': '#ffffff',
    'tree_bg': '#ffffff',
    'tree_fg': '#000000',
    'tree_field_bg': '#ffffff',
    'alert_bg': '#fff3cd'
}

current_theme = LIGHT_MODE
is_dark_mode = False

def generate_forecast(days):
    """
    Generates realistic weather data for the given number of days.
    Returns a dictionary with separate arrays for better type handling.
    """
    try:
        days = int(days)
        if days <= 0:
            raise ValueError("Number of days must be positive")
        if days > 365:
            raise ValueError("Number of days cannot exceed 365")
    except ValueError as e:
        messagebox.showerror("Input Error", str(e))
        return None
    
    # Return dictionary instead of mixed-type numpy array
    return {
        'days': np.arange(1, days + 1),
        'temp': np.random.randint(-5, 40, size=days),  # Extended range for alerts
        'humidity': np.random.randint(20, 95, size=days),
        'condition': np.random.choice(WEATHER_CONDITIONS, size=days)
    }

def check_weather_alerts(data):
    """
    Check for extreme weather conditions and display alerts.
    """
    if data is None:
        return
    
    alerts = []
    
    # Temperature alerts
    extreme_heat = np.where(data['temp'] >= 35)[0]
    if len(extreme_heat) > 0:
        days_list = ', '.join([str(d) for d in data['days'][extreme_heat][:5]])
        if len(extreme_heat) > 5:
            days_list += f" (and {len(extreme_heat) - 5} more)"
        alerts.append(f"HEAT WARNING: Temperature ≥35°C on day(s): {days_list}")
    
    freezing_temp = np.where(data['temp'] <= 0)[0]
    if len(freezing_temp) > 0:
        days_list = ', '.join([str(d) for d in data['days'][freezing_temp][:5]])
        if len(freezing_temp) > 5:
            days_list += f" (and {len(freezing_temp) - 5} more)"
        alerts.append(f"❄ FREEZE WARNING: Temperature ≤0°C on day(s): {days_list}")
    
    # Humidity alerts
    high_humidity = np.where(data['humidity'] >= 85)[0]
    if len(high_humidity) > 0:
        days_list = ', '.join([str(d) for d in data['days'][high_humidity][:5]])
        if len(high_humidity) > 5:
            days_list += f" (and {len(high_humidity) - 5} more)"
        alerts.append(f" HIGH HUMIDITY: ≥85% on day(s): {days_list}")
    
    # Storm alerts
    stormy_days = np.where(data['condition'] == 'Stormy')[0]
    if len(stormy_days) > 0:
        days_list = ', '.join([str(d) for d in data['days'][stormy_days]])
        alerts.append(f" STORM ALERT: Expected on day(s): {days_list}")
    
    # Display alerts
    if alerts:
        alert_text = "\n\n".join(alerts)
        
        # Create custom alert window
        alert_window = tk.Toplevel(root)
        alert_window.title(" Weather Alerts")
        alert_window.geometry("500x300")
        alert_window.configure(bg=current_theme['alert_bg'])
        
        # Alert header
        header_label = tk.Label(
            alert_window, 
            text=" WEATHER ALERTS ",
            font=('Arial', 14, 'bold'),
            bg=current_theme['alert_bg'],
            fg='#d9534f'
        )
        header_label.pack(pady=10)
        
        # Alert message
        text_widget = tk.Text(
            alert_window,
            wrap='word',
            font=('Arial', 10),
            bg=current_theme['bg'],
            fg=current_theme['fg'],
            padx=10,
            pady=10
        )
        text_widget.insert('1.0', alert_text)
        text_widget.config(state='disabled')
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Close button
        close_btn = tk.Button(
            alert_window,
            text="Close",
            command=alert_window.destroy,
            font=('Arial', 10, 'bold'),
            bg=current_theme['button_bg'],
            fg=current_theme['button_fg'],
            padx=20,
            pady=5
        )
        close_btn.pack(pady=10)
        
        # Center the window
        alert_window.transient(root)
        alert_window.grab_set()
    else:
        messagebox.showinfo("Weather Alerts", "No severe weather alerts for this forecast period.")

def display_forecast(data):
    """
    Updates the table and plot with the generated forecast data.
    """
    if data is None:
        return
    
    # Store data globally for alerts
    display_forecast.current_data = data
    
    # Efficiently clear all rows at once
    tree.delete(*tree.get_children())
    
    # Insert new data with weather icons
    for day, temp, hum, cond in zip(data['days'], data['temp'], 
                                      data['humidity'], data['condition']):
        icon = WEATHER_ICONS.get(cond, "")
        tree.insert("", "end", values=(day, temp, hum, f"{icon} {cond}"))
    
    # Update plot efficiently without recreating axis
    ax.clear()
    
    # Temperature line
    temp_line = ax.plot(data['days'], data['temp'], marker='o', 
                        label='Temperature (°C)', linewidth=2, 
                        color='#ff6b6b', markersize=6)
    
    # Humidity line
    hum_line = ax.plot(data['days'], data['humidity'], marker='s', 
                       label='Humidity (%)', linewidth=2, 
                       color='#4ecdc4', markersize=6)
    
    # Styling based on theme
    if is_dark_mode:
        ax.set_facecolor('#2d2d2d')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        fig.patch.set_facecolor('#1e1e1e')
    else:
        ax.set_facecolor('white')
        ax.tick_params(colors='black')
        ax.spines['bottom'].set_color('black')
        ax.spines['top'].set_color('black')
        ax.spines['right'].set_color('black')
        ax.spines['left'].set_color('black')
        ax.xaxis.label.set_color('black')
        ax.yaxis.label.set_color('black')
        ax.title.set_color('black')
        fig.patch.set_facecolor('#f0f0f0')
    
    ax.set_xlabel("Day", fontsize=10)
    ax.set_ylabel("Value", fontsize=10)
    ax.set_title("Weather Forecast", fontsize=12, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    # Only redraw the canvas, not recreate it
    canvas.draw_idle()
    
    # Automatically check for alerts
    check_weather_alerts(data)

def on_generate():
    """Handle generate button click."""
    days = entry_days.get()
    if not days:
        messagebox.showwarning("Input Required", "Please enter number of days")
        return
    
    forecast_data = generate_forecast(days)
    display_forecast(forecast_data)

def toggle_dark_mode():
    """Toggle between dark and light mode."""
    global current_theme, is_dark_mode
    
    is_dark_mode = not is_dark_mode
    current_theme = DARK_MODE if is_dark_mode else LIGHT_MODE
    
    # Update root window
    root.configure(bg=current_theme['bg'])
    
    # Update frames
    frame_input.configure(bg=current_theme['bg'])
    frame_table.configure(bg=current_theme['bg'])
    frame_plot.configure(bg=current_theme['bg'])
    
    # Update labels
    label_days.configure(bg=current_theme['bg'], fg=current_theme['fg'])
    
    # Update entry
    entry_days.configure(bg=current_theme['input_bg'], fg=current_theme['fg'])
    
    # Update buttons
    btn_generate.configure(bg=current_theme['button_bg'], fg=current_theme['button_fg'])
    btn_dark_mode.configure(
        text=" Light Mode" if is_dark_mode else " Dark Mode",
        bg=current_theme['button_bg'],
        fg=current_theme['button_fg']
    )
    btn_alerts.configure(bg=current_theme['button_bg'], fg=current_theme['button_fg'])
    
    # Update treeview style
    style = ttk.Style()
    style.theme_use('clam')
    style.configure(
        "Treeview",
        background=current_theme['tree_bg'],
        foreground=current_theme['tree_fg'],
        fieldbackground=current_theme['tree_field_bg'],
        borderwidth=0
    )
    style.configure(
        "Treeview.Heading",
        background=current_theme['button_bg'],
        foreground=current_theme['button_fg'],
        borderwidth=1
    )
    style.map('Treeview', background=[('selected', current_theme['button_bg'])])
    
    # Redraw plot with new theme
    if hasattr(display_forecast, 'current_data'):
        data = display_forecast.current_data
        ax.clear()
        
        ax.plot(data['days'], data['temp'], marker='o', 
                label='Temperature (°C)', linewidth=2, 
                color='#ff6b6b', markersize=6)
        ax.plot(data['days'], data['humidity'], marker='s', 
                label='Humidity (%)', linewidth=2, 
                color='#4ecdc4', markersize=6)
        
        if is_dark_mode:
            ax.set_facecolor('#2d2d2d')
            ax.tick_params(colors='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white')
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.xaxis.label.set_color('white')
            ax.yaxis.label.set_color('white')
            ax.title.set_color('white')
            fig.patch.set_facecolor('#1e1e1e')
            legend = ax.legend(loc='best')
            legend.get_frame().set_facecolor('#2d2d2d')
            for text in legend.get_texts():
                text.set_color('white')
        else:
            ax.set_facecolor('white')
            ax.tick_params(colors='black')
            ax.spines['bottom'].set_color('black')
            ax.spines['top'].set_color('black')
            ax.spines['right'].set_color('black')
            ax.spines['left'].set_color('black')
            ax.xaxis.label.set_color('black')
            ax.yaxis.label.set_color('black')
            ax.title.set_color('black')
            fig.patch.set_facecolor('#f0f0f0')
            legend = ax.legend(loc='best')
            legend.get_frame().set_facecolor('white')
            for text in legend.get_texts():
                text.set_color('black')
        
        ax.set_xlabel("Day", fontsize=10)
        ax.set_ylabel("Value", fontsize=10)
        ax.set_title("Weather Forecast", fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        canvas.draw_idle()

def show_alerts_manual():
    """Manually show alerts for current forecast."""
    if hasattr(display_forecast, 'current_data'):
        check_weather_alerts(display_forecast.current_data)
    else:
        messagebox.showinfo("No Data", "Please generate a forecast first!")

# --- Tkinter GUI ---
root = tk.Tk()
root.title("Weather Forecast System")
root.geometry("900x700")
root.configure(bg=current_theme['bg'])

# Input Frame
frame_input = tk.Frame(root, pady=10, bg=current_theme['bg'])
frame_input.pack(fill='x')

label_days = tk.Label(frame_input, text="Number of Days:", 
                      font=('Arial', 10), bg=current_theme['bg'], 
                      fg=current_theme['fg'])
label_days.pack(side='left', padx=5)

entry_days = tk.Entry(frame_input, width=10, font=('Arial', 10),
                      bg=current_theme['input_bg'], fg=current_theme['fg'])
entry_days.pack(side='left')
entry_days.insert(0, "7")

btn_generate = tk.Button(frame_input, text="Generate Forecast", 
                         command=on_generate, font=('Arial', 10, 'bold'),
                         bg=current_theme['button_bg'], 
                         fg=current_theme['button_fg'], padx=10)
btn_generate.pack(side='left', padx=10)

btn_alerts = tk.Button(frame_input, text=" Check Alerts", 
                       command=show_alerts_manual, font=('Arial', 10, 'bold'),
                       bg=current_theme['button_bg'], 
                       fg=current_theme['button_fg'], padx=10)
btn_alerts.pack(side='left', padx=5)

btn_dark_mode = tk.Button(frame_input, text=" Dark Mode", 
                          command=toggle_dark_mode, font=('Arial', 10, 'bold'),
                          bg=current_theme['button_bg'], 
                          fg=current_theme['button_fg'], padx=10)
btn_dark_mode.pack(side='right', padx=10)

# Table Frame
frame_table = tk.Frame(root, bg=current_theme['bg'])
frame_table.pack(fill='both', expand=True, pady=10, padx=10)

columns = ("Day", "Temperature (°C)", "Humidity (%)", "Condition")
tree = ttk.Treeview(frame_table, columns=columns, show='headings', height=10)

# Configure treeview style
style = ttk.Style()
style.theme_use('clam')
style.configure(
    "Treeview",
    background=current_theme['tree_bg'],
    foreground=current_theme['tree_fg'],
    fieldbackground=current_theme['tree_field_bg']
)
style.configure(
    "Treeview.Heading",
    background=current_theme['button_bg'],
    foreground=current_theme['button_fg']
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor='center', width=120)

tree.pack(side='left', fill='both', expand=True)

scrollbar = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side='right', fill='y')

# Plot Frame
frame_plot = tk.Frame(root, bg=current_theme['bg'])
frame_plot.pack(fill='both', expand=True, pady=10, padx=10)

# Create figure once with better sizing
fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
fig.patch.set_facecolor(current_theme['bg'])
fig.tight_layout(pad=2.0)

canvas = FigureCanvasTkAgg(fig, master=frame_plot)
canvas.get_tk_widget().pack(fill='both', expand=True)

# Bind Enter key to generate
entry_days.bind('<Return>', lambda e: on_generate())

# Initialize with no data
display_forecast.current_data = None

root.mainloop()