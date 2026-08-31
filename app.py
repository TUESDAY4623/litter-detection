import customtkinter as ctk
import cv2
import os
import threading
from PIL import Image, ImageTk
from tkinter import filedialog
from utils.yolo_manager import run_prediction, get_latest_model
from config import *

# Set appearance and theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class LitterDetectionApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Litter Detection AI")
        self.geometry("1100x700")

        self.input_video_path = None
        self.output_video_path = None
        self.is_processing = False
        self.stop_playback = False

        self.setup_ui()

    def setup_ui(self):
        # Configure layout (2 columns)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # Left Panel (Controls)
        self.left_panel = ctk.CTkFrame(self, corner_radius=10)
        self.left_panel.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.title_label = ctk.CTkLabel(self.left_panel, text="Litter Detection", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(20, 30))

        self.upload_btn = ctk.CTkButton(self.left_panel, text="Upload Video", command=self.upload_video)
        self.upload_btn.pack(pady=10, padx=20, fill="x")

        self.video_path_label = ctk.CTkLabel(self.left_panel, text="No video selected", wraplength=250)
        self.video_path_label.pack(pady=5)

        self.process_btn = ctk.CTkButton(self.left_panel, text="Process Video", command=self.start_processing, state="disabled")
        self.process_btn.pack(pady=10, padx=20, fill="x")

        self.progress_bar = ctk.CTkProgressBar(self.left_panel)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=20, padx=20, fill="x")

        self.status_label = ctk.CTkLabel(self.left_panel, text="Status: Ready")
        self.status_label.pack(pady=10)

        # Right Panel (Output Display)
        self.right_panel = ctk.CTkFrame(self, corner_radius=10, fg_color="black")
        self.right_panel.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.video_display = ctk.CTkLabel(self.right_panel, text="Output Section")
        self.video_display.pack(expand=True, fill="both")

    def upload_video(self):
        file_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.mov")])
        if file_path:
            self.input_video_path = file_path
            self.video_path_label.configure(text=os.path.basename(file_path))
            self.process_btn.configure(state="normal")
            self.status_label.configure(text="Status: Video Loaded")

    def start_processing(self):
        if self.is_processing:
            return

        self.is_processing = True
        self.process_btn.configure(state="disabled")
        self.upload_btn.configure(state="disabled")
        self.status_label.configure(text="Status: Processing Video...")
        self.progress_bar.set(0)
        self.progress_bar.start()

        # Run inference in a background thread
        thread = threading.Thread(target=self.process_video_thread, daemon=True)
        thread.start()

    def process_video_thread(self):
        try:
            model_path = get_latest_model()
            if not model_path:
                model_path = MODEL_TYPE
            
            from ultralytics import YOLO
            model = YOLO(model_path)
            
            # Open source video
            cap = cv2.VideoCapture(self.input_video_path)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Setup output video writer
            output_dir = os.path.join(os.getcwd(), "outputs")
            os.makedirs(output_dir, exist_ok=True)
            output_name = f"processed_{os.path.basename(self.input_video_path)}"
            if not output_name.endswith(".mp4"):
                output_name = os.path.splitext(output_name)[0] + ".mp4"
            
            self.output_video_path = os.path.join(output_dir, output_name)
            
            # Use 'mp4v' or 'X264' for .mp4 output. 'mp4v' is more widely available via opencv-python.
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(self.output_video_path, fourcc, fps, (width, height))
            
            # Predict and Write
            # Use stream=True for memory efficiency
            results = model.predict(source=self.input_video_path, stream=True, conf=CONFIDENCE_THRESHOLD)
            
            for i, r in enumerate(results):
                # Get the frame with detections plotted
                annotated_frame = r.plot()
                out.write(annotated_frame)
                
                # Update progress
                if total_frames > 0:
                    val = (i + 1) / total_frames
                    self.after(0, lambda v=val: self.progress_bar.set(v))
                
            out.release()
            cap.release()
            
            if os.path.exists(self.output_video_path):
                self.after(0, self.processing_complete)
            else:
                self.after(0, lambda: self.show_error("Could not find output video."))

        except Exception as e:
            self.after(0, lambda: self.show_error(f"Error: {str(e)}"))

    def find_latest_output_video(self):
        # This is now a fallback, though process_video_thread handles it directly now.
        return self.output_video_path

    def processing_complete(self):
        self.is_processing = False
        self.progress_bar.stop()
        self.progress_bar.set(1.0)
        self.status_label.configure(text="Status: Rendering Complete")
        self.process_btn.configure(state="normal")
        self.upload_btn.configure(state="normal")
        
        # Start playback
        self.stop_playback = False
        self.play_video()

    def play_video(self):
        if not self.output_video_path or self.stop_playback:
            return

        cap = cv2.VideoCapture(self.output_video_path)
        
        def stream():
            while cap.isOpened() and not self.stop_playback:
                ret, frame = cap.read()
                if not ret:
                    # Loop the video
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                
                # Resize for display
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                
                # Calculate aspect ratio
                width = self.right_panel.winfo_width()
                height = self.right_panel.winfo_height()
                
                if width > 1 and height > 1:
                    img_ratio = img.width / img.height
                    panel_ratio = width / height
                    
                    if img_ratio > panel_ratio:
                        new_width = width
                        new_height = int(width / img_ratio)
                    else:
                        new_height = height
                        new_width = int(height * img_ratio)
                    
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                
                self.after(0, lambda i=ctk_img: self.video_display.configure(image=i, text=""))
                
                # Control frame rate (roughly 30fps)
                cv2.waitKey(33)
                
            cap.release()

        threading.Thread(target=stream, daemon=True).start()

    def show_error(self, message):
        self.is_processing = False
        self.progress_bar.stop()
        self.status_label.configure(text=f"Status: {message}")
        self.process_btn.configure(state="normal")
        self.upload_btn.configure(state="normal")

if __name__ == "__main__":
    app = LitterDetectionApp()
    app.mainloop()
