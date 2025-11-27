from tkinter import *
import cv2
from PIL import Image, ImageTk
import datetime
from utils import *

# Define a video capture object 
cam = cv2.VideoCapture(0)

# Declare the width and height in variables 
width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Create a GUI app
app = Tk()
app.geometry(f'{int(width * 2 + 300)}x{height}')
app.configure(background='white')

# Create a label and display it on app 
rgb_label_widget = Label(app)
rgb_label_widget.place(x=0, y=0, width=width, height=height)

monochrome_label_widget = Label(app)
monochrome_label_widget.place(x=width + 300, y=0, width=width, height=height)

# Define the codec and create VideoWriter object
video_name = None
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = None
FPS = cam.get(cv2.CAP_PROP_FPS)
max_video_length = None

frame_index = 0

is_saving_screens = False
is_saving_video = False

luminosity_threshold = None
edge_threshold = None

def on_button_click():
    global out, max_video_length, video_name, is_saving_video, luminosity_threshold, edge_threshold
    start_button.configure(text='Зупинити відео', command=stop_video)
    luminosity_threshold_entry.configure(state='disabled')
    edge_threshold_entry.configure(state='disabled')
    video_len_entry.configure(state='disabled')
    try:
        max_video_length = int(video_len_var.get())
        luminosity_threshold = int(luminosity_threshold_var.get())
        edge_threshold = int(edge_threshold_var.get())
        if max_video_length <= 0 or luminosity_threshold < 0 or luminosity_threshold > 255 or edge_threshold < 0:
            raise Exception()
    except:
        error_label.configure(text='Помилка! Введіть ціле числове значення!')
    finally:
        error_label.configure(text='')
        if is_saving_video:
            video_name = f'{datetime.datetime.now():%Y%m%d_%H%M%S}'
            out = cv2.VideoWriter(f'videos/{video_name}.mp4', fourcc, FPS, (width, height))
        open_camera()

def open_camera():
    global frame_index, is_saving_video

    if start_button.config('text')[-1] == "Почати відео" or frame_index / FPS >= max_video_length:
        rgb_label_widget.photo_image = None
        monochrome_label_widget.photo_image = None
        if is_saving_video:
            out.release()
        return

    # increment index of frame
    frame_index += 1

    # Capture the video frame by frame
    _, frame = cam.read()

    # Write the frame to the output file
    if is_saving_video:
        out.write(frame)

    # transform image from BGR to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    monochrome_frame = image_processing(rgb_frame, luminosity_threshold, edge_threshold, is_saving_screens)

    # Capture the latest frame and transform to image 
    captured_image = Image.fromarray(rgb_frame)
    monochrome_image = Image.fromarray(monochrome_frame, mode='L')

    # Convert captured image to photoimage 
    photo_image = ImageTk.PhotoImage(image=captured_image)
    monochrome_image = ImageTk.PhotoImage(image=monochrome_image)

    # Displaying photoimage in the label
    rgb_label_widget.photo_image = photo_image
    monochrome_label_widget.photo_image = monochrome_image
  
    # Configure image in the label 
    rgb_label_widget.configure(image=photo_image)
    monochrome_label_widget.configure(image=monochrome_image)
  
    # Repeat the same process after every 10 milliseconds 
    rgb_label_widget.after(10, open_camera)

def stop_video():
    start_button.configure(text="Почати відео", command=on_button_click)
    luminosity_threshold_entry.configure(state='normal')
    edge_threshold_entry.configure(state='normal')
    video_len_entry.configure(state='normal')

def quit():
    global is_saving_video

    cam.release()
    if is_saving_video:
        out.release()
    cv2.destroyAllWindows()
    app.quit()

# Create a button to open the camera in GUI app
start_button = Button(app, text="Почати відео", command=on_button_click)
start_button.place(x=width + 75, y=30, width=150, height=30)

Label(app, text=f"Поріг яскравості(0...255):", anchor="w", background='white').place(x=width + 10, y=80, width=170, height=20)
Label(app, text=f"Поріг корисних пікселів(>=0):", anchor="w", background='white').place(x=width + 10, y=110, width=170, height=20)
Label(app, text=f"Довжина запису(c):", anchor="w", background='white').place(x=width + 10, y=140, width=170, height=20)

luminosity_threshold_var = StringVar(value="70")
edge_threshold_var = StringVar(value="500")
video_len_var = StringVar(value="60")

luminosity_threshold_entry = Entry(app, textvariable=luminosity_threshold_var, background='white')
luminosity_threshold_entry.place(x=width + 190, y=80, width=60, height=20)
edge_threshold_entry = Entry(app, textvariable=edge_threshold_var, background='white')
edge_threshold_entry.place(x=width + 190, y=110, width=60, height=20)
video_len_entry = Entry(app, textvariable=video_len_var, background='white')
video_len_entry.place(x=width + 190, y=140, width=60, height=20)

error_label = Label(app, text=f"", anchor="w", background='white')
error_label.place(x=width + 10, y=440, width=170, height=20)

# Bind the app with Escape keyboard to 
# quit app whenever pressed 
app.bind('<Escape>', lambda e: quit()) 

# Create an infinite loop for displaying app on screen
app.mainloop()